"""
KrishiRaksha AI - Genuine ONNX Plant Disease Image Classification Engine
------------------------------------------------------------------------
Runs real neural-network inference via ONNX Runtime on three verified
pretrained agricultural image-classification models:

1. Rice Specialist Model: MobileNetV3-Large (Raiyan465/kom-bish-rice-leaf v2.1)
   - Trained on Paddy Doctor (arXiv:2205.11108), RiceLeafBD, BD5, Dhan-Shomadhan
   - Classes: bacterial_leaf_blight, blast, healthy, other
   - Exact preprocessing: EXIF transpose -> bicubic shortest-edge 256 ->
     center-crop 224 -> rescale [0,1] -> ImageNet mean/std -> temperature T=0.6396

2. Multi-Crop Staple Model: ViT-Tiny-patch16-224 (wambugu71/crop_leaf_diseases_vit)
   - Classes: Rice (Brown Spot, Leaf Blast, Healthy), Wheat (Brown Rust, Yellow Rust, Healthy),
     Corn (Common Rust, Gray Leaf Spot, Healthy), Potato (Early Blight, Late Blight, Healthy),
     and Invalid (non-leaf rejection)
   - Exact preprocessing: EXIF transpose -> resize 224x224 -> rescale [0,1] ->
     mean/std [0.5, 0.5, 0.5]

3. Broad PlantVillage Model: MobileNetV2 (onnx-community/mobilenet_v2_1.0_224-plant-disease-identification-ONNX)
   - Trained on PlantVillage (38 classes across 14 crops: Tomato, Potato, Corn/Maize,
     Bell Pepper, Grape, Apple, Peach, Strawberry, Soybean, Orange, Squash, Cherry,
     Blueberry, Raspberry)
   - Exact preprocessing: EXIF transpose -> bilinear shortest-edge 256 ->
     center-crop 224 -> rescale [0,1] -> mean/std [0.5, 0.5, 0.5]
"""

import io
import os
import json
import time
import hashlib
import logging
from typing import Dict, Any, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageOps

from backend.ml.plant_disease.knowledge_base import get_knowledge_entry

logger = logging.getLogger("krishiraksha.plant_disease.predictor")

MODELS_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "..", "models", "plant_disease")
)

# Exact crop routing groups
RICE_CROPS = {"rice", "paddy", "dhan"}
VIT_PRIMARY_CROPS = {"wheat", "potato", "corn", "maize"}
PLANTVILLAGE_CROPS = {
    "tomato", "bell pepper", "pepper", "capsicum", "apple", "grape", "grapes",
    "orange", "citrus", "peach", "strawberry", "squash", "pumpkin", "zucchini",
    "soybean", "cherry", "blueberry", "raspberry",
}
OUT_OF_SCOPE_CROPS = {
    "cotton", "sugarcane", "pulses", "chilli", "chili", "groundnut", "banana", "mango", "turmeric"
}

SUPPORTED_CROP_OPTIONS = [
    "Rice", "Wheat", "Corn (Maize)", "Potato", "Tomato",
    "Bell Pepper", "Grape", "Apple", "Orange (Citrus)", "Peach",
    "Strawberry", "Squash", "Soybean", "Cherry", "Auto-Detect",
    "Cotton (Advisory Only)", "Sugarcane (Advisory Only)", "Pulses (Advisory Only)", "Chilli (Advisory Only)"
]


def _softmax(logits: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    scaled = logits.astype(np.float64) / max(float(temperature), 1e-6)
    shifted = scaled - np.max(scaled)
    exp_vals = np.exp(shifted)
    return exp_vals / np.sum(exp_vals)


def _resize_shorter_edge_and_center_crop(
    img: Image.Image, shorter_edge: int, crop_size: int, resample: int
) -> Image.Image:
    w, h = img.size
    if w <= 0 or h <= 0:
        raise ValueError("Invalid image dimensions")
    if w < h:
        new_w = shorter_edge
        new_h = max(crop_size, int(round(h * (shorter_edge / w))))
    else:
        new_h = shorter_edge
        new_w = max(crop_size, int(round(w * (shorter_edge / h))))
    resized = img.resize((new_w, new_h), resample=resample)
    left = max(0, (new_w - crop_size) // 2)
    top = max(0, (new_h - crop_size) // 2)
    return resized.crop((left, top, left + crop_size, top + crop_size))


def _estimate_visual_severity(img: Image.Image, is_healthy: bool, confidence_pct: float) -> Dict[str, Any]:
    """
    Deterministic HSV discoloration heuristic on the submitted leaf image.
    NOTE: This is an advisory heuristic, NOT a trained lesion-segmentation model.
    """
    if is_healthy:
        return {
            "severity": "NONE",
            "discolored_area_pct": 0.0,
            "method": "Healthy classification — no lesion severity assigned",
        }

    # Analyze central crop (where leaf typically sits) at 160x160 for speed
    small = img.convert("RGB").resize((160, 160), resample=Image.Resampling.BILINEAR)
    hsv = np.array(small.convert("HSV"), dtype=np.float32)
    h = hsv[:, :, 0]  # 0..255 mapped from 0..360 deg (so green is ~50..120)
    s = hsv[:, :, 1]  # 0..255
    v = hsv[:, :, 2]  # 0..255

    # Exclude bright white/gray neutral backgrounds and pure black borders
    vegetation_mask = (s > 35) & (v > 30)
    total_veg = int(np.sum(vegetation_mask))

    if total_veg >= 800:
        # Healthy green hue in PIL HSV: roughly 52..118 (~73°..167°)
        healthy_green = vegetation_mask & (h >= 52) & (h <= 118) & (v >= 45)
        # Yellow/orange/brown/dark necrotic lesions inside vegetation region
        discolored = vegetation_mask & (~healthy_green)
        discolored_ratio = float(np.sum(discolored)) / float(total_veg)
        discolored_pct = round(discolored_ratio * 100.0, 1)

        if discolored_pct < 12.0:
            sev = "LOW"
        elif discolored_pct < 28.0:
            sev = "MODERATE"
        elif discolored_pct < 50.0:
            sev = "HIGH"
        else:
            sev = "SEVERE"

        return {
            "severity": sev,
            "discolored_area_pct": discolored_pct,
            "method": "Advisory HSV discoloration ratio on foreground foliage (not a segmentation model — confirm in field)",
        }

    # Fallback tier if image background prevents clean foliage masking
    if confidence_pct >= 90:
        sev = "HIGH"
    elif confidence_pct >= 70:
        sev = "MODERATE"
    else:
        sev = "LOW"
    return {
        "severity": sev,
        "discolored_area_pct": None,
        "method": "Advisory estimate based on classification confidence (foliage contrast insufficient for HSV lesion ratio)",
    }


def _extract_crop_from_label(label: str, fallback: str = "Unknown") -> str:
    if "___" in label:
        return label.split("___", 1)[0].replace("_", " ").strip()
    low = label.lower()
    for name in [
        "Rice", "Wheat", "Corn (Maize)", "Potato", "Tomato", "Bell Pepper",
        "Grape", "Apple", "Orange", "Peach", "Strawberry", "Squash",
        "Soybean", "Cherry", "Blueberry", "Raspberry",
    ]:
        if name.lower().split()[0] in low:
            return name
    if low in {"blast", "bacterial_leaf_blight", "healthy", "other"}:
        return "Rice"
    return fallback


class PlantDiseasePredictor:
    """
    Lazy-loaded ONNX Runtime predictor managing all 3 verified plant disease models.
    """

    def __init__(self, models_dir: str = MODELS_DIR):
        self.models_dir = models_dir
        self._sessions: Dict[str, Any] = {}
        self._configs: Dict[str, Dict[str, Any]] = {}
        self._ort = None
        self._load_error: Optional[str] = None

    def _ensure_ort(self):
        if self._ort is None:
            try:
                import onnxruntime as ort
                self._ort = ort
            except ImportError as e:
                self._load_error = f"onnxruntime is not installed: {e}"
                raise RuntimeError(self._load_error)
        return self._ort

    def _model_paths(self) -> Dict[str, Dict[str, str]]:
        return {
            "rice": {
                "onnx": os.path.join(self.models_dir, "rice_leaf_mobilenetv3.onnx"),
                "meta": os.path.join(self.models_dir, "rice_labels.json"),
                "display": "Kom Bish Rice-Leaf Specialist (MobileNetV3-Large v2.1)",
                "architecture": "mobilenetv3_large_100.ra_in1k (ONNX)",
                "datasets": "Paddy Doctor (India, arXiv:2205.11108), RiceLeafBD, RiceLeafDisease-BD5, Dhan-Shomadhan",
            },
            "vit": {
                "onnx": os.path.join(self.models_dir, "crop_leaf_diseases_vit.onnx"),
                "meta": os.path.join(self.models_dir, "vit_config.json"),
                "preproc": os.path.join(self.models_dir, "vit_preprocessor_config.json"),
                "display": "Smart Farming Disease Transformer (ViT-Tiny-patch16-224)",
                "architecture": "ViTForImageClassification (ONNX FP32)",
                "datasets": "Multi-crop leaf dataset (Rice, Wheat, Corn, Potato + Invalid)",
            },
            "plantvillage": {
                "onnx": os.path.join(self.models_dir, "mobilenetv2_plantvillage.onnx"),
                "meta": os.path.join(self.models_dir, "plantvillage_config.json"),
                "preproc": os.path.join(self.models_dir, "plantvillage_preprocessor_config.json"),
                "display": "PlantVillage Multi-Crop Classifier (MobileNetV2)",
                "architecture": "MobileNetV2ForImageClassification (ONNX FP32)",
                "datasets": "PlantVillage (38 classes across 14 crops)",
            },
        }

    def get_status(self) -> Dict[str, Any]:
        paths = self._model_paths()
        ort_installed = True
        try:
            self._ensure_ort()
        except Exception:
            ort_installed = False

        models_info = {}
        any_ready = False
        all_ready = True
        for key, info in paths.items():
            exists = os.path.isfile(info["onnx"]) and os.path.isfile(info["meta"])
            size_mb = round(os.path.getsize(info["onnx"]) / (1024 * 1024), 2) if os.path.isfile(info["onnx"]) else 0.0
            if exists:
                any_ready = True
            else:
                all_ready = False
            models_info[key] = {
                "name": info["display"],
                "architecture": info["architecture"],
                "available": exists,
                "loaded": key in self._sessions,
                "size_mb": size_mb,
                "datasets": info["datasets"],
            }

        return {
            "ready": ort_installed and any_ready,
            "all_models_available": ort_installed and all_ready,
            "onnxruntime_installed": ort_installed,
            "status": "READY" if (ort_installed and any_ready) else "NOT_CONFIGURED",
            "models": models_info,
            "supported_crops": SUPPORTED_CROP_OPTIONS,
            "error": self._load_error,
        }

    def _get_session(self, model_key: str):
        if model_key in self._sessions:
            return self._sessions[model_key], self._configs[model_key]

        ort = self._ensure_ort()
        info = self._model_paths()[model_key]
        if not os.path.isfile(info["onnx"]) or not os.path.isfile(info["meta"]):
            raise FileNotFoundError(f"Model files missing for '{model_key}' at {info['onnx']}")

        so = ort.SessionOptions()
        so.intra_op_num_threads = 2
        so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_BASIC
        session = ort.InferenceSession(info["onnx"], sess_options=so, providers=["CPUExecutionProvider"])

        with open(info["meta"], "r", encoding="utf-8") as f:
            meta = json.load(f)
        preproc = None
        if "preproc" in info and os.path.isfile(info["preproc"]):
            with open(info["preproc"], "r", encoding="utf-8") as f:
                preproc = json.load(f)

        cfg = {"meta": meta, "preproc": preproc, "info": info}
        self._sessions[model_key] = session
        self._configs[model_key] = cfg
        logger.info("Loaded ONNX plant disease model '%s' (%s)", model_key, info["display"])
        return session, cfg

    def _infer_rice_specialist(self, img: Image.Image) -> Dict[str, Any]:
        session, cfg = self._get_session("rice")
        meta = cfg["meta"]
        mean = np.array(meta["mean"], dtype=np.float32)
        std = np.array(meta["std"], dtype=np.float32)
        temperature = float(meta.get("temperature", 1.0))
        classes = meta["classes"]
        crop_pct = float(meta.get("crop_pct", 0.875))
        crop_size = int(meta["input_size"][1])
        shorter = int(round(crop_size / crop_pct))  # 256

        proc_img = _resize_shorter_edge_and_center_crop(
            img, shorter_edge=shorter, crop_size=crop_size, resample=Image.Resampling.BICUBIC
        )
        arr = np.asarray(proc_img, dtype=np.float32) / 255.0
        arr = (arr - mean) / std
        tensor = np.transpose(arr, (2, 0, 1))[np.newaxis, :, :, :]

        input_name = session.get_inputs()[0].name
        logits = session.run(None, {input_name: tensor.astype(np.float32)})[0][0]
        probs = _softmax(logits, temperature=temperature)

        ranked = sorted(
            [(classes[i], float(probs[i]) * 100.0) for i in range(len(classes))],
            key=lambda x: x[1],
            reverse=True,
        )
        top_label, top_conf = ranked[0]
        margin = ranked[0][1] - (ranked[1][1] if len(ranked) > 1 else 0.0)

        return {
            "model_key": "rice",
            "model_used": cfg["info"]["display"],
            "model_architecture": cfg["info"]["architecture"],
            "datasets": cfg["info"]["datasets"],
            "top_label": top_label,
            "confidence": round(top_conf, 2),
            "margin": round(margin, 2),
            "top_predictions": [
                {"label": lbl, "display_name": lbl.replace("_", " ").title(), "confidence": round(c, 2)}
                for lbl, c in ranked[:4]
            ],
            "calibration_note": f"Temperature-calibrated softmax (T={temperature}). Model card clinical thresholds: healthy ≥91%, BLB ≥95.5%, blast ≥99.9%.",
        }

    def _infer_vit(self, img: Image.Image) -> Dict[str, Any]:
        session, cfg = self._get_session("vit")
        meta = cfg["meta"]
        pre = cfg["preproc"] or {}
        id2label = meta["id2label"]
        h = int(pre.get("size", {}).get("height", 224))
        w = int(pre.get("size", {}).get("width", 224))
        mean = np.array(pre.get("image_mean", [0.5, 0.5, 0.5]), dtype=np.float32)
        std = np.array(pre.get("image_std", [0.5, 0.5, 0.5]), dtype=np.float32)

        proc_img = img.resize((w, h), resample=Image.Resampling.BILINEAR)
        arr = np.asarray(proc_img, dtype=np.float32) / 255.0
        arr = (arr - mean) / std
        tensor = np.transpose(arr, (2, 0, 1))[np.newaxis, :, :, :]

        input_name = session.get_inputs()[0].name
        logits = session.run(None, {input_name: tensor.astype(np.float32)})[0][0]
        probs = _softmax(logits, temperature=1.0)

        ranked = sorted(
            [(id2label[str(i)], float(probs[i]) * 100.0) for i in range(len(probs))],
            key=lambda x: x[1],
            reverse=True,
        )
        top_label, top_conf = ranked[0]
        return {
            "model_key": "vit",
            "model_used": cfg["info"]["display"],
            "model_architecture": cfg["info"]["architecture"],
            "datasets": cfg["info"]["datasets"],
            "top_label": top_label,
            "confidence": round(top_conf, 2),
            "top_predictions": [
                {"label": lbl, "display_name": lbl.replace("___", " — ").replace("_", " "), "confidence": round(c, 2)}
                for lbl, c in ranked[:5]
            ],
        }

    def _infer_plantvillage(self, img: Image.Image) -> Dict[str, Any]:
        session, cfg = self._get_session("plantvillage")
        meta = cfg["meta"]
        pre = cfg["preproc"] or {}
        id2label = meta["id2label"]
        shorter = int(pre.get("size", {}).get("shortest_edge", 256))
        crop_h = int(pre.get("crop_size", {}).get("height", 224))
        mean = np.array(pre.get("image_mean", [0.5, 0.5, 0.5]), dtype=np.float32)
        std = np.array(pre.get("image_std", [0.5, 0.5, 0.5]), dtype=np.float32)

        proc_img = _resize_shorter_edge_and_center_crop(
            img, shorter_edge=shorter, crop_size=crop_h, resample=Image.Resampling.BILINEAR
        )
        arr = np.asarray(proc_img, dtype=np.float32) / 255.0
        arr = (arr - mean) / std
        tensor = np.transpose(arr, (2, 0, 1))[np.newaxis, :, :, :]

        input_name = session.get_inputs()[0].name
        logits = session.run(None, {input_name: tensor.astype(np.float32)})[0][0]
        probs = _softmax(logits, temperature=1.0)

        ranked = sorted(
            [(id2label[str(i)], float(probs[i]) * 100.0) for i in range(len(probs))],
            key=lambda x: x[1],
            reverse=True,
        )
        top_label, top_conf = ranked[0]
        return {
            "model_key": "plantvillage",
            "model_used": cfg["info"]["display"],
            "model_architecture": cfg["info"]["architecture"],
            "datasets": cfg["info"]["datasets"],
            "top_label": top_label,
            "confidence": round(top_conf, 2),
            "top_predictions": [
                {"label": lbl, "display_name": lbl, "confidence": round(c, 2)}
                for lbl, c in ranked[:5]
            ],
        }

    def predict(
        self,
        image_bytes: bytes,
        crop_name: str = "Rice",
        growth_stage: str = "Vegetative",
        plant_part: str = "Leaf",
        symptoms_note: Optional[str] = None,
        location: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Decodes image bytes, routes to the appropriate verified ONNX model(s),
        performs real neural-network inference, estimates advisory visual severity,
        and attaches verified ICAR/IRRI/Extension treatment & recovery guidance.
        """
        t0 = time.perf_counter()

        # 1. Validate & decode image
        if not image_bytes or len(image_bytes) < 100:
            raise ValueError("Uploaded image file is empty or corrupted.")
        sha256_hash = hashlib.sha256(image_bytes).hexdigest()
        try:
            raw_img = Image.open(io.BytesIO(image_bytes))
            raw_img.load()
            img = ImageOps.exif_transpose(raw_img).convert("RGB")
        except Exception as e:
            raise ValueError(f"Could not decode image file: {e}")

        width, height = img.size
        if width < 32 or height < 32:
            raise ValueError("Image resolution is too low (minimum 32x32 pixels required).")

        # Clean crop name
        clean_crop = (crop_name or "Auto-Detect").replace("(Advisory Only)", "").strip()
        crop_low = clean_crop.lower()

        out_of_scope_warning: Optional[str] = None
        confirmation_prompt: Optional[str] = None
        model_comparison: List[Dict[str, Any]] = []

        # 2. Route to the best genuine ONNX model(s)
        if crop_low in RICE_CROPS:
            vit_res = self._infer_vit(img)
            rice_res = self._infer_rice_specialist(img)
            model_comparison = [
                {
                    "model": rice_res["model_used"],
                    "top_label": rice_res["top_label"],
                    "display_name": rice_res["top_predictions"][0]["display_name"],
                    "confidence": rice_res["confidence"],
                },
                {
                    "model": vit_res["model_used"],
                    "top_label": vit_res["top_label"],
                    "display_name": vit_res["top_predictions"][0]["display_name"],
                    "confidence": vit_res["confidence"],
                },
            ]

            if vit_res["top_label"] == "Invalid" and vit_res["confidence"] >= 60.0:
                chosen = vit_res
            elif rice_res["top_label"] == "bacterial_leaf_blight" and rice_res["confidence"] >= 55.0:
                chosen = rice_res
                if rice_res["confidence"] < 95.5:
                    confirmation_prompt = (
                        "Safety check (Rice BLB): Please confirm whether you see water-soaked to "
                        "yellow-orange streaks starting at the leaf tips or margins with wavy edges. "
                        f"Model calibrated confidence is {rice_res['confidence']}% (specialist auto-confirm threshold is 95.5%)."
                    )
            elif rice_res["top_label"] == "blast" and rice_res["confidence"] >= vit_res["confidence"]:
                chosen = rice_res
                if rice_res["confidence"] < 99.9:
                    confirmation_prompt = (
                        "Safety check (Rice Blast): Please confirm whether lesions are diamond/spindle-shaped "
                        "with gray-white centers and dark brown borders before applying any fungicide."
                    )
            elif rice_res["top_label"] == "healthy" and vit_res["top_label"] == "Rice___Healthy":
                # Both models agree on Healthy!
                chosen = rice_res if rice_res["confidence"] >= vit_res["confidence"] else vit_res
            elif rice_res["top_label"] == "other":
                # If specialist sees 'other', check if ViT recognized Brown Spot / Leaf Blast
                if vit_res["top_label"].startswith("Rice___") and vit_res["confidence"] >= 60.0:
                    chosen = vit_res
                else:
                    chosen = rice_res
            else:
                # Choose whichever genuine model gave the higher confidence for a rice class
                if vit_res["top_label"].startswith("Rice___") and vit_res["confidence"] >= rice_res["confidence"]:
                    chosen = vit_res
                else:
                    chosen = rice_res

        elif crop_low in VIT_PRIMARY_CROPS:
            vit_res = self._infer_vit(img)
            pv_res = self._infer_plantvillage(img)
            model_comparison = [
                {
                    "model": vit_res["model_used"],
                    "top_label": vit_res["top_label"],
                    "display_name": vit_res["top_predictions"][0]["display_name"],
                    "confidence": vit_res["confidence"],
                },
                {
                    "model": pv_res["model_used"],
                    "top_label": pv_res["top_label"],
                    "display_name": pv_res["top_predictions"][0]["display_name"],
                    "confidence": pv_res["confidence"],
                },
            ]
            # Prefer ViT for Wheat/Potato/Corn unless ViT is unsure while PV recognizes the same crop strongly
            if vit_res["top_label"] == "Invalid" and vit_res["confidence"] >= 60.0:
                chosen = vit_res
            elif crop_low in {"corn", "maize"} and "northern leaf blight" in pv_res["top_label"].lower() and pv_res["confidence"] >= 75.0:
                # ViT doesn't have Northern Leaf Blight class; PlantVillage does
                chosen = pv_res
            else:
                chosen = vit_res

        elif any(c in crop_low for c in PLANTVILLAGE_CROPS):
            pv_res = self._infer_plantvillage(img)
            chosen = pv_res
            model_comparison = [
                {
                    "model": pv_res["model_used"],
                    "top_label": pv_res["top_label"],
                    "display_name": pv_res["top_predictions"][0]["display_name"],
                    "confidence": pv_res["confidence"],
                }
            ]

        else:
            # Auto-Detect OR Out-of-Scope crop (Cotton, Sugarcane, Pulses, Chilli, etc.)
            vit_res = self._infer_vit(img)
            pv_res = self._infer_plantvillage(img)
            model_comparison = [
                {
                    "model": vit_res["model_used"],
                    "top_label": vit_res["top_label"],
                    "display_name": vit_res["top_predictions"][0]["display_name"],
                    "confidence": vit_res["confidence"],
                },
                {
                    "model": pv_res["model_used"],
                    "top_label": pv_res["top_label"],
                    "display_name": pv_res["top_predictions"][0]["display_name"],
                    "confidence": pv_res["confidence"],
                },
            ]
            if vit_res["top_label"] == "Invalid" and pv_res["confidence"] < 50.0:
                chosen = vit_res
            elif vit_res["top_label"] != "Invalid" and vit_res["confidence"] >= pv_res["confidence"]:
                chosen = vit_res
            else:
                chosen = pv_res

            if any(c in crop_low for c in OUT_OF_SCOPE_CROPS):
                out_of_scope_warning = (
                    f"Transparency Notice: '{clean_crop}' is NOT directly represented in our current pretrained "
                    "ONNX models (which cover Rice, Wheat, Corn/Maize, Potato, Tomato, Bell Pepper, Grape, Apple, "
                    "Orange, Peach, Strawberry, Squash, Soybean, Cherry, Blueberry, and Raspberry). "
                    "Do NOT treat the result below as a confirmed diagnosis for "
                    f"{clean_crop} — consult your local KVK / agricultural officer. "
                    "To support this crop directly, fine-tune MobileNetV2/MobileNetV3 on a labeled "
                    f"{clean_crop} leaf disease dataset."
                )

        # 3. Map raw label to verified agricultural knowledge base
        raw_label = chosen["top_label"]
        confidence_pct = float(chosen["confidence"])
        detected_crop = _extract_crop_from_label(raw_label, fallback=clean_crop)
        kb = get_knowledge_entry(raw_label, fallback_crop=detected_crop)

        # 4. Determine health status honestly
        if kb["is_invalid"]:
            health_status = "INVALID_IMAGE"
        elif confidence_pct < 45.0:
            health_status = "UNCERTAIN"
            if not confirmation_prompt:
                confirmation_prompt = (
                    f"Low model confidence ({confidence_pct:.1f}%). Please retake a closer, well-lit "
                    "photograph of a single affected leaf or consult your local Krishi Vigyan Kendra (KVK)."
                )
        elif kb["is_healthy"]:
            health_status = "HEALTHY"
        else:
            health_status = "INFECTED"

        # 5. Deterministic advisory severity assessment
        if health_status == "INVALID_IMAGE":
            severity_info = {"severity": "UNKNOWN", "discolored_area_pct": None, "method": "Unrecognized image"}
        elif health_status == "UNCERTAIN":
            severity_info = {"severity": "UNKNOWN", "discolored_area_pct": None, "method": "Insufficient classification confidence"}
        else:
            severity_info = _estimate_visual_severity(img, is_healthy=(health_status == "HEALTHY"), confidence_pct=confidence_pct)

        # 6. Build structured recovery advisory (explicitly labeled as advisory estimate!)
        recovery_summary = {
            "health_status": health_status,
            "severity": severity_info["severity"],
            "discolored_area_pct": severity_info["discolored_area_pct"],
            "severity_method": severity_info["method"],
            "recovery_outlook": kb["recovery_outlook_advisory"],
            "recovery_actions": kb["recovery_actions"],
            "follow_up_inspection": kb["follow_up_monitoring"],
            "is_ml_recovery_prediction": False,
            "advisory_disclaimer": (
                "Advisory Estimate: Crop recovery outlook is derived from published agricultural "
                "extension guidance (not a validated longitudinal ML recovery prediction model)."
            ),
        }

        treatment_summary = {
            "detected_disease": kb["disease_name"],
            "pathogen": kb["pathogen"],
            "disease_type": kb["disease_type"],
            "chemical_applicable": kb["chemical_applicable"] and health_status == "INFECTED",
            "recommended_pesticide_or_fungicide": (
                "None — No pesticide or fungicide recommended (low confidence / unconfirmed)"
                if health_status in {"INVALID_IMAGE", "UNCERTAIN"}
                else kb["recommended_pesticide_or_fungicide"]
            ),
            "active_ingredient": kb["active_ingredient"],
            "treatment_category": kb["treatment_category"],
            "application_instructions": kb["application_instructions"],
            "treatment_precautions": kb["treatment_precautions"],
            "non_chemical_control_methods": kb["non_chemical_control_methods"],
            "prevention_measures": kb["prevention_measures"],
            "follow_up_monitoring": kb["follow_up_monitoring"],
            "reference_source": kb["reference_source"],
        }

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)

        return {
            "error": False,
            "crop_name": clean_crop,
            "detected_crop": detected_crop,
            "growth_stage": growth_stage,
            "plant_part": plant_part,
            "symptoms_note": symptoms_note,
            "location": location,
            "image_info": {
                "width": width,
                "height": height,
                "sha256": sha256_hash,
            },
            "model_used": chosen["model_used"],
            "model_architecture": chosen["model_architecture"],
            "training_datasets": chosen["datasets"],
            "raw_predicted_label": raw_label,
            "detected_disease": kb["disease_name"],
            "pathogen": kb["pathogen"],
            "disease_type": kb["disease_type"],
            "health_status": health_status,
            "is_healthy": health_status == "HEALTHY",
            "confidence": round(confidence_pct, 2),
            "severity": severity_info["severity"],
            "severity_details": severity_info,
            "visible_symptoms": kb["visible_symptoms"],
            "top_predictions": chosen["top_predictions"],
            "model_comparison": model_comparison,
            "treatment": treatment_summary,
            "recovery": recovery_summary,
            "confirmation_prompt": confirmation_prompt,
            "out_of_scope_warning": out_of_scope_warning,
            "plant_part_note": (
                None if plant_part.lower() == "leaf" else
                f"Note: Current pretrained models were trained primarily on leaf imagery. Predictions on '{plant_part}' photos may be less reliable — include a clear leaf photo if symptoms are visible on foliage."
            ),
            "inference_time_ms": elapsed_ms,
        }


# Singleton instance
plant_disease_predictor = PlantDiseasePredictor()

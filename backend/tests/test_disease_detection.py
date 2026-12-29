"""End-to-end tests for the new AI Plant Disease Detection & Crop Recovery API."""
import io
import json
from PIL import Image
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def _make_leaf_like_png(color=(50, 140, 45), spot_color=None):
    img = Image.new("RGB", (256, 256), (230, 230, 225))
    for y in range(40, 220):
        for x in range(70, 185):
            img.putpixel((x, y), color)
    if spot_color:
        for y in range(95, 160):
            for x in range(105, 150):
                img.putpixel((x, y), spot_color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_disease_model_status():
    res = client.get("/api/disease/model-status")
    assert res.status_code == 200
    data = res.json()
    assert data["ready"] is True
    assert data["status"] == "READY"
    assert data["onnxruntime_installed"] is True
    assert data["models"]["rice"]["available"] is True
    assert data["models"]["vit"]["available"] is True
    assert data["models"]["plantvillage"]["available"] is True


def test_system_status_includes_disease_ml():
    res = client.get("/api/system/status")
    assert res.status_code == 200
    data = res.json()
    assert data["database"] == "CONNECTED"
    assert data["plant_disease_ml"] == "READY"
    assert "plant_disease_scans_count" in data


def test_disease_analyze_upload_save_image_and_pdf():
    img_bytes = _make_leaf_like_png(color=(42, 130, 42), spot_color=(120, 82, 42))
    res = client.post(
        "/api/disease/analyze",
        data={
            "crop_name": "Rice",
            "growth_stage": "Flowering",
            "plant_part": "Leaf",
            "symptoms_note": "Smoke test leaf image",
            "location": "Guntur, Andhra Pradesh",
            "save_to_history": "true",
        },
        files={"image": ("test_rice_leaf.png", img_bytes, "image/png")},
    )
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["error"] is False
    assert data["scan_id"] is not None
    assert 0.0 <= data["confidence"] <= 100.0
    assert data["health_status"] in {"HEALTHY", "INFECTED", "INVALID_IMAGE", "UNCERTAIN"}
    assert data["severity"] in {"NONE", "LOW", "MODERATE", "HIGH", "SEVERE", "UNKNOWN"}
    assert "treatment" in data and "recovery" in data
    assert data["recovery"]["is_ml_recovery_prediction"] is False
    assert len(data["model_comparison"]) == 2  # Rice specialist + ViT

    scan_id = data["scan_id"]

    # Retrieve from history list
    hist_res = client.get("/api/disease/scans")
    assert hist_res.status_code == 200
    ids = [s["id"] for s in hist_res.json()]
    assert scan_id in ids

    # Retrieve single scan details
    one_res = client.get(f"/api/disease/scans/{scan_id}")
    assert one_res.status_code == 200
    assert one_res.json()["id"] == scan_id

    # Serve saved image
    img_res = client.get(f"/api/disease/scans/{scan_id}/image")
    assert img_res.status_code == 200
    assert len(img_res.content) > 100

    # Generate PDF report
    pdf_res = client.get(f"/api/disease/scans/{scan_id}/report")
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] == "application/pdf"
    assert pdf_res.content[:4] == b"%PDF"
    assert len(pdf_res.content) > 1500


def test_disease_analyze_out_of_scope_crop_honest_warning():
    img_bytes = _make_leaf_like_png(color=(45, 130, 50))
    res = client.post(
        "/api/disease/analyze",
        data={
            "crop_name": "Cotton (Advisory Only)",
            "growth_stage": "Vegetative",
            "plant_part": "Leaf",
            "save_to_history": "false",
        },
        files={"image": ("cotton_test.png", img_bytes, "image/png")},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["out_of_scope_warning"] is not None
    assert "Cotton" in data["out_of_scope_warning"]
    assert data["is_saved"] is False


def test_disease_analyze_rejects_invalid_file_type():
    res = client.post(
        "/api/disease/analyze",
        data={"crop_name": "Rice"},
        files={"image": ("not_an_image.txt", b"hello world", "text/plain")},
    )
    assert res.status_code == 400


def test_disease_analyze_rejects_corrupted_image():
    res = client.post(
        "/api/disease/analyze",
        data={"crop_name": "Rice"},
        files={"image": ("fake.jpg", b"not real jpeg bytes at all " * 10, "image/jpeg")},
    )
    assert res.status_code == 400

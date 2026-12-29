"""
Verified Agricultural Disease & Treatment Knowledge Base
------------------------------------------------------
Grounded in published extension guidance (ICAR, IRRI Rice Knowledge Bank,
TNAU Agritech Portal, UC IPM, and university plant pathology extensions).

Strict safety principles:
1. No pesticides or fungicides are ever recommended for healthy plants.
2. No chemical pesticides are recommended directly for viral infections
   (management focuses on vector control and sanitation per extension guidance).
3. No invented product brand names, application rates, dosages, or rigid
   spray schedules are fabricated — all chemical application notes explicitly
   direct the farmer to follow the approved registered product label and
   local Krishi Vigyan Kendra (KVK) / agricultural officer guidance.
4. Expected recovery outlook is explicitly tagged as an ADVISORY ESTIMATE,
   not a guaranteed ML prediction.
"""

from typing import Dict, Any, List


STANDARD_CHEMICAL_PRECAUTIONS: List[str] = [
    "Always verify that the selected product is currently registered for your crop and target disease under your country/state regulatory authority (e.g., CIB&RC in India).",
    "Read and strictly follow the approved product label for dosage, water volume, timing, and Pre-Harvest Interval (PHI).",
    "Wear appropriate Personal Protective Equipment (PPE): nitrile gloves, mask/respirator, goggles, long-sleeved shirt, and boots during mixing and spraying.",
    "Avoid spraying during strong winds, rain, or peak midday heat; spray against wind drift and keep bystanders, children, and livestock away.",
    "Protect pollinators (apply when bees are not actively foraging) and prevent spray runoff from entering ponds, canals, or drinking-water sources.",
    "Rotate fungicide/bactericide modes of action (FRAC/IRAC groups) across seasons to prevent resistance buildup.",
    "Wash hands and equipment thoroughly after application and triple-rinse empty containers before safe disposal.",
]

HEALTHY_PRECAUTIONS: List[str] = [
    "No chemical treatment is required for healthy crops.",
    "Avoid unnecessary prophylactic pesticide sprays to preserve beneficial insects, soil health, and reduce input costs.",
]


def _entry(
    crop: str,
    disease_name: str,
    pathogen: str,
    disease_type: str,  # Healthy | Fungal | Oomycete | Bacterial | Viral | Pest | Invalid
    visible_symptoms: List[str],
    recommended_product_generic: str,
    active_ingredient: str,
    treatment_category: str,
    application_instructions: str,
    non_chemical_controls: List[str],
    prevention_measures: List[str],
    follow_up_monitoring: List[str],
    precautions: List[str],
    recovery_outlook: str,
    recovery_actions: List[str],
    source_ref: str,
    chemical_applicable: bool = True,
) -> Dict[str, Any]:
    return {
        "crop": crop,
        "disease_name": disease_name,
        "pathogen": pathogen,
        "disease_type": disease_type,
        "is_healthy": disease_type == "Healthy",
        "is_invalid": disease_type == "Invalid",
        "visible_symptoms": visible_symptoms,
        "chemical_applicable": chemical_applicable,
        "recommended_pesticide_or_fungicide": recommended_product_generic,
        "active_ingredient": active_ingredient,
        "treatment_category": treatment_category,
        "application_instructions": application_instructions,
        "treatment_precautions": precautions,
        "non_chemical_control_methods": non_chemical_controls,
        "prevention_measures": prevention_measures,
        "follow_up_monitoring": follow_up_monitoring,
        "recovery_outlook_advisory": recovery_outlook,
        "recovery_actions": recovery_actions,
        "reference_source": source_ref,
    }


def _healthy_entry(crop: str, ref: str = "ICAR / IRRI Good Agricultural Practices") -> Dict[str, Any]:
    return _entry(
        crop=crop,
        disease_name=f"Healthy {crop} Plant",
        pathogen="None detected",
        disease_type="Healthy",
        visible_symptoms=[
            "Uniform healthy green foliage without characteristic necrotic lesions, spots, or rust pustules.",
            "No obvious blighting, wilting, or abnormal discoloration detected in the submitted image.",
        ],
        recommended_product_generic="None — No pesticide or fungicide recommended",
        active_ingredient="Not applicable (plant appears healthy)",
        treatment_category="No Chemical Treatment Required",
        application_instructions="Do not apply pesticides or fungicides to healthy foliage. Continue standard balanced nutrition, irrigation, and routine scouting.",
        non_chemical_controls=[
            "Maintain balanced NPK and micronutrient management tailored to soil test results.",
            "Ensure proper plant spacing and airflow to discourage foliar diseases.",
            "Keep field bunds weed-free to reduce alternative hosts for pests and pathogens.",
        ],
        prevention_measures=[
            "Use certified disease-free seed or planting material for future seasons.",
            "Schedule weekly visual field inspections, especially after heavy rain or prolonged humidity.",
            "Maintain clean irrigation and drainage channels to prevent root-zone waterlogging.",
        ],
        follow_up_monitoring=[
            "Re-inspect leaves after 7–10 days, or immediately following prolonged wet, cloudy, or humid weather.",
            "Capture a new scan if spots, yellowing, curling, or lesions appear on lower or newer leaves.",
        ],
        precautions=HEALTHY_PRECAUTIONS,
        recovery_outlook="Plant health appears normal in the analyzed image. Continue preventive care and routine monitoring. (Advisory estimate based on image classification.)",
        recovery_actions=[
            "No recovery intervention needed.",
            "Maintain regular irrigation, nutrition, and field hygiene.",
            "Continue periodic scouting during flowering and grain/fruit filling stages.",
        ],
        source_ref=ref,
        chemical_applicable=False,
    )


# ───────────────────────────────────────────────────────────────────────────
# Normalized Knowledge Base Dictionary
# Keys match exact labels emitted by the 3 pretrained ONNX models.
# ───────────────────────────────────────────────────────────────────────────
DISEASE_KNOWLEDGE_BASE: Dict[str, Dict[str, Any]] = {
    # ═══════════════════════════════════════════════════════════════════════
    # INVALID / NON-LEAF / OTHER
    # ═══════════════════════════════════════════════════════════════════════
    "Invalid": _entry(
        crop="Unknown",
        disease_name="Unrecognized / Non-Leaf Image",
        pathogen="Not applicable",
        disease_type="Invalid",
        visible_symptoms=["Image could not be reliably matched to a supported crop leaf."],
        recommended_product_generic="None — Capture a valid plant leaf photo first",
        active_ingredient="Not applicable",
        treatment_category="No Treatment Recommended",
        application_instructions="Retake a well-lit, close-up photograph of a single affected crop leaf against a plain background before seeking treatment guidance.",
        non_chemical_controls=["Inspect the plant physically in good daylight and consult a local agriculture officer if unsure."],
        prevention_measures=["Ensure camera lens is clean and focus clearly on the symptomatic leaf surface."],
        follow_up_monitoring=["Retake the scan with a clear, centered leaf photograph."],
        precautions=["Never apply agrochemicals without confirming the crop condition."],
        recovery_outlook="Unable to assess plant health from an unrecognized image.",
        recovery_actions=["Retake a clear close-up photograph of the affected leaf."],
        source_ref="KrishiRaksha Image Validation Gate",
        chemical_applicable=False,
    ),
    "other": _entry(
        crop="Rice",
        disease_name="Unclassified Rice Leaf Condition (Refer to Specialist)",
        pathogen="Requires expert field diagnosis",
        disease_type="Invalid",
        visible_symptoms=[
            "The rice specialist model flagged this leaf as 'other' (may be another rice disease such as brown spot, sheath blight, narrow brown spot, or tungro, or an unclear photo).",
        ],
        recommended_product_generic="None — Confirm exact disease before any chemical treatment",
        active_ingredient="Not applicable until diagnosis is confirmed",
        treatment_category="Diagnostic Referral Required",
        application_instructions="Do not apply broad-spectrum pesticides blindly. Share clear photos of the leaf, sheath, and whole plant with your local Krishi Vigyan Kendra (KVK) or State Agriculture Officer.",
        non_chemical_controls=[
            "Isolate or flag affected patches for closer observation.",
            "Ensure field drainage is clear and avoid excessive nitrogen top-dressing until diagnosed.",
        ],
        prevention_measures=[
            "Monitor nearby plants for spreading spots, yellowing, or stunted growth.",
            "Keep field bunds clear of grassy weeds.",
        ],
        follow_up_monitoring=[
            "Re-scan affected leaves in bright natural light or consult KVK/extension specialists.",
        ],
        precautions=["Never spray chemicals without verifying whether the cause is fungal, bacterial, viral, or nutritional."],
        recovery_outlook="Advisory unavailable until exact condition is confirmed by a specialist.",
        recovery_actions=["Obtain confirmed diagnosis from KVK / Agricultural Extension Officer.", "Monitor for lesion spread across the plot."],
        source_ref="IRRI Rice Knowledge Bank / Kom Bish Model Card Safety Protocol",
        chemical_applicable=False,
    ),

    # ═══════════════════════════════════════════════════════════════════════
    # RICE / PADDY (Primary Indian Staple)
    # ═══════════════════════════════════════════════════════════════════════
    "Rice___Healthy": _healthy_entry("Rice", "IRRI Rice Knowledge Bank / ICAR-NRRI"),
    "healthy": _healthy_entry("Rice", "IRRI Rice Knowledge Bank / ICAR-NRRI"),

    "Rice___Leaf_Blast": _entry(
        crop="Rice",
        disease_name="Rice Leaf Blast",
        pathogen="Magnaporthe oryzae (syn. Pyricularia oryzae)",
        disease_type="Fungal",
        visible_symptoms=[
            "Diamond- or spindle-shaped lesions with whitish-gray to ash centers and dark brown to reddish-brown margins.",
            "Lesions may enlarge and coalesce, causing partial or complete drying of leaves.",
            "Favored by high humidity, prolonged leaf wetness, cool nights, and excessive nitrogen fertilizer.",
        ],
        recommended_product_generic="Registered systemic rice blast fungicide (e.g., Tricyclazole, Azoxystrobin, or Isoprothiolane — check local registration)",
        active_ingredient="Tricyclazole (or Azoxystrobin / Isoprothiolane as registered locally)",
        treatment_category="Systemic Fungicide",
        application_instructions="Verify local CIB&RC/state registration and apply strictly at the approved product label rate, water volume, and timing. Avoid spraying during rain and respect the Pre-Harvest Interval (PHI) listed on the label.",
        non_chemical_controls=[
            "Avoid excessive nitrogen application; split nitrogen doses carefully and balance with potassium.",
            "Maintain adequate field water management where possible (avoid prolonged drought stress that increases leaf blast susceptibility).",
            "Remove heavily infected plant debris and volunteer weeds along bunds after harvest.",
            "Biological option (preventive): seed/foliar use of registered Trichoderma or Pseudomonas fluorescens formulations where recommended by local extension services.",
        ],
        prevention_measures=[
            "Grow blast-tolerant/resistant rice varieties recommended for your region.",
            "Use certified, disease-free seed and follow approved seed-treatment guidelines before sowing.",
            "Avoid overly dense planting to improve canopy airflow and reduce leaf wetness duration.",
        ],
        follow_up_monitoring=[
            "Re-inspect newly emerging leaves and watch closely for collar/neck blast symptoms at panicle initiation and heading.",
            "Increase scouting frequency during cool, cloudy, humid spells or after heavy dew/rainfall.",
        ],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS + [
            "Note: Some countries restrict specific active ingredients (e.g., tricyclazole MRL limits for export rice); confirm export/local compliance before use.",
        ],
        recovery_outlook="Moderate to good recovery of new foliage if detected early at the vegetative stage and managed promptly; existing necrotic lesions do not heal, and severe neck blast can reduce yield. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=[
            "Reduce excess nitrogen and balance potassium nutrition.",
            "Follow approved fungicide label guidance if threshold is exceeded.",
            "Scout specifically for neck blast during panicle emergence.",
        ],
        source_ref="IRRI Rice Knowledge Bank & ICAR-NRRI Cuttack Blast Management Guidelines",
    ),
    "blast": _entry(
        crop="Rice",
        disease_name="Rice Blast (Leaf Blast)",
        pathogen="Magnaporthe oryzae (syn. Pyricularia oryzae)",
        disease_type="Fungal",
        visible_symptoms=[
            "Diamond- or spindle-shaped lesions with pale gray/whitish centers and dark brown borders.",
            "Confirmation check: verify lesions have tapered ends typical of blast rather than rounded brown spots.",
        ],
        recommended_product_generic="Registered systemic rice blast fungicide (e.g., Tricyclazole, Azoxystrobin, or Isoprothiolane — check local registration)",
        active_ingredient="Tricyclazole (or Azoxystrobin / Isoprothiolane as registered locally)",
        treatment_category="Systemic Fungicide",
        application_instructions="Confirm spindle-shaped lesion appearance first, then follow the approved product label and local KVK recommendation for registered product, dosage, and Pre-Harvest Interval.",
        non_chemical_controls=[
            "Avoid excessive nitrogen fertilizer and split applications appropriately.",
            "Avoid drought stress in upland/rainfed plots and improve canopy aeration.",
            "Destroy heavily infected stubble and weed hosts after harvest.",
        ],
        prevention_measures=[
            "Choose locally recommended blast-resistant rice varieties.",
            "Use healthy certified seed and avoid overly dense transplanting.",
        ],
        follow_up_monitoring=[
            "Monitor emerging leaves and panicle necks closely during cool, humid weather.",
            "Consult local KVK/agricultural officer if lesions spread rapidly toward the leaf collar or panicle neck.",
        ],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS + [
            "Because blast fungicide recommendations have strict regulatory/MRL considerations, verify compliance with your local agriculture department.",
        ],
        recovery_outlook="Early leaf blast can often be contained so new leaves remain healthy; existing leaf lesions remain scarred. Severe neck blast poses higher yield risk. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=[
            "Verify lesion shape matches spindle/diamond blast pattern before spraying.",
            "Balance fertilizer (avoid excess urea) and follow registered label instructions.",
            "Inspect panicle necks at heading stage.",
        ],
        source_ref="IRRI Rice Knowledge Bank & ICAR-NRRI Cuttack Blast Management Guidelines",
    ),

    "Rice___Brown_Spot": _entry(
        crop="Rice",
        disease_name="Rice Brown Spot",
        pathogen="Bipolaris oryzae (syn. Helminthosporium oryzae)",
        disease_type="Fungal",
        visible_symptoms=[
            "Small oval to circular dark brown spots on leaves, often with a yellow halo and grayish center as lesions mature.",
            "Commonly associated with nutrient-deficient (especially potassium/silicon/zinc) or water-stressed soils.",
            "Can affect seedlings, leaves, leaf sheaths, and grains (grain discoloration).",
        ],
        recommended_product_generic="Registered broad-spectrum foliar fungicide (e.g., Mancozeb or Azoxystrobin/Propiconazole — verify local registration for rice)",
        active_ingredient="Mancozeb or Propiconazole / Azoxystrobin (per local registration)",
        treatment_category="Protectant / Systemic Fungicide",
        application_instructions="Correct underlying soil nutrient deficiencies first; if disease pressure is moderate to high, apply a registered fungicide strictly according to the approved product label instructions and PHI.",
        non_chemical_controls=[
            "Correct soil nutrient deficiencies (potassium, nitrogen, phosphorus, zinc, or silicon) guided by soil testing.",
            "Maintain consistent soil moisture and avoid prolonged drought stress.",
            "Hot-water or extension-approved seed treatment and use of clean certified seed.",
            "Clear infected crop residues after harvest.",
        ],
        prevention_measures=[
            "Test soil fertility prior to planting and apply balanced basal fertilizer.",
            "Select locally adapted brown-spot-tolerant rice cultivars.",
            "Avoid planting severely discolored seed lots.",
        ],
        follow_up_monitoring=[
            "Re-examine new foliage after nutrition correction and check developing panicles for grain spotting.",
        ],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Good outlook for newer foliage once soil nutrient balance and moisture stress are corrected alongside timely disease management. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=[
            "Check soil fertility (especially potassium and zinc) via soil test or KVK advice.",
            "Maintain even irrigation without waterlogging or severe drying.",
            "Apply registered fungicide only if lesions continue spreading onto upper leaves/grains.",
        ],
        source_ref="IRRI Rice Knowledge Bank & TNAU Agritech Portal",
    ),

    "bacterial_leaf_blight": _entry(
        crop="Rice",
        disease_name="Rice Bacterial Leaf Blight (BLB)",
        pathogen="Xanthomonas oryzae pv. oryzae",
        disease_type="Bacterial",
        visible_symptoms=[
            "Water-soaked to yellowish-green streaks starting at leaf tips and margins, turning yellow-orange to straw-colored with wavy edges.",
            "Milky/opaque bacterial ooze droplets may appear on young lesions in the early morning humidity.",
            "Does NOT respond to fungal fungicides or insecticides — confirm wavy tip/margin streaks first.",
        ],
        recommended_product_generic="No fungal fungicide or insecticide is effective. Cultural management is primary; consult KVK regarding locally registered copper-based bactericides where approved.",
        active_ingredient="Copper hydroxide / Copper oxychloride (only if locally registered and advised by KVK; note antibiotic restrictions apply in India/many regions)",
        treatment_category="Cultural Management & Registered Bactericide (Advisory)",
        application_instructions="Verify wavy leaf-margin streaks and check for bacterial ooze. Do NOT spray insecticides for BLB. Check your state agriculture department / KVK guidelines on whether registered copper-based bactericides are recommended and strictly follow approved product label instructions.",
        non_chemical_controls=[
            "Temporarily drain excess standing water from the field if practical and avoid floodwater moving from infected plots to healthy plots.",
            "Stop excessive nitrogen top-dressing immediately; maintain balanced potassium nutrition.",
            "Keep fields clean of weed hosts (e.g., Leersia hexandra) and infected stubble after harvest.",
            "Allow soil to dry between crops where feasible to reduce bacterial survival.",
        ],
        prevention_measures=[
            "Plant BLB-resistant rice varieties recommended for your agro-climatic zone.",
            "Avoid clipping seedling tips during transplanting (prevents wound entry).",
            "Maintain balanced NPK fertilization and proper plant spacing.",
        ],
        follow_up_monitoring=[
            "Monitor spread across downwind rows after rainstorms or heavy winds (wounds accelerate bacterial spread).",
            "Check lower stems for kresek (seedling wilt) in younger crops.",
        ],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS + [
            "Note: Fungicides and insecticides will NOT cure bacterial leaf blight. Follow local regulatory restrictions regarding agricultural antibiotics (e.g., streptomycin restrictions in India).",
        ],
        recovery_outlook="Existing blighted leaf margins do not turn green again, but draining excess water and stopping excess nitrogen can significantly slow spread so newer leaves emerge healthier. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=[
            "Pause nitrogen top-dressing immediately.",
            "Improve drainage and prevent runoff to healthy neighboring plots.",
            "Confirm bacterial diagnosis with local KVK / extension officer before applying any bactericide.",
        ],
        source_ref="IRRI Rice Knowledge Bank & ICAR-IIRR Bacterial Leaf Blight Advisory",
    ),

    # ═══════════════════════════════════════════════════════════════════════
    # WHEAT
    # ═══════════════════════════════════════════════════════════════════════
    "Wheat___Healthy": _healthy_entry("Wheat", "ICAR-IIWBR Karnal"),
    "Wheat___Brown_Rust": _entry(
        crop="Wheat",
        disease_name="Wheat Brown Rust (Leaf Rust)",
        pathogen="Puccinia triticina",
        disease_type="Fungal",
        visible_symptoms=[
            "Small round-to-oval orange-brown pustules (uredinia) scattered mainly on the upper leaf surface.",
            "Powdery rust-colored spores rub off easily when fingers brush the leaf.",
            "Can spread rapidly under moderate temperatures and frequent dew/rain.",
        ],
        recommended_product_generic="Registered triazole or strobilurin foliar fungicide for wheat rust (e.g., Propiconazole or Tebuconazole — check local registration)",
        active_ingredient="Propiconazole or Tebuconazole / Azoxystrobin (as registered locally)",
        treatment_category="Systemic Foliar Fungicide",
        application_instructions="Consult local wheat rust surveillance advisories (e.g., ICAR-IIWBR) and apply a registered fungicide strictly per the approved product label and PHI, prioritizing protection of the flag leaf.",
        non_chemical_controls=[
            "Eliminate volunteer wheat plants and grassy weeds that act as a 'green bridge' between seasons.",
            "Avoid excessive nitrogen application which produces lush, rust-prone foliage.",
        ],
        prevention_measures=[
            "Cultivate rust-resistant wheat varieties recommended for your region.",
            "Sow at recommended dates to avoid peak rust weather during grain filling.",
            "Diversify cultivars across adjacent plots to reduce epidemic risk.",
        ],
        follow_up_monitoring=[
            "Inspect the upper canopy and flag leaf every 5–7 days during cool-to-moderate humid conditions.",
        ],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Early intervention protecting the flag leaf helps preserve grain-filling potential; severely rusted leaves cannot recover. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=[
            "Prioritize protecting the flag leaf if infection begins before grain filling completes.",
            "Consult local ICAR/KVK wheat rust bulletins for regional spread warnings.",
        ],
        source_ref="ICAR-IIWBR Wheat Rust Management Guidelines",
    ),
    "Wheat___Yellow_Rust": _entry(
        crop="Wheat",
        disease_name="Wheat Yellow Rust (Stripe Rust)",
        pathogen="Puccinia striiformis f. sp. tritici",
        disease_type="Fungal",
        visible_symptoms=[
            "Bright yellow to orange-yellow powdery pustules arranged in long parallel stripes along the leaf veins.",
            "Favored by cool, moist, foggy weather and can spread rapidly across cool-season fields.",
        ],
        recommended_product_generic="Registered systemic fungicide for wheat stripe rust (e.g., Propiconazole, Tebuconazole, or Triadimefon — check local registration)",
        active_ingredient="Propiconazole or Tebuconazole (as registered locally)",
        treatment_category="Systemic Foliar Fungicide",
        application_instructions="Treat promptly at early detection on susceptible cultivars following approved product label instructions and local agricultural department/ICAR-IIWBR advisories.",
        non_chemical_controls=[
            "Remove early infected foci where practical and eliminate volunteer wheat hosts between seasons.",
            "Maintain balanced fertilization and avoid excess nitrogen.",
        ],
        prevention_measures=[
            "Grow locally recommended yellow-rust-resistant wheat varieties.",
            "Avoid planting the same susceptible variety over large contiguous areas year after year.",
        ],
        follow_up_monitoring=[
            "Scout cool, shaded field margins and low-lying damp patches every 5 days during cool weather.",
            "Check flag leaves closely through heading and grain fill.",
        ],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Prompt detection and flag-leaf protection substantially reduce yield loss; delayed control during cool humid spells can cause severe loss. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=[
            "Report suspected yellow rust hotspots to local agriculture department/KVK.",
            "Follow registered label guidance immediately if stripes appear on upper leaves.",
        ],
        source_ref="ICAR-IIWBR Stripe Rust Advisory",
    ),

    # ═══════════════════════════════════════════════════════════════════════
    # CORN / MAIZE
    # ═══════════════════════════════════════════════════════════════════════
    "Corn___Healthy": _healthy_entry("Corn (Maize)", "ICAR-IIMR / Extension IPM"),
    "Healthy Corn (Maize) Plant": _healthy_entry("Corn (Maize)", "ICAR-IIMR / Extension IPM"),
    "Corn___Common_Rust": _entry(
        crop="Corn (Maize)",
        disease_name="Corn Common Rust",
        pathogen="Puccinia sorghi",
        disease_type="Fungal",
        visible_symptoms=[
            "Elongated, powdery cinnamon-brown pustules appearing on both upper and lower leaf surfaces.",
            "Favored by cool-to-moderate temperatures and high humidity.",
        ],
        recommended_product_generic="Registered foliar fungicide (e.g., Azoxystrobin, Pyraclostrobin, or Mancozeb — only if severity warrants on susceptible hybrids)",
        active_ingredient="Mancozeb or Azoxystrobin / Propiconazole (per local registration)",
        treatment_category="Foliar Fungicide (Conditional)",
        application_instructions="Often stays mild on tolerant field corn hybrids; apply only if disease progresses rapidly on ear leaves or sweet corn, following approved product label instructions and PHI.",
        non_chemical_controls=[
            "Avoid excessive nitrogen fertilizer and promote good air circulation.",
            "Incorporate or remove heavily affected crop residues post-harvest.",
        ],
        prevention_measures=[
            "Select rust-tolerant maize hybrids suited to your region.",
            "Follow timely sowing dates to avoid cool, humid peak rust windows.",
        ],
        follow_up_monitoring=[
            "Monitor ear leaves and leaves above the ear during tasseling and silking.",
        ],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Generally low-to-moderate impact on resistant hybrids; timely action protects upper leaves during grain fill. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=[
            "Check whether pustules are reaching the ear leaf before deciding on chemical spray.",
            "Monitor weekly during humid weather.",
        ],
        source_ref="ICAR-IIMR / UC IPM Corn Rust Guidelines",
    ),
    "Corn (Maize) with Common Rust": _entry(
        crop="Corn (Maize)",
        disease_name="Corn Common Rust",
        pathogen="Puccinia sorghi",
        disease_type="Fungal",
        visible_symptoms=[
            "Elongated, powdery cinnamon-brown pustules appearing on both upper and lower leaf surfaces.",
            "Favored by cool-to-moderate temperatures and high humidity.",
        ],
        recommended_product_generic="Registered foliar fungicide (e.g., Mancozeb or Azoxystrobin — only if severity warrants)",
        active_ingredient="Mancozeb or Azoxystrobin / Propiconazole (per local registration)",
        treatment_category="Foliar Fungicide (Conditional)",
        application_instructions="Apply only if lesions are progressing aggressively on susceptible crops/ear leaves, strictly following approved product label instructions and PHI.",
        non_chemical_controls=[
            "Maintain balanced fertility and proper plant spacing.",
            "Manage crop residues after harvest.",
        ],
        prevention_measures=["Choose rust-resistant maize hybrids.", "Follow recommended sowing windows."],
        follow_up_monitoring=["Scout ear leaves weekly through silking and grain fill."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Usually manageable on tolerant hybrids; early monitoring keeps upper leaves healthy. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Track lesion progression on upper/ear leaves.", "Maintain balanced nutrition."],
        source_ref="ICAR-IIMR / UC IPM Corn Rust Guidelines",
    ),
    "Corn___Gray_Leaf_Spot": _entry(
        crop="Corn (Maize)",
        disease_name="Corn Gray Leaf Spot",
        pathogen="Cercospora zeae-maydis",
        disease_type="Fungal",
        visible_symptoms=[
            "Narrow, rectangular tan-to-gray lesions bounded sharply by parallel leaf veins.",
            "Lower leaves are typically infected first and lesions gradually move upward under prolonged humidity.",
        ],
        recommended_product_generic="Registered foliar fungicide (e.g., Azoxystrobin, Pyraclostrobin, or Propiconazole — check local registration)",
        active_ingredient="Azoxystrobin / Propiconazole (as registered locally)",
        treatment_category="Systemic Foliar Fungicide",
        application_instructions="If disease pressure threatens the ear leaf around tasseling/silking on a susceptible hybrid, apply a registered fungicide per the approved product label and PHI.",
        non_chemical_controls=[
            "Practice crop rotation with non-host crops (e.g., legumes/soybean) to reduce overwintering inoculum.",
            "Manage/incorporate surface corn residue where conservation rules allow.",
            "Avoid excessive irrigation late in the day that prolongs leaf wetness.",
        ],
        prevention_measures=[
            "Plant hybrids with strong Gray Leaf Spot resistance ratings.",
            "Ensure proper plant spacing for airflow and faster leaf drying.",
        ],
        follow_up_monitoring=[
            "Check lower leaves prior to tasseling and re-inspect the ear leaf every 7–10 days during wet weather.",
        ],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Existing rectangular lesions remain, but protecting the ear leaf and upper canopy preserves much of the yield potential. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Rotate crops next season.", "Protect upper canopy leaves during grain filling."],
        source_ref="Purdue Extension / ICAR-IIMR Maize Disease Guide",
    ),
    "Corn (Maize) with Cercospora and Gray Leaf Spot": _entry(
        crop="Corn (Maize)",
        disease_name="Corn Gray Leaf Spot (Cercospora Leaf Spot)",
        pathogen="Cercospora zeae-maydis",
        disease_type="Fungal",
        visible_symptoms=[
            "Narrow rectangular gray-to-tan lesions restricted strictly between parallel leaf veins.",
            "Starts on lower leaves and progresses upward during warm, humid conditions.",
        ],
        recommended_product_generic="Registered foliar fungicide (e.g., Azoxystrobin or Propiconazole — check local registration)",
        active_ingredient="Azoxystrobin / Propiconazole (as registered locally)",
        treatment_category="Systemic Foliar Fungicide",
        application_instructions="Follow the approved product label instructions and local extension thresholds before spraying, especially protecting the ear leaf.",
        non_chemical_controls=["Rotate with non-host crops.", "Manage infected maize residue after harvest."],
        prevention_measures=["Select resistant maize hybrids.", "Avoid overly dense canopies."],
        follow_up_monitoring=["Scout lower-to-ear leaves regularly before and after tasseling."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Moderate recovery prospects for upper leaves with timely management and crop rotation. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Protect ear leaves from upward spread.", "Plan non-host rotation for next season."],
        source_ref="Purdue Extension / ICAR-IIMR Maize Disease Guide",
    ),
    "Corn (Maize) with Northern Leaf Blight": _entry(
        crop="Corn (Maize)",
        disease_name="Corn Northern Leaf Blight",
        pathogen="Exserohilum turcicum",
        disease_type="Fungal",
        visible_symptoms=[
            "Long, elliptical cigar-shaped grayish-green to tan lesions (often several centimeters long) running parallel to leaf edges.",
            "Dark velvety spores may develop inside lesions during humid weather.",
        ],
        recommended_product_generic="Registered foliar fungicide (e.g., Mancozeb, Azoxystrobin, or Propiconazole — check local registration)",
        active_ingredient="Mancozeb or Azoxystrobin / Propiconazole (per local registration)",
        treatment_category="Foliar Fungicide",
        application_instructions="If lesions threaten the ear leaf early in reproduction, apply a registered fungicide following approved product label instructions and PHI.",
        non_chemical_controls=["Rotate away from maize for 1–2 seasons.", "Reduce/incorporate infected crop residue after harvest."],
        prevention_measures=["Plant hybrids with genetic resistance (Ht genes / polygenic tolerance).", "Maintain balanced plant nutrition."],
        follow_up_monitoring=["Re-check upper leaves after wet, cool spells or heavy dew."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="New growth remains clean if spread is halted early; severe early blighting reduces photosynthetic area. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Monitor ear leaf health weekly.", "Rotate out of maize next season."],
        source_ref="Cornell / ICAR-IIMR Maize Pathology Guide",
    ),

    # ═══════════════════════════════════════════════════════════════════════
    # POTATO
    # ═══════════════════════════════════════════════════════════════════════
    "Potato___Healthy": _healthy_entry("Potato", "ICAR-CPRI Shimla"),
    "Healthy Potato Plant": _healthy_entry("Potato", "ICAR-CPRI Shimla"),
    "Potato___Early_Blight": _entry(
        crop="Potato",
        disease_name="Potato Early Blight",
        pathogen="Alternaria solani",
        disease_type="Fungal",
        visible_symptoms=[
            "Dark brown-to-black circular spots showing concentric 'target-board' rings, typically starting on older lower leaves.",
            "Yellowing surrounding lesions, leading to premature leaf drop if unchecked.",
        ],
        recommended_product_generic="Registered protectant/systemic fungicide (e.g., Mancozeb, Chlorothalonil, or Azoxystrobin — check local registration)",
        active_ingredient="Mancozeb or Chlorothalonil / Azoxystrobin (per local registration)",
        treatment_category="Protectant / Systemic Fungicide",
        application_instructions="Begin/adjust management based on disease scouting and apply registered products strictly according to the approved product label and PHI, rotating FRAC modes of action.",
        non_chemical_controls=[
            "Remove and destroy severely affected lower leaves in small plots.",
            "Avoid overhead irrigation late in the afternoon; irrigate at the base when feasible.",
            "Maintain adequate nitrogen and potassium nutrition (stressed plants are more susceptible).",
            "Destroy crop residues after harvest and rotate with non-solanaceous crops.",
        ],
        prevention_measures=[
            "Use certified disease-free seed tubers.",
            "Practice a 2–3 year rotation away from potato, tomato, and brinjal.",
            "Ensure good field drainage and balanced fertilization.",
        ],
        follow_up_monitoring=[
            "Inspect lower leaves weekly and check tubers at harvest for leathery dark sunken lesions.",
        ],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Good outlook for protecting upper foliage and tubers when detected on lower leaves and managed early. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Support balanced crop vigor.", "Remove fallen infected leaves and keep foliage dry."],
        source_ref="ICAR-CPRI Shimla Potato Protection Guide",
    ),
    "Potato with Early Blight": _entry(
        crop="Potato",
        disease_name="Potato Early Blight",
        pathogen="Alternaria solani",
        disease_type="Fungal",
        visible_symptoms=[
            "Dark brown spots with concentric 'target-board' rings starting on older lower leaves.",
            "Surrounding yellowing and gradual leaf drying.",
        ],
        recommended_product_generic="Registered protectant/systemic fungicide (e.g., Mancozeb, Chlorothalonil, or Azoxystrobin — check local registration)",
        active_ingredient="Mancozeb or Chlorothalonil / Azoxystrobin (per local registration)",
        treatment_category="Protectant / Systemic Fungicide",
        application_instructions="Apply strictly per the approved product label instructions, rotating modes of action, and observe PHI.",
        non_chemical_controls=["Maintain balanced fertility.", "Avoid evening overhead irrigation.", "Rotate with non-solanaceous crops."],
        prevention_measures=["Use certified disease-free seed tubers.", "Sanitize/remove crop debris after harvest."],
        follow_up_monitoring=["Scout lower canopy weekly for spreading concentric spots."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Good recovery outlook for upper canopy when caught early. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Maintain balanced crop nutrition.", "Monitor spread upward from lower leaves."],
        source_ref="ICAR-CPRI Shimla Potato Protection Guide",
    ),
    "Potato___Late_Blight": _entry(
        crop="Potato",
        disease_name="Potato Late Blight",
        pathogen="Phytophthora infestans",
        disease_type="Oomycete",
        visible_symptoms=[
            "Large, irregular dark water-soaked lesions on leaves and stems that turn brown-black quickly.",
            "Delicate white fuzzy mold growth visible on the underside of lesions during cool, wet, humid mornings.",
            "Can destroy entire fields rapidly during cool, rainy, foggy weather.",
        ],
        recommended_product_generic="Registered late-blight fungicide (e.g., Cymoxanil+Mancozeb, Metalaxyl-M+Mancozeb, or Mandipropamid — verify local registration & resistance advisories)",
        active_ingredient="Mancozeb / Cymoxanil / Metalaxyl-M / Mandipropamid (check local resistance advisories)",
        treatment_category="Oomycete-Targeted Fungicide",
        application_instructions="Treat urgently during conducive cool, wet weather according to approved product label instructions, local late-blight forecasting alerts, and PHI. Rotate FRAC groups to prevent resistance.",
        non_chemical_controls=[
            "Immediately remove and safely destroy isolated heavily blighted plants (do not compost).",
            "Improve field drainage and avoid overhead irrigation during cool, humid periods.",
            "Hill up soil well around tubers to reduce spore wash-down onto potatoes.",
            "Destroy cull piles and volunteer potato plants.",
        ],
        prevention_measures=[
            "Use certified disease-free seed tubers and tolerant varieties.",
            "Follow regional late-blight early warning bulletins (e.g., ICAR-CPRI Indo-Blightcast).",
        ],
        follow_up_monitoring=[
            "Inspect fields every 2–3 days during cool, foggy, rainy spells and check stems and tubers.",
        ],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Urgent action required: late blight spreads rapidly. Early containment can save healthy upper stems and tubers, whereas advanced infections cause severe yield loss. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Remove/destroy heavily infected foci immediately.", "Ensure soil hilling and field drainage.", "Follow local late-blight advisory strictly."],
        source_ref="ICAR-CPRI Shimla Late Blight Management Guide",
    ),
    "Potato with Late Blight": _entry(
        crop="Potato",
        disease_name="Potato Late Blight",
        pathogen="Phytophthora infestans",
        disease_type="Oomycete",
        visible_symptoms=[
            "Large irregular water-soaked brown-black lesions on leaves/stems.",
            "White downy growth on leaf undersides during high humidity.",
        ],
        recommended_product_generic="Registered late-blight fungicide (e.g., Cymoxanil+Mancozeb, Metalaxyl-M+Mancozeb, or Mandipropamid — check local registration)",
        active_ingredient="Mancozeb / Cymoxanil / Metalaxyl-M / Mandipropamid (per local registration)",
        treatment_category="Oomycete-Targeted Fungicide",
        application_instructions="Act promptly during cool, wet weather following approved product label instructions and PHI.",
        non_chemical_controls=["Remove heavily blighted plants safely.", "Hill up soil to protect tubers.", "Improve drainage."],
        prevention_measures=["Plant certified clean seed tubers.", "Eliminate cull piles and volunteers."],
        follow_up_monitoring=["Scout every 2–3 days during cool, humid, rainy periods."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="High-urgency disease; prompt action helps protect remaining healthy stems and tubers. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Isolate and destroy severely infected plants.", "Hill soil well and monitor daily during rain."],
        source_ref="ICAR-CPRI Shimla Late Blight Management Guide",
    ),

    # ═══════════════════════════════════════════════════════════════════════
    # TOMATO
    # ═══════════════════════════════════════════════════════════════════════
    "Healthy Tomato Plant": _healthy_entry("Tomato", "ICAR-IIHR Bengaluru"),
    "Tomato with Early Blight": _entry(
        crop="Tomato",
        disease_name="Tomato Early Blight",
        pathogen="Alternaria solani",
        disease_type="Fungal",
        visible_symptoms=[
            "Brown-to-black circular lesions with concentric target-like rings on older lower leaves.",
            "Yellow halo surrounding spots, causing lower leaf drop and fruit sunscald risk.",
        ],
        recommended_product_generic="Registered fungicide (e.g., Mancozeb, Chlorothalonil, or Azoxystrobin — check local registration)",
        active_ingredient="Mancozeb / Chlorothalonil / Azoxystrobin (per local registration)",
        treatment_category="Protectant / Systemic Fungicide",
        application_instructions="Apply registered fungicides strictly per approved product label instructions, rotating modes of action, and observe the Pre-Harvest Interval (PHI).",
        non_chemical_controls=[
            "Prune/remove heavily diseased lower leaves and improve canopy airflow via staking.",
            "Mulch soil to prevent rain splash of soil-borne spores onto lower leaves.",
            "Water at the base rather than overhead.",
        ],
        prevention_measures=["Rotate away from tomato/potato/brinjal for 2–3 years.", "Use clean certified seeds and resistant varieties."],
        follow_up_monitoring=["Scout lower leaves weekly and verify stem/fruit collars remain lesion-free."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Good outlook for protecting upper foliage and fruit when caught early on lower leaves. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Prune diseased bottom leaves.", "Mulch around base and switch to drip/base watering."],
        source_ref="ICAR-IIHR Bengaluru / Cornell Extension",
    ),
    "Tomato with Late Blight": _entry(
        crop="Tomato",
        disease_name="Tomato Late Blight",
        pathogen="Phytophthora infestans",
        disease_type="Oomycete",
        visible_symptoms=[
            "Large greasy dark green-to-brown water-soaked patches on leaves and stems.",
            "White powdery/fuzzy growth on leaf undersides under cool, wet conditions; firm brown blotches on fruit.",
        ],
        recommended_product_generic="Registered oomycete fungicide (e.g., Cymoxanil+Mancozeb, Mandipropamid, or Copper-based protectant — verify local registration)",
        active_ingredient="Mancozeb / Cymoxanil / Mandipropamid / Copper hydroxide (per local registration)",
        treatment_category="Oomycete-Targeted Fungicide",
        application_instructions="Act promptly during cool, wet spells strictly per the approved product label and PHI.",
        non_chemical_controls=["Bag and remove severely blighted plants safely (do not compost).", "Stake plants for airflow and avoid wet foliage overnight."],
        prevention_measures=["Grow late-blight-tolerant varieties.", "Separate tomato plots from potato plots where possible."],
        follow_up_monitoring=["Inspect leaves, stems, and fruits every 2–3 days during humid/rainy periods."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Urgent disease: fast action can halt spread to uninfected plants and green fruits. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Remove severely infected plants immediately.", "Maintain base-only watering and maximum airflow."],
        source_ref="ICAR-IIHR Bengaluru / UC IPM",
    ),
    "Tomato with Bacterial Spot": _entry(
        crop="Tomato",
        disease_name="Tomato Bacterial Spot",
        pathogen="Xanthomonas spp.",
        disease_type="Bacterial",
        visible_symptoms=[
            "Small dark water-soaked circular spots on leaves that turn dark brown/black, sometimes with yellow halos.",
            "Raised, scabby, dark brown spots may develop on green fruit.",
        ],
        recommended_product_generic="Registered copper-based bactericide (often used with mancozeb where legally registered — check local guidance)",
        active_ingredient="Copper hydroxide / Copper oxychloride (per local registration)",
        treatment_category="Protectant Bactericide",
        application_instructions="Confirm bacterial diagnosis; follow the approved product label and PHI. Avoid working in fields while foliage is wet.",
        non_chemical_controls=["Avoid overhead watering.", "Do not prune or handle plants while wet.", "Remove severely affected plant debris after harvest."],
        prevention_measures=["Use certified pathogen-free seed/transplants.", "Rotate out of tomato/pepper for 2+ years."],
        follow_up_monitoring=["Re-check after rainstorms that splash bacteria onto healthy foliage."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Spread can be slowed; spotted leaves and fruits do not heal, though new growth stays cleaner in dry weather. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Stop overhead irrigation.", "Avoid handling wet plants."],
        source_ref="UC IPM / ICAR-IIHR Tomato Disease Guide",
    ),
    "Tomato with Leaf Mold": _entry(
        crop="Tomato",
        disease_name="Tomato Leaf Mold",
        pathogen="Passalora fulva (syn. Fulvia fulva)",
        disease_type="Fungal",
        visible_symptoms=[
            "Pale green-to-yellow patches on the upper leaf surface.",
            "Olive-green to grayish-purple velvety fungal mold on the corresponding leaf underside.",
            "Very common in high-humidity greenhouses/polyhouses and dense canopies.",
        ],
        recommended_product_generic="Registered protectant/systemic fungicide (e.g., Chlorothalonil, Mancozeb, or Azoxystrobin — check local registration)",
        active_ingredient="Chlorothalonil / Mancozeb / Azoxystrobin (per local registration)",
        treatment_category="Foliar Fungicide",
        application_instructions="Prioritize reducing humidity and airflow first; if needed, follow approved product label instructions and PHI.",
        non_chemical_controls=["Increase ventilation and spacing.", "Lower polyhouse/greenhouse humidity.", "Remove severely affected lower leaves."],
        prevention_measures=["Use leaf-mold-resistant hybrids.", "Water at base early in the day."],
        follow_up_monitoring=["Monitor lower-to-middle leaf undersides during humid spells."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Good recovery outlook once humidity is lowered and airflow restored. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Ventilate/prune dense foliage.", "Remove infected lower leaves."],
        source_ref="Cornell Extension / TNAU Agritech Portal",
    ),
    "Tomato with Septoria Leaf Spot": _entry(
        crop="Tomato",
        disease_name="Tomato Septoria Leaf Spot",
        pathogen="Septoria lycopersici",
        disease_type="Fungal",
        visible_symptoms=[
            "Numerous small circular spots with light gray/tan centers, dark brown borders, and tiny black specks inside the center.",
            "Starts on lower leaves and progresses upward after wet weather.",
        ],
        recommended_product_generic="Registered protectant fungicide (e.g., Chlorothalonil, Mancozeb, or Copper-based fungicide — check local registration)",
        active_ingredient="Chlorothalonil / Mancozeb / Copper hydroxide (per local registration)",
        treatment_category="Protectant Fungicide",
        application_instructions="Follow approved product label instructions and PHI; apply thoroughly to protect remaining upper foliage.",
        non_chemical_controls=["Remove infected lower leaves.", "Apply clean mulch under plants to block soil splash.", "Avoid overhead watering."],
        prevention_measures=["Rotate away from tomato for 2–3 years.", "Remove all tomato residue post-harvest."],
        follow_up_monitoring=["Inspect lower canopy after every rain event."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="New upper foliage can be protected well if lower infected leaves are removed promptly. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Strip affected lower leaves.", "Add mulch and water only at soil level."],
        source_ref="Penn State Extension / UC IPM",
    ),
    "Tomato with Spider Mites or Two-spotted Spider Mite": _entry(
        crop="Tomato",
        disease_name="Tomato Two-Spotted Spider Mite Infestation",
        pathogen="Tetranychus urticae (arachnid pest, not a fungus/virus)",
        disease_type="Pest",
        visible_symptoms=[
            "Fine yellow/white stippling (pinpoint dots) on upper leaf surfaces, turning bronzed or dry.",
            "Fine silky webbing visible on leaf undersides and growing tips during heavy infestation.",
            "Favored by hot, dry, dusty conditions.",
        ],
        recommended_product_generic="Registered miticide/acaricide (e.g., Abamectin, Spiromesifen, or wettable sulfur where registered — check local guidance; avoid broad-spectrum pyrethroids that flare mites)",
        active_ingredient="Spiromesifen / Abamectin / Sulfur (as registered locally)",
        treatment_category="Miticide / Acaricide (Pest Control)",
        application_instructions="Do NOT use standard fungicides for mites. Confirm presence of tiny moving mites or webbing under a hand lens, then apply a locally registered miticide per approved product label and PHI, targeting leaf undersides.",
        non_chemical_controls=[
            "Spray forceful streams of water onto leaf undersides to dislodge mites in small plantings.",
            "Conserve natural predators (predatory mites, lady beetles).",
            "Reduce dusty conditions along field edges and avoid water stress.",
        ],
        prevention_measures=["Control weeds around field margins.", "Inspect transplants carefully before planting."],
        follow_up_monitoring=["Check undersides of middle and lower leaves with a magnifier 5–7 days after intervention."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS + [
            "Avoid unnecessary broad-spectrum insecticides that kill predatory mites and worsen outbreaks.",
        ],
        recovery_outlook="New growth recovers well once mite population is brought under control and plants are irrigated adequately. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Confirm mites on leaf undersides.", "Irrigate adequately to reduce drought stress.", "Conserve beneficial predators."],
        source_ref="UC IPM / ICAR-IIHR Pest Management Guide",
    ),
    "Tomato with Target Spot": _entry(
        crop="Tomato",
        disease_name="Tomato Target Spot",
        pathogen="Corynespora cassiicola",
        disease_type="Fungal",
        visible_symptoms=[
            "Small pinpoint dark spots expanding into circular brown lesions with concentric rings and light-brown centers.",
            "Affects leaves, stems, and fruit under warm, humid conditions.",
        ],
        recommended_product_generic="Registered foliar fungicide (e.g., Azoxystrobin, Chlorothalonil, or Mancozeb — check local registration)",
        active_ingredient="Chlorothalonil / Mancozeb / Azoxystrobin (per local registration)",
        treatment_category="Foliar Fungicide",
        application_instructions="Follow approved product label instructions, rotate FRAC modes of action, and observe PHI.",
        non_chemical_controls=["Improve airflow via pruning and staking.", "Avoid evening overhead irrigation.", "Remove infected debris after harvest."],
        prevention_measures=["Rotate away from susceptible hosts (tomato, cucumber, soybean).", "Use pathogen-free transplants."],
        follow_up_monitoring=["Inspect lower/inner canopy and developing fruit weekly during warm, humid weather."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Moderate to good protection of new foliage and fruit when detected early. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Improve canopy ventilation.", "Remove fallen infected leaves."],
        source_ref="UF/IFAS Extension Tomato Target Spot Guide",
    ),
    "Tomato Yellow Leaf Curl Virus": _entry(
        crop="Tomato",
        disease_name="Tomato Yellow Leaf Curl Virus (TYLCV)",
        pathogen="Tomato yellow leaf curl virus (Begomovirus, vectored by whitefly Bemisia tabaci)",
        disease_type="Viral",
        visible_symptoms=[
            "Severe upward curling and cupping of leaves with pronounced yellowing along leaf margins and between veins.",
            "Stunted plant growth, small leaves, and reduced fruit set.",
        ],
        recommended_product_generic="NO cure or direct pesticide exists for the virus. Fungicides do NOT work. Only manage the whitefly vector if advised by KVK.",
        active_ingredient="Not applicable for virus (vector management follows local IPM/label guidance only)",
        treatment_category="No Direct Chemical Cure (Viral Disease)",
        application_instructions="Do NOT apply fungicides to cure a virus. Rogue (remove and bury/bag) severely infected young plants to stop spread, and consult local KVK for integrated whitefly vector management if whiteflies are present.",
        non_chemical_controls=[
            "Promptly uproot and destroy severely infected plants to reduce the virus source.",
            "Install yellow sticky traps to monitor and reduce whitefly populations.",
            "Use fine insect-proof netting (40–50 mesh) for nurseries and protected cultivation.",
            "Keep surrounding weeds controlled as they host whiteflies and viruses.",
        ],
        prevention_measures=[
            "Plant TYLCV-resistant/tolerant tomato hybrids.",
            "Raise healthy seedlings inside insect-proof net houses.",
            "Avoid planting new tomato crops adjacent to old heavily infected fields.",
        ],
        follow_up_monitoring=[
            "Inspect young growing tips and leaf undersides regularly for adult whiteflies and nymphs.",
        ],
        precautions=[
            "Fungicides and bactericides cannot cure viral infections.",
            "If vector control insecticides are advised by KVK, follow all approved product label precautions, PPE, and pollinator-safety rules.",
        ],
        recovery_outlook="Infected plants do NOT recover from viral infection; management focuses on protecting uninfected plants and reducing yield loss in the rest of the field. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Remove/isolate heavily infected young plants.", "Deploy yellow sticky traps for whiteflies.", "Protect neighboring healthy plants."],
        source_ref="ICAR-IIHR Bengaluru / UC IPM TYLCV Management Guide",
        chemical_applicable=False,
    ),
    "Tomato Mosaic Virus": _entry(
        crop="Tomato",
        disease_name="Tomato Mosaic Virus (ToMV)",
        pathogen="Tomato mosaic virus (Tobamovirus — mechanically transmitted)",
        disease_type="Viral",
        visible_symptoms=[
            "Mottled light-green and dark-green mosaic pattern across leaves.",
            "Leaves may become slightly distorted, curled, or fern-like with reduced vigor.",
        ],
        recommended_product_generic="NO chemical cure exists for viral diseases. Do NOT spray fungicides or insecticides for ToMV.",
        active_ingredient="Not applicable (strict sanitation is the only effective control)",
        treatment_category="No Direct Chemical Cure (Viral Disease)",
        application_instructions="There is no pesticide cure. Focus strictly on sanitation: wash hands and tools with soap/disinfectant, and carefully remove severely infected plants without brushing healthy plants.",
        non_chemical_controls=[
            "Uproot and destroy severely affected plants; bag carefully before moving through the field.",
            "Sanitize hands, pruning shears, and stakes between plants (soap solution or recommended disinfectant).",
            "Handle healthy plants first and infected rows last.",
            "Avoid tobacco use while handling tomato plants (related tobamoviruses transmit easily by touch).",
        ],
        prevention_measures=[
            "Use certified virus-free seeds and ToMV-resistant tomato varieties.",
            "Remove solanaceous weeds around the field.",
        ],
        follow_up_monitoring=[
            "Scout neighboring plants weekly for emerging mosaic mottling.",
        ],
        precautions=[
            "Never spray fungicides or insecticides expecting to cure a viral mosaic disease.",
        ],
        recovery_outlook="Infected plants do not recover from ToMV; strict sanitation prevents rapid spread to healthy plants. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Sanitize hands and tools immediately.", "Remove severely infected plants carefully.", "Use resistant seed next season."],
        source_ref="Cornell Extension / ICAR-IIHR Viral Disease Guide",
        chemical_applicable=False,
    ),

    # ═══════════════════════════════════════════════════════════════════════
    # BELL PEPPER
    # ═══════════════════════════════════════════════════════════════════════
    "Healthy Bell Pepper Plant": _healthy_entry("Bell Pepper", "ICAR-IIHR / UC IPM"),
    "Bell Pepper with Bacterial Spot": _entry(
        crop="Bell Pepper",
        disease_name="Bell Pepper Bacterial Spot",
        pathogen="Xanthomonas spp.",
        disease_type="Bacterial",
        visible_symptoms=[
            "Small water-soaked dark brown-to-black spots on leaves, sometimes turning yellow and dropping prematurely.",
            "Raised wart-like scabby spots on pepper fruits.",
        ],
        recommended_product_generic="Registered copper-based bactericide (verify local registration)",
        active_ingredient="Copper hydroxide / Copper oxychloride (per local registration)",
        treatment_category="Protectant Bactericide",
        application_instructions="Apply only locally registered copper-based products following approved product label instructions and PHI. Avoid entering wet fields.",
        non_chemical_controls=["Switch to drip/base irrigation.", "Avoid handling wet foliage.", "Remove infected crop debris after harvest."],
        prevention_measures=["Plant certified clean seeds and resistant varieties.", "Rotate out of pepper/tomato for 2+ years."],
        follow_up_monitoring=["Inspect lower foliage and fruits after rain events."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Helps slow further spread; heavily spotted leaves may drop while new growth in dry weather remains healthier. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Avoid overhead watering.", "Sanitize tools and avoid working wet plots."],
        source_ref="UC IPM Pepper Disease Guide",
    ),

    # ═══════════════════════════════════════════════════════════════════════
    # GRAPE
    # ═══════════════════════════════════════════════════════════════════════
    "Healthy Grape Plant": _healthy_entry("Grape", "ICAR-NRC Grapes Pune"),
    "Grape with Black Rot": _entry(
        crop="Grape",
        disease_name="Grape Black Rot",
        pathogen="Guignardia bidwellii",
        disease_type="Fungal",
        visible_symptoms=[
            "Small reddish-brown circular spots on leaves with dark borders and tiny black fruiting dots.",
            "Affected berries turn brown, shrivel into hard black 'mummies'.",
        ],
        recommended_product_generic="Registered grape fungicide (e.g., Mancozeb, Captan, or Myclobutanil — check local registration)",
        active_ingredient="Mancozeb / Captan / Myclobutanil (per local registration)",
        treatment_category="Protectant / Systemic Fungicide",
        application_instructions="Follow approved product label instructions and PHI, prioritizing cluster protection around bloom to early fruit set.",
        non_chemical_controls=["Remove and destroy mummified berries and infected canes during dormancy.", "Open the canopy through pruning for fast drying."],
        prevention_measures=["Maintain good vineyard airflow.", "Sanitize pruning waste before the next season."],
        follow_up_monitoring=["Check leaves and young clusters regularly after warm rains."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Protects remaining healthy clusters when caught early; shriveled berries do not recover. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Remove mummified berries.", "Prune canopy for better airflow."],
        source_ref="Cornell Vineyard IPM / ICAR-NRC Grapes",
    ),
    "Grape with Esca (Black Measles)": _entry(
        crop="Grape",
        disease_name="Grape Esca (Black Measles)",
        pathogen="Complex of wood-inhabiting fungi (Phaeomoniella, Phaeoacremonium, Fomitiporia spp.)",
        disease_type="Fungal",
        visible_symptoms=[
            "Distinctive 'tiger-stripe' pattern on leaves (yellow or red-brown patches between green veins).",
            "Tiny dark purple/black speckles on berry skins in some seasons.",
        ],
        recommended_product_generic="No curative foliar spray exists for established wood infection. Consult vineyard specialist on pruning-wound protectants.",
        active_ingredient="Not applicable for foliar cure (wound protectants per local registration)",
        treatment_category="Wood-Disease Management (Cultural Primary)",
        application_instructions="Do not spray foliar fungicides expecting to cure internal wood decay. Protect fresh pruning wounds with locally registered wound sealants/protectants per label instructions.",
        non_chemical_controls=[
            "Prune during dry weather to minimize spore entry through wounds.",
            "Remove dead wood/cordons carefully and destroy infected prunings outside the vineyard.",
            "Minimize stress (avoid extreme water stress or over-cropping).",
        ],
        prevention_measures=["Use clean certified nursery grafts.", "Disinfect pruning tools between vines."],
        follow_up_monitoring=["Tag symptomatic vines and inspect annually for recurring tiger-striping or sudden collapse."],
        precautions=["Avoid unnecessary foliar fungicide sprays; focus on pruning hygiene."],
        recovery_outlook="Chronic wood disease; affected vines may fluctuate year to year. Sanitation extends productive vine life. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Tag affected vines.", "Practice dry-weather pruning and tool sanitation."],
        source_ref="UC IPM Grape Esca Guide",
        chemical_applicable=False,
    ),
    "Grape with Isariopsis Leaf Spot": _entry(
        crop="Grape",
        disease_name="Grape Isariopsis Leaf Spot",
        pathogen="Pseudocercospora vitis (syn. Isariopsis clavispora)",
        disease_type="Fungal",
        visible_symptoms=[
            "Dark brown to black irregular angular spots on leaves, often with yellow margins and premature defoliation.",
        ],
        recommended_product_generic="Registered grape fungicide (e.g., Mancozeb or Copper-based fungicide — check local registration)",
        active_ingredient="Mancozeb / Copper oxychloride (per local registration)",
        treatment_category="Protectant Fungicide",
        application_instructions="Apply strictly per the approved product label and PHI when disease spreads during humid post-monsoon weather.",
        non_chemical_controls=["Collect and destroy fallen infected leaves.", "Improve canopy airflow through pruning."],
        prevention_measures=["Ensure proper drainage and balanced vine nutrition."],
        follow_up_monitoring=["Monitor mature leaves during humid late-season weather."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Good outlook for protecting remaining active leaves and next season's buds. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Clear fallen leaves.", "Maintain balanced vine nutrition."],
        source_ref="ICAR-NRC Grapes Pune",
    ),

    # ═══════════════════════════════════════════════════════════════════════
    # APPLE
    # ═══════════════════════════════════════════════════════════════════════
    "Healthy Apple": _healthy_entry("Apple", "Cornell / Penn State Fruit Extension"),
    "Apple Scab": _entry(
        crop="Apple",
        disease_name="Apple Scab",
        pathogen="Venturia inaequalis",
        disease_type="Fungal",
        visible_symptoms=[
            "Olive-green to velvety dark-brown/black spots on leaves and fruit.",
            "Infected leaves may curl, yellow, and drop early.",
        ],
        recommended_product_generic="Registered orchard fungicide (e.g., Captan, Mancozeb, or Difenoconazole — check local registration)",
        active_ingredient="Captan / Mancozeb / Difenoconazole (per local registration)",
        treatment_category="Protectant / Systemic Fungicide",
        application_instructions="Follow approved product label instructions, PHI, and regional apple scab infection-period bulletins.",
        non_chemical_controls=["Rake and destroy/compost fallen autumn leaves to cut overwintering spores.", "Prune canopy to speed leaf drying."],
        prevention_measures=["Choose scab-resistant apple cultivars for new plantings."],
        follow_up_monitoring=["Scout young shoots and fruit closely during cool wet spring weather."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Good outlook for protecting newer foliage and fruit when managed promptly. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Sanitize fallen leaves.", "Prune for sunlight and airflow."],
        source_ref="Cornell / ICAR-CITH Srinagar",
    ),
    "Apple with Black Rot": _entry(
        crop="Apple",
        disease_name="Apple Black Rot (Frogeye Leaf Spot)",
        pathogen="Botryosphaeria obtusa",
        disease_type="Fungal",
        visible_symptoms=[
            "Circular brown leaf spots with purple borders ('frogeye' pattern).",
            "Can also cause firm brown-to-black fruit rot and limb cankers.",
        ],
        recommended_product_generic="Registered orchard fungicide (e.g., Captan or Thiophanate-methyl — check local registration)",
        active_ingredient="Captan / Thiophanate-methyl (per local registration)",
        treatment_category="Foliar Fungicide",
        application_instructions="Follow approved product label instructions and PHI alongside strict orchard sanitation.",
        non_chemical_controls=["Prune out dead wood, cankers, and fire-blight-damaged twigs.", "Remove mummified fruit from trees and ground."],
        prevention_measures=["Maintain tree vigor and avoid bark injuries."],
        follow_up_monitoring=["Check pruned limbs and developing fruits regularly."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Sanitation combined with timely care effectively limits spread. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Remove dead wood and mummified apples."],
        source_ref="Penn State Extension Fruit Disease Guide",
    ),
    "Cedar Apple Rust": _entry(
        crop="Apple",
        disease_name="Cedar Apple Rust",
        pathogen="Gymnosporangium juniperi-virginianae",
        disease_type="Fungal",
        visible_symptoms=[
            "Bright yellow-to-orange spots on upper leaf surfaces, often with tiny black specks in the center.",
            "Tube-like structures may appear on leaf undersides.",
        ],
        recommended_product_generic="Registered rust fungicide (e.g., Myclobutanil or Mancozeb — check local registration)",
        active_ingredient="Myclobutanil / Mancozeb (per local registration)",
        treatment_category="Systemic / Protectant Fungicide",
        application_instructions="Follow approved product label instructions and PHI during spring spore release periods.",
        non_chemical_controls=["Remove nearby alternate host galls on juniper/cedar trees where practical."],
        prevention_measures=["Select rust-resistant apple cultivars."],
        follow_up_monitoring=["Scout upper leaves after spring rains."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Generally manageable with timely early-season care. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Inspect nearby juniper/cedar alternate hosts."],
        source_ref="Cornell Extension",
    ),

    # ═══════════════════════════════════════════════════════════════════════
    # OTHER PLANTVILLAGE CROPS
    # ═══════════════════════════════════════════════════════════════════════
    "Healthy Blueberry Plant": _healthy_entry("Blueberry", "University Extension IPM"),
    "Healthy Cherry Plant": _healthy_entry("Cherry", "University Extension IPM"),
    "Cherry with Powdery Mildew": _entry(
        crop="Cherry",
        disease_name="Cherry Powdery Mildew",
        pathogen="Podosphaera clandestina",
        disease_type="Fungal",
        visible_symptoms=[
            "White powdery fungal coating on young leaves, shoots, and occasionally fruits.",
            "Curled or distorted young shoot tips.",
        ],
        recommended_product_generic="Registered powdery mildew fungicide (e.g., Sulfur, Potassium bicarbonate, or Myclobutanil — check local registration)",
        active_ingredient="Wettable sulfur / Myclobutanil (per local registration)",
        treatment_category="Fungicide",
        application_instructions="Apply per approved product label instructions and PHI (note temperature limits on sulfur sprays).",
        non_chemical_controls=["Prune water sprouts and open canopy for airflow.", "Avoid excess nitrogen fertilizer."],
        prevention_measures=["Ensure sunny, airy orchard spacing."],
        follow_up_monitoring=["Inspect young shoot tips weekly during warm, dry-day/cool-night conditions."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Good outlook for protecting new shoots when caught early. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Prune densely shaded shoots.", "Moderate nitrogen inputs."],
        source_ref="UC IPM Cherry Guide",
    ),
    "Orange with Citrus Greening": _entry(
        crop="Citrus / Orange",
        disease_name="Citrus Greening (Huanglongbing / HLB)",
        pathogen="Candidatus Liberibacter asiaticus (bacterium vectored by Asian citrus psyllid)",
        disease_type="Bacterial",
        visible_symptoms=[
            "Asymmetrical blotchy mottling (yellow patches crossing leaf veins).",
            "Yellowed twigs, stunted growth, and small lopsided bitter fruits.",
        ],
        recommended_product_generic="NO cure exists for HLB. Consult your state horticulture department immediately; only certified psyllid vector IPM is used.",
        active_ingredient="Not applicable for curing HLB (confirmation requires lab PCR testing)",
        treatment_category="Quarantine / Referral & Vector Management",
        application_instructions="Do NOT apply standard fungicides. Because visual symptoms mimic zinc/iron deficiency, contact your local KVK / ICAR-CCRI horticulture specialist for lab confirmation before removing trees.",
        non_chemical_controls=[
            "Monitor and manage Asian citrus psyllid vectors per regional IPM guidance.",
            "Remove PCR-confirmed infected trees safely to protect healthy orchards.",
        ],
        prevention_measures=["Always plant certified HLB-free nursery stock from authorized screenhouses."],
        follow_up_monitoring=["Inspect flush shoots regularly for Asian citrus psyllids and confirm leaf mottling against nutrient deficiency."],
        precautions=["Report suspected HLB outbreaks to local horticulture authorities.", "Never rely solely on leaf image for tree removal without specialist/lab confirmation."],
        recovery_outlook="No known cure for infected trees; early specialist confirmation protects surrounding healthy orchards. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Request specialist/lab confirmation (distinguish from zinc deficiency).", "Inspect new flush for citrus psyllids."],
        source_ref="ICAR-CCRI Nagpur / UF-IFAS HLB Guide",
        chemical_applicable=False,
    ),
    "Healthy Peach Plant": _healthy_entry("Peach", "Penn State / UC IPM"),
    "Peach with Bacterial Spot": _entry(
        crop="Peach",
        disease_name="Peach Bacterial Spot",
        pathogen="Xanthomonas arboricola pv. pruni",
        disease_type="Bacterial",
        visible_symptoms=[
            "Small purple-brown angular leaf spots that may drop out creating a 'shot-hole' appearance.",
            "Premature leaf yellowing and drop; sunken spots on fruit.",
        ],
        recommended_product_generic="Registered dormant/foliar copper-based bactericide (check local registration — watch for copper leaf sensitivity)",
        active_ingredient="Copper hydroxide / Copper oxychloride (per local registration)",
        treatment_category="Protectant Bactericide",
        application_instructions="Strictly follow approved product label instructions, copper-sensitivity warnings, and PHI.",
        non_chemical_controls=["Maintain balanced tree vigor and avoid wind-driven sand injury using windbreaks."],
        prevention_measures=["Choose resistant peach cultivars for new orchards."],
        follow_up_monitoring=["Scout leaves after windy rainstorms."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Helps reduce spread in future seasons; shot-holed leaves remain scarred. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Reduce tree stress and maintain balanced nutrition."],
        source_ref="Penn State Extension Peach Guide",
    ),
    "Healthy Raspberry Plant": _healthy_entry("Raspberry", "University Extension IPM"),
    "Healthy Soybean Plant": _healthy_entry("Soybean", "ICAR-IISR Indore"),
    "Squash with Powdery Mildew": _entry(
        crop="Squash / Cucurbit",
        disease_name="Squash Powdery Mildew",
        pathogen="Podosphaera xanthii / Golovinomyces cichoracearum",
        disease_type="Fungal",
        visible_symptoms=[
            "White powdery spots on upper and lower leaf surfaces and petioles.",
            "Leaves eventually turn yellow, brown, and crisp.",
        ],
        recommended_product_generic="Registered powdery mildew fungicide (e.g., Sulfur, Potassium bicarbonate, or Azoxystrobin — check local registration)",
        active_ingredient="Wettable sulfur / Azoxystrobin (per local registration)",
        treatment_category="Foliar Fungicide",
        application_instructions="Apply strictly per approved product label instructions and PHI (note phytotoxicity warnings for sulfur in high heat).",
        non_chemical_controls=["Provide good plant spacing and sunlight.", "Avoid overhead watering and excess nitrogen."],
        prevention_measures=["Select powdery-mildew-resistant squash cultivars.", "Clear infected vines after harvest."],
        follow_up_monitoring=["Inspect shaded older leaves weekly."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="New leaves remain healthier when managed promptly. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Remove heavily whitened older leaves.", "Improve airflow around vines."],
        source_ref="UC IPM Cucurbit Guide",
    ),
    "Healthy Strawberry Plant": _healthy_entry("Strawberry", "UC IPM Strawberry Guide"),
    "Strawberry with Leaf Scorch": _entry(
        crop="Strawberry",
        disease_name="Strawberry Leaf Scorch",
        pathogen="Diplocarpon earlianum",
        disease_type="Fungal",
        visible_symptoms=[
            "Irregular dark purplish-red blotches scattered across upper leaf surfaces.",
            "Severe infection causes leaf edges to curl, dry, and appear 'scorched'.",
        ],
        recommended_product_generic="Registered strawberry fungicide (e.g., Captan or Azoxystrobin — check local registration)",
        active_ingredient="Captan / Azoxystrobin (per local registration)",
        treatment_category="Protectant / Systemic Fungicide",
        application_instructions="Follow approved product label instructions and PHI; protect newly emerging foliage.",
        non_chemical_controls=["Remove old/infected leaves after harvest.", "Switch to drip irrigation and avoid excessive nitrogen."],
        prevention_measures=["Plant certified clean stock and tolerant cultivars.", "Ensure good soil drainage and spacing."],
        follow_up_monitoring=["Inspect new leaves during warm, wet periods."],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Good recovery of new foliage once canopy airflow and moisture hygiene are restored. (Advisory estimate — not a guaranteed ML prediction.)",
        recovery_actions=["Prune heavily scorched older leaves.", "Water at base instead of overhead."],
        source_ref="Cornell / UC IPM Strawberry Guide",
    ),
}


def get_knowledge_entry(raw_label: str, fallback_crop: str = "Crop") -> Dict[str, Any]:
    """Lookup verified knowledge base entry for a model's exact predicted class label."""
    if raw_label in DISEASE_KNOWLEDGE_BASE:
        return DISEASE_KNOWLEDGE_BASE[raw_label]

    # Normalized fallback matching if casing or separators differ slightly
    norm = raw_label.strip().lower().replace("_", " ").replace("  ", " ")
    for key, val in DISEASE_KNOWLEDGE_BASE.items():
        if key.strip().lower().replace("_", " ").replace("  ", " ") == norm:
            return val

    # Safe honest fallback when no specific verified rule exists
    is_healthy = "healthy" in norm
    if is_healthy:
        return _healthy_entry(fallback_crop)

    return _entry(
        crop=fallback_crop,
        disease_name=raw_label.replace("___", " — ").replace("_", " "),
        pathogen="Confirm pathogen with agricultural specialist",
        disease_type="Fungal",
        visible_symptoms=[
            "Abnormal foliar markings detected by the AI classifier.",
            "Please confirm symptoms visually and consult a local Krishi Vigyan Kendra (KVK) for exact identification.",
        ],
        recommended_product_generic="Consult KVK / Agricultural Extension Officer for a registered product specific to your crop and confirmed disease.",
        active_ingredient="To be confirmed by specialist",
        treatment_category="Extension Advisory Required",
        application_instructions="Do not apply agrochemicals based solely on an unverified label. Confirm the diagnosis first and strictly follow approved product label instructions.",
        non_chemical_controls=[
            "Isolate or flag affected plants and remove dead/heavily affected leaves.",
            "Ensure good field drainage and balanced nutrition.",
        ],
        prevention_measures=[
            "Use certified seed/planting material and maintain proper spacing.",
        ],
        follow_up_monitoring=[
            "Re-scan or consult a KVK agronomist if symptoms expand over the next 3–7 days.",
        ],
        precautions=STANDARD_CHEMICAL_PRECAUTIONS,
        recovery_outlook="Advisory estimate unavailable until exact disease is confirmed in the field.",
        recovery_actions=["Monitor spread closely.", "Consult local agriculture officer."],
        source_ref="KrishiRaksha Safety Fallback Protocol",
        chemical_applicable=False,
    )

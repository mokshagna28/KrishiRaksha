import os
import sys
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.ml.predict import predict_heavy_rain_risk
from backend.ml.model_registry import model_registry

def test_everything():
    print("--- 1. Testing Model Registry ---")
    reg_model = model_registry.load_champion_model()
    meta = model_registry.get_metadata()
    print("Model Loaded:", reg_model is not None)
    print("Algorithm in Metadata:", meta.get("algorithm"))
    assert meta.get("algorithm") == "LogisticRegression", f"Expected LogisticRegression, got {meta.get('algorithm')}"

    print("\n--- 2. Testing Direct Inference ---")
    pred = predict_heavy_rain_risk(
        rainfall_history=[75.0, 50.0, 30.0, 10.0, 5.0, 0.0, 0.0],
        temperature=28.5,
        humidity=92.0,
        wind_speed=45.0,
        month=7,
        data_freshness="FRESH"
    )
    print("Prediction Result:", pred)
    assert pred["status"] == "SUCCESS"
    assert "heavy_rain_prob" in pred
    assert "confidence" in pred

    print("\n--- 3. Testing API Endpoints ---")
    client = TestClient(app)

    # ML metrics
    res = client.get("/api/ml/metrics")
    print("GET /api/ml/metrics:", res.status_code, res.json().get("algorithm"))
    assert res.status_code == 200
    assert res.json().get("algorithm") == "LogisticRegression"

    # Weather history
    res = client.get("/api/weather/history")
    print("GET /api/weather/history:", res.status_code, len(res.json()))
    assert res.status_code == 200

    # Predictions run
    res = client.post("/api/predictions/run")
    print("POST /api/predictions/run:", res.status_code, res.json().get("status"))
    assert res.status_code == 200

    # Predictions latest
    res = client.get("/api/predictions/latest")
    print("GET /api/predictions/latest:", res.status_code, len(res.json()))
    assert res.status_code == 200

    # Alerts states-with-farmers
    res = client.get("/api/alerts/states-with-farmers")
    print("GET /api/alerts/states-with-farmers:", res.status_code, len(res.json()))
    assert res.status_code == 200

    # State broadcast preview
    res = client.post("/api/alerts/state-broadcast-preview", json={"state_id": 1, "risk_level": "HIGH"})
    print("POST /api/alerts/state-broadcast-preview:", res.status_code, res.json().get("eligible_farmers"))
    assert res.status_code == 200

    # Crop Water Model Status
    res = client.get("/api/crop-water/model-status")
    print("GET /api/crop-water/model-status:", res.status_code, res.json().get("ready"))
    assert res.status_code == 200

    # System status
    res = client.get("/api/system/status")
    print("GET /api/system/status:", res.status_code, res.json().get("ml_model"))
    assert res.status_code == 200

    print("\nALL VERIFICATION TESTS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    test_everything()

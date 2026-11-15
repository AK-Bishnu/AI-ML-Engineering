
from pathlib import Path

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.app.feature_extraction import extract_features
from backend.app.schemas import URLRequest, PredictionResponse


# Project directories
BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = BASE_DIR / "models" / "phishguard_model.joblib"
FRONTEND_DIR = BASE_DIR / "frontend"


# Load trained model
artifact = joblib.load(MODEL_PATH)

model = artifact["model"]
feature_cols = artifact["feature_cols"]
class_mapping = artifact["class_mapping"]


# Initialize FastAPI
app = FastAPI(
    title="PhishGuard API",
    description="Phishing Website Detection API",
    version="1.0.0"
)


# Serve frontend static files
app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static"
)


@app.get("/")
def home():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.post("/predict", response_model=PredictionResponse)
def predict_url(request: URLRequest):
    try:
        features = extract_features(request.url)

        input_data = pd.DataFrame(
            [features],
            columns=feature_cols
        )

        prediction = int(model.predict(input_data)[0])

        probabilities = model.predict_proba(input_data)[0]

        probability_map = dict(
            zip(model.classes_, probabilities)
        )

        return {
            "url": request.url,
            "prediction": class_mapping[prediction],
            "phishing_probability": round(
                float(probability_map[0]), 4
            ),
            "legitimate_probability": round(
                float(probability_map[1]), 4
            )
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

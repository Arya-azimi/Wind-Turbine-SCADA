import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Wind Turbine SCADA API")

try:
    model = joblib.load("../models/xgboost_turbine_model.pkl")
except Exception as e:
    model = None


class SCADAData(BaseModel):
    WindSpeed: float
    WindDirection: float
    Month: int
    Hour: int


@app.get("/")
def read_root():
    return {"status": "API is running"}


@app.post("/predict")
def predict_power(data: SCADAData):
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded")

    input_data = pd.DataFrame([{
        'WindSpeed': data.WindSpeed,
        'WindDirection': data.WindDirection,
        'Month': data.Month,
        'Hour': data.Hour
    }])

    prediction = model.predict(input_data)[0]

    return {
        "predicted_power_kW": float(max(0, prediction)),
        "status": "success"
    }
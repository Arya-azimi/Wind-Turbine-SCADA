# Wind Turbine SCADA: Predictive Maintenance & Performance Monitor

An enterprise-grade, real-time monitoring and predictive maintenance system for wind turbines. This project leverages SCADA (Supervisory Control and Data Acquisition) data to monitor aerodynamic efficiency, detect power losses, and provide real-time diagnostic logs.

The system uses an optimized XGBoost Regressor to predict theoretical power output based on environmental conditions, allowing operators to identify anomalies (e.g., yaw misalignment, blade icing, or gearbox degradation) the moment they occur.

## Core Features

* **Predictive Maintenance:** Compares actual power yield against theoretical aerodynamic models to detect hidden mechanical failures.
* **Real-Time SCADA Telemetry:** Monitors live wind speed, direction, and power output.
* **Power Curve Analysis:** A dynamic scatter plot comparing operational performance against the standard power curve.
* **Automated Diagnostic Logs:** An AI-driven diagnostic engine that translates raw sensor data into clear, actionable maintenance alerts.

---

## Telemetry & Performance Interpretation

To ensure clarity during presentation, here is how to interpret the dashboard metrics:

### 1. Aerodynamic Efficiency (%)
This gauge represents the health of the turbine's power conversion process.
* **Optimal (Green):** Efficiency > 85%. The turbine is operating perfectly along the theoretical power curve.
* **Warning (Orange):** Efficiency between 70% and 85%. Indicates possible yaw misalignment or minor blade obstructions.
* **Critical (Red):** Efficiency < 70%. Signals a severe power loss, suggesting a critical mechanical issue (e.g., gearbox damage or pitch failure).

### 2. Power Curve Analysis
This scatter plot is the "Gold Standard" of wind turbine analysis. It plots **Actual Yield** against **Wind Speed**. 
* If the green dots (Actual) deviate significantly below the gray crosses (Theoretical Curve), the AI log will trigger a **Critical Anomaly** alert, notifying operators that maintenance is required immediately.

### 3. AI Diagnostic Log
An automated expert system that interprets the turbine's state:
* **Idle/Standby:** Triggered at low wind speeds.
* **Anomaly Detection:** Monitors for "Efficiency Gap." If the wind is strong but power output is low, the AI suggests specific inspections.

---

## Architecture

1.  **Machine Learning:** XGBoost Regressor for power curve modeling and baseline establishment.
2.  **Backend API:** FastAPI server serving model inference in real-time.
3.  **Frontend Dashboard:** Streamlit application featuring live telemetry, gauge charts, and AI diagnostics.

## Directory Structure

```text
Wind_Turbine_SCADA_2018/
├── app/
│   ├── main.py                 # FastAPI backend
│   └── dashboard.py            # Streamlit dashboard
├── data/
│   ├── Wind_Turbine_SCADA.csv  # Raw SCADA data
│   └── dashboard_sample.csv    # Pre-processed simulation data
├── models/
│   └── xgboost_turbine_model.pkl # Trained Regressor
├── notebooks/
│   └── 01_training_and_eda.ipynb # Training pipeline
├── requirements.txt
└── README.md
```

## Installation & Setup

**1. Clone and Install:**

```bash
git clone https://github.com/Arya-azimi/Wind-Turbine-SCADA.git
cd Wind-Turbine-SCADA
pip install -r requirements.txt
```

**2. Start Services:**

* **Backend:** `cd app && uvicorn main:app --reload`
* **Frontend:** `cd app && streamlit run dashboard.py`

## License

This project is licensed under the MIT License.

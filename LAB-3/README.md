# Lab 3: Crop Yield & Soil Nutrient Analytics API

**Course:** B.Sc. Data Science – Third Year  
**Student Name:** Vaibhav  
**Registration Number:** 24215227  
**API Keys Required:** None (100% free, local execution using Python, FastAPI, Uvicorn, and Pandas)

---

## 1. Problem Statement & Objectives

Agricultural productivity depends heavily on soil nutrient balance (Nitrogen, Phosphorus, Potassium), soil pH, and seasonal weather conditions (rainfall and temperature). Farmers and agronomists often need quick programmatic access to historical crop performance, soil suitability checks, and anomaly detection in field data.

### Objectives
- Develop a RESTful API service using **FastAPI** and **Pandas** for agricultural data analytics.
- Implement **custom data science actions** for descriptive yield statistics, soil health scoring, and statistical outlier detection.
- Validate inputs and handle errors cleanly using **Pydantic** schemas and HTTP status codes.
- Explore and export the automatically generated **OpenAPI specification** (`/openapi.json`, `/docs`, `/redoc`).
- Maintain clean source code, exploratory Jupyter notebook, and documentation using **Git & GitHub**.

---

## 2. Dataset Description

The dataset is stored at `data/crop_soil_data.csv` and contains **30 sample agricultural records** across 6 major crops (`Rice`, `Wheat`, `Maize`, `Cotton`, `Sugarcane`, `Soybean`), 4 seasons (`Kharif`, `Rabi`, `Zaid`, `Annual`), and 9 Indian agricultural regions.

| Column | Description | Unit / Range |
| :--- | :--- | :--- |
| `record_id` | Unique observation identifier | Integer |
| `crop` | Crop name | Text |
| `season` | Cropping season | `Kharif`, `Rabi`, `Zaid`, `Annual` |
| `region` | State / agricultural region | Text |
| `soil_n` | Nitrogen content in soil | kg/ha |
| `soil_p` | Phosphorus content in soil | kg/ha |
| `soil_k` | Potassium content in soil | kg/ha |
| `soil_ph` | Soil acidity/alkalinity | pH (0–14) |
| `rainfall_mm` | Seasonal rainfall | mm |
| `temperature_c` | Average seasonal temperature | °C |
| `area_hectares` | Cultivated land area | Hectares |
| `yield_tonnes` | Total harvested crop yield | Tonnes |

---

## 3. Repository Structure

```text
Lab03-FastAPI-DataScience/
├── main.py                          # FastAPI application & custom actions
├── crop_analysis_exploration.ipynb  # Jupyter Notebook for EDA & API testing
├── requirements.txt                 # Required Python libraries
├── openapi.json                     # Exported OpenAPI 3.1 specification
├── README.md                        # Project documentation
├── reflection.md                    # Individual learning reflection
├── .gitignore                       # Git exclusions
├── data/
│   └── crop_soil_data.csv           # Sample agricultural dataset
└── screenshots/                     # Swagger UI (/docs) & ReDoc screenshots
```

---

## 4. Installation & Execution Instructions

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the FastAPI server locally:**
   ```bash
   uvicorn main:app --reload
   ```

3. **Explore interactive API documentation:**
   - **Swagger UI:** http://127.0.0.1:8000/docs
   - **ReDoc:** http://127.0.0.1:8000/redoc
   - **OpenAPI JSON:** http://127.0.0.1:8000/openapi.json

4. **Run the Jupyter Notebook (optional EDA & automated tests):**
   ```bash
   jupyter notebook crop_analysis_exploration.ipynb
   ```

---

## 5. API Endpoints & Custom Actions

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Welcome message, student info, dataset summary, and doc links |
| `GET` | `/health` | Service health check and loaded record count |
| `GET` | `/records` | Query/filter farm records by `crop`, `season`, `region`, and `limit` |
| `POST` | `/records` | Validate and add a new farm observation to the dataset |
| `POST` | `/actions/yield-summary` | **Custom Action 1:** Compute descriptive statistics (`count`, `mean`, `median`, `min`, `max`, `std`) for yield per hectare grouped by `crop`, `season`, or `region` |
| `POST` | `/actions/soil-health-check` | **Custom Action 2:** Evaluate soil NPK & pH against crop-specific agronomic thresholds, returning a `0–100` suitability score and actionable recommendations |
| `POST` | `/actions/detect-outliers` | **Custom Action 3:** Detect statistical anomalies in numeric metrics (`rainfall_mm`, `yield_per_hectare`, `soil_n`, etc.) using the Interquartile Range (IQR) method |

---

## 6. Sample Inputs & Outputs

### Custom Action 1: `POST /actions/yield-summary`
**Request:**
```json
{
  "group_by": "crop"
}
```
**Response (`200 OK`):**
```json
{
  "action": "yield_summary_analysis",
  "grouped_by": "crop",
  "crop_filter": null,
  "top_performing_group": {
    "crop": "Sugarcane",
    "mean_yield_per_hectare": 75.8
  },
  "summary": [
    {
      "crop": "Cotton",
      "count": 5,
      "mean": 2.14,
      "median": 2.2,
      "min": 1.4,
      "max": 2.4,
      "std": 0.422
    }
  ]
}
```

### Custom Action 2: `POST /actions/soil-health-check`
**Request:**
```json
{
  "crop": "Rice",
  "soil_n": 65.0,
  "soil_p": 42.0,
  "soil_k": 38.0,
  "soil_ph": 6.4
}
```
**Response (`200 OK`):**
```json
{
  "action": "soil_health_check",
  "target_crop": "Rice",
  "suitability_score": 75.0,
  "overall_rating": "Highly Suitable",
  "parameter_analysis": {
    "Nitrogen (N)": {
      "value": 65.0,
      "ideal_range": [75, 110],
      "status": "Low (Deficient)",
      "recommendation": "Increase Nitrogen (N) by ~10.0 units to reach optimal range (75-110)."
    }
  }
}
```

### Custom Action 3: `POST /actions/detect-outliers`
**Request:**
```json
{
  "metric": "rainfall_mm"
}
```
**Response (`200 OK`):**
```json
{
  "action": "iqr_outlier_detection",
  "metric": "rainfall_mm",
  "records_analyzed": 30,
  "outliers_found": 1,
  "outliers": [
    {
      "record_id": 30,
      "crop": "Soybean",
      "season": "Kharif",
      "region": "Maharashtra",
      "rainfall_mm": 2400
    }
  ]
}
```

### Validation Error Example (`422 Unprocessable Entity`)
Sending `"soil_ph": 18.0` to `POST /actions/soil-health-check` automatically returns HTTP `422` because `soil_ph` is constrained to `0.0 <= soil_ph <= 14.0`.

---

## 7. Results & Learning Outcomes
- Built a complete, self-documenting FastAPI microservice backed by Pandas for agricultural analytics.
- Verified all endpoints (`GET`, `POST`, and custom actions) with both valid and invalid inputs.
- Exported the live OpenAPI schema to `openapi.json` and explored `/docs` (Swagger UI) and `/redoc`.
- Practiced structured version control with meaningful commits in Git.

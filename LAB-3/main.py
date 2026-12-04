"""
Crop Yield & Soil Nutrient Analytics API
FastAPI service for agricultural data exploration, yield statistics,
soil health suitability scoring, and IQR-based outlier detection.
"""

from pathlib import Path
from typing import Literal, Optional

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

DATA_PATH = Path(__file__).parent / "data" / "crop_soil_data.csv"

# Ideal agronomic thresholds (N, P, K in kg/ha and pH range) for supported crops
CROP_SOIL_PROFILES: dict[str, dict[str, tuple[float, float]]] = {
    "Rice": {"n": (75, 110), "p": (35, 55), "k": (35, 55), "ph": (5.5, 7.0)},
    "Wheat": {"n": (90, 130), "p": (40, 60), "k": (35, 55), "ph": (6.0, 7.5)},
    "Maize": {"n": (70, 110), "p": (35, 55), "k": (30, 50), "ph": (5.8, 7.2)},
    "Cotton": {"n": (75, 115), "p": (35, 55), "k": (40, 60), "ph": (6.5, 8.0)},
    "Sugarcane": {"n": (110, 160), "p": (50, 75), "k": (55, 80), "ph": (6.0, 7.5)},
    "Soybean": {"n": (35, 65), "p": (45, 70), "k": (35, 55), "ph": (6.0, 7.0)},
}

app = FastAPI(
    title="Crop Yield & Soil Nutrient Analytics API",
    description=(
        "A RESTful data science API for agricultural analytics built with FastAPI and Pandas. "
        "Supports farm record querying, record ingestion, descriptive yield analytics, "
        "soil health suitability scoring, and IQR outlier detection."
    ),
    version="1.0.0",
    contact={"name": "Vaibhav (Reg: 24215227)"},
)


def load_dataset() -> pd.DataFrame:
    """Load the agricultural CSV dataset and compute yield per hectare."""
    if not DATA_PATH.exists():
        raise HTTPException(status_code=500, detail=f"Dataset not found at {DATA_PATH}")
    df = pd.read_csv(DATA_PATH)
    df["yield_per_hectare"] = (df["yield_tonnes"] / df["area_hectares"]).round(3)
    return df


def save_dataset(df: pd.DataFrame) -> None:
    """Persist the dataset back to CSV without derived columns."""
    cols = [
        "record_id",
        "crop",
        "season",
        "region",
        "soil_n",
        "soil_p",
        "soil_k",
        "soil_ph",
        "rainfall_mm",
        "temperature_c",
        "area_hectares",
        "yield_tonnes",
    ]
    df[cols].to_csv(DATA_PATH, index=False)


# ---------------------------------------------------------------------------
# Pydantic Schemas
# ---------------------------------------------------------------------------


class CropRecordCreate(BaseModel):
    """Input schema for adding a new farm observation."""

    crop: str = Field(..., min_length=2, max_length=50, examples=["Rice"])
    season: Literal["Kharif", "Rabi", "Zaid", "Annual"] = Field(..., examples=["Kharif"])
    region: str = Field(..., min_length=2, max_length=60, examples=["Punjab"])
    soil_n: float = Field(..., ge=0, le=500, description="Nitrogen (kg/ha)", examples=[88.0])
    soil_p: float = Field(..., ge=0, le=300, description="Phosphorus (kg/ha)", examples=[42.0])
    soil_k: float = Field(..., ge=0, le=300, description="Potassium (kg/ha)", examples=[40.0])
    soil_ph: float = Field(..., ge=0.0, le=14.0, description="Soil pH (0-14)", examples=[6.5])
    rainfall_mm: float = Field(..., ge=0, le=10000, description="Seasonal rainfall in mm", examples=[1100.0])
    temperature_c: float = Field(..., ge=-10, le=60, description="Average temperature in °C", examples=[27.5])
    area_hectares: float = Field(..., gt=0, le=100000, description="Cultivated area in hectares", examples=[2.5])
    yield_tonnes: float = Field(..., ge=0, le=1000000, description="Total harvest yield in tonnes", examples=[11.0])


class YieldSummaryRequest(BaseModel):
    """Request schema for descriptive yield statistics."""

    group_by: Literal["crop", "season", "region"] = Field(
        default="crop", description="Column to group yield statistics by."
    )
    crop_filter: Optional[str] = Field(
        default=None, description="Optional crop name filter (e.g., Rice, Wheat)."
    )


class SoilHealthRequest(BaseModel):
    """Request schema for soil nutrient & pH suitability analysis."""

    crop: str = Field(..., examples=["Rice"], description="Target crop to evaluate soil against.")
    soil_n: float = Field(..., ge=0, le=500, examples=[65.0])
    soil_p: float = Field(..., ge=0, le=300, examples=[42.0])
    soil_k: float = Field(..., ge=0, le=300, examples=[38.0])
    soil_ph: float = Field(..., ge=0.0, le=14.0, examples=[6.4])


class OutlierDetectionRequest(BaseModel):
    """Request schema for IQR-based outlier detection."""

    metric: Literal[
        "yield_per_hectare",
        "rainfall_mm",
        "soil_n",
        "soil_p",
        "soil_k",
        "soil_ph",
        "temperature_c",
    ] = Field(default="rainfall_mm", description="Numeric column to inspect for outliers.")
    crop_filter: Optional[str] = Field(
        default=None, description="Optional crop name to restrict outlier analysis."
    )
    iqr_multiplier: float = Field(
        default=1.5, gt=0.5, le=5.0, description="IQR fence multiplier (standard is 1.5)."
    )


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@app.get("/", tags=["General"])
def welcome():
    """Welcome endpoint with API overview and quick navigation links."""
    df = load_dataset()
    return {
        "message": "Welcome to the Crop Yield & Soil Nutrient Analytics API",
        "student": {"name": "Vaibhav", "registration_number": "24215227"},
        "dataset_summary": {
            "total_records": int(len(df)),
            "crops": sorted(df["crop"].unique().tolist()),
            "regions": sorted(df["region"].unique().tolist()),
        },
        "documentation": {
            "swagger_ui": "/docs",
            "redoc": "/redoc",
            "openapi_json": "/openapi.json",
        },
        "custom_actions": [
            "POST /actions/yield-summary",
            "POST /actions/soil-health-check",
            "POST /actions/detect-outliers",
        ],
    }


@app.get("/health", tags=["General"])
def health_check():
    """Verify service health and dataset availability."""
    df = load_dataset()
    return {"status": "healthy", "records_loaded": int(len(df))}


@app.get("/records", tags=["Records"])
def get_records(
    crop: Optional[str] = Query(default=None, description="Filter by crop name (case-insensitive)."),
    season: Optional[str] = Query(default=None, description="Filter by season (Kharif, Rabi, Zaid, Annual)."),
    region: Optional[str] = Query(default=None, description="Filter by state/region (case-insensitive)."),
    limit: int = Query(default=20, ge=1, le=200, description="Maximum number of records to return."),
):
    """Retrieve and filter agricultural records from the dataset."""
    df = load_dataset()

    if crop:
        df = df[df["crop"].str.lower() == crop.strip().lower()]
    if season:
        df = df[df["season"].str.lower() == season.strip().lower()]
    if region:
        df = df[df["region"].str.lower() == region.strip().lower()]

    if df.empty:
        raise HTTPException(
            status_code=404,
            detail="No agricultural records matched the provided filter criteria.",
        )

    records = df.head(limit).to_dict(orient="records")
    return {"count": len(records), "total_matching": int(len(df)), "records": records}


@app.post("/records", status_code=201, tags=["Records"])
def add_record(payload: CropRecordCreate):
    """Validate and append a new farm observation to the dataset."""
    df = load_dataset()
    next_id = int(df["record_id"].max()) + 1 if not df.empty else 1

    new_row = {
        "record_id": next_id,
        "crop": payload.crop.strip().title(),
        "season": payload.season,
        "region": payload.region.strip().title(),
        "soil_n": payload.soil_n,
        "soil_p": payload.soil_p,
        "soil_k": payload.soil_k,
        "soil_ph": payload.soil_ph,
        "rainfall_mm": payload.rainfall_mm,
        "temperature_c": payload.temperature_c,
        "area_hectares": payload.area_hectares,
        "yield_tonnes": payload.yield_tonnes,
    }

    updated_df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    save_dataset(updated_df)

    new_row["yield_per_hectare"] = round(payload.yield_tonnes / payload.area_hectares, 3)
    return {"message": "Farm record added successfully.", "record": new_row}


# ---------------------------------------------------------------------------
# Custom Data Science Actions
# ---------------------------------------------------------------------------


@app.post("/actions/yield-summary", tags=["Custom Data Science Actions"])
def analyze_yield_summary(request: YieldSummaryRequest):
    """
    Custom Action 1: Compute descriptive statistics (count, mean, median, min, max, std)
    for yield per hectare grouped by crop, season, or region.
    """
    df = load_dataset()

    if request.crop_filter:
        df = df[df["crop"].str.lower() == request.crop_filter.strip().lower()]
        if df.empty:
            raise HTTPException(
                status_code=404,
                detail=f"No records found for crop '{request.crop_filter}'.",
            )

    grouped = (
        df.groupby(request.group_by)["yield_per_hectare"]
        .agg(["count", "mean", "median", "min", "max", "std"])
        .fillna(0.0)
        .round(3)
        .reset_index()
    )

    summary_list = grouped.to_dict(orient="records")
    top_group = max(summary_list, key=lambda item: item["mean"])

    return {
        "action": "yield_summary_analysis",
        "grouped_by": request.group_by,
        "crop_filter": request.crop_filter,
        "top_performing_group": {
            request.group_by: top_group[request.group_by],
            "mean_yield_per_hectare": top_group["mean"],
        },
        "summary": summary_list,
    }


def _classify_parameter(name: str, value: float, low: float, high: float) -> dict:
    """Classify a soil parameter against its ideal [low, high] range."""
    if value < low:
        status = "Low (Deficient)"
        advice = f"Increase {name} by ~{round(low - value, 2)} units to reach optimal range ({low}-{high})."
    elif value > high:
        status = "High (Excess)"
        advice = f"Reduce {name} application; currently {round(value - high, 2)} units above optimal ({low}-{high})."
    else:
        status = "Optimal"
        advice = f"{name} is within the ideal range ({low}-{high})."
    return {"value": value, "ideal_range": [low, high], "status": status, "recommendation": advice}


@app.post("/actions/soil-health-check", tags=["Custom Data Science Actions"])
def soil_health_check(request: SoilHealthRequest):
    """
    Custom Action 2: Evaluate soil NPK levels and pH against agronomic thresholds
    for a target crop, returning a suitability score (0-100) and recommendations.
    """
    matched_crop = next(
        (c for c in CROP_SOIL_PROFILES if c.lower() == request.crop.strip().lower()),
        None,
    )
    if not matched_crop:
        raise HTTPException(
            status_code=404,
            detail=f"Unsupported crop '{request.crop}'. Supported crops: {list(CROP_SOIL_PROFILES.keys())}",
        )

    profile = CROP_SOIL_PROFILES[matched_crop]
    evaluations = {
        "Nitrogen (N)": _classify_parameter("Nitrogen (N)", request.soil_n, *profile["n"]),
        "Phosphorus (P)": _classify_parameter("Phosphorus (P)", request.soil_p, *profile["p"]),
        "Potassium (K)": _classify_parameter("Potassium (K)", request.soil_k, *profile["k"]),
        "Soil pH": _classify_parameter("Soil pH", request.soil_ph, *profile["ph"]),
    }

    optimal_count = sum(1 for item in evaluations.values() if item["status"] == "Optimal")
    suitability_score = round((optimal_count / len(evaluations)) * 100, 1)

    if suitability_score >= 75:
        overall_rating = "Highly Suitable"
    elif suitability_score >= 50:
        overall_rating = "Moderately Suitable (Amendments Recommended)"
    else:
        overall_rating = "Low Suitability (Soil Correction Required)"

    return {
        "action": "soil_health_check",
        "target_crop": matched_crop,
        "suitability_score": suitability_score,
        "overall_rating": overall_rating,
        "parameter_analysis": evaluations,
    }


@app.post("/actions/detect-outliers", tags=["Custom Data Science Actions"])
def detect_outliers(request: OutlierDetectionRequest):
    """
    Custom Action 3: Detect statistical outliers in the agricultural dataset
    using the Interquartile Range (IQR) method.
    """
    df = load_dataset()

    if request.crop_filter:
        df = df[df["crop"].str.lower() == request.crop_filter.strip().lower()]
        if df.empty:
            raise HTTPException(
                status_code=404,
                detail=f"No records found for crop '{request.crop_filter}'.",
            )

    if len(df) < 4:
        raise HTTPException(
            status_code=400,
            detail="At least 4 records are required to compute meaningful IQR quartiles.",
        )

    series = df[request.metric]
    q1 = float(series.quantile(0.25))
    q3 = float(series.quantile(0.75))
    iqr = q3 - q1
    lower_fence = q1 - request.iqr_multiplier * iqr
    upper_fence = q3 + request.iqr_multiplier * iqr

    outliers_df = df[(series < lower_fence) | (series > upper_fence)]

    return {
        "action": "iqr_outlier_detection",
        "metric": request.metric,
        "crop_filter": request.crop_filter,
        "records_analyzed": int(len(df)),
        "statistics": {
            "q1": round(q1, 3),
            "q3": round(q3, 3),
            "iqr": round(iqr, 3),
            "lower_fence": round(lower_fence, 3),
            "upper_fence": round(upper_fence, 3),
        },
        "outliers_found": int(len(outliers_df)),
        "outliers": outliers_df[
            ["record_id", "crop", "season", "region", request.metric]
        ].to_dict(orient="records"),
    }

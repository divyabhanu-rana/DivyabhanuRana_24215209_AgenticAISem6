"""ArchivePulse: local descriptive analysis of synthetic humidity readings."""
from pathlib import Path
from typing import Annotated

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field, model_validator

app = FastAPI(
    title="ArchivePulse | Museum Archive Sensor Analysis",
    version="1.0.0",
    description="Descriptive statistics, IQR outlier detection and user-defined range checks. No API key required. Synthetic teaching data; not conservation guidance.",
)
DATA = Path(__file__).resolve().parent / "data" / "humidity_readings.csv"
Humidity = Annotated[float, Field(ge=0, le=100, allow_inf_nan=False, strict=True)]


class Readings(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [{"readings": [45, 46, 47, 48, 49, 50, 51, 52, 80, None]}]})
    readings: list[Humidity | None] = Field(min_length=1, max_length=10000, description="Relative humidity percentages (0–100); null denotes a missing reading.")


class RangeRequest(Readings):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [{"readings": [45, 46, 47, 48, 49, 50, 51, 52, 80, None], "lower": 45, "upper": 55}]})
    lower: Humidity
    upper: Humidity

    @model_validator(mode="after")
    def validate_bounds(self):
        if self.lower > self.upper:
            raise ValueError("lower must be less than or equal to upper")
        return self


class SummaryResult(BaseModel):
    total: int
    valid: int
    missing: int
    mean: float
    median: float
    population_std: float
    minimum: float
    maximum: float


class FlaggedReading(BaseModel):
    index: int
    value: float


class OutlierResult(BaseModel):
    valid: int
    missing: int
    q1: float
    q3: float
    iqr: float
    lower_fence: float
    upper_fence: float
    outliers: list[FlaggedReading]


class RangeResult(BaseModel):
    valid: int
    missing: int
    lower: float
    upper: float
    within_range: int
    outside_range: list[FlaggedReading]
    outside_percent: float


def valid_series(readings: list[float | None], minimum: int = 1) -> pd.Series:
    """Drop missing values while retaining original zero-based indices."""
    series = pd.Series(readings, dtype="float64").dropna()
    if len(series) < minimum:
        raise HTTPException(status_code=400, detail=f"At least {minimum} valid reading(s) required.")
    return series


@app.get("/", tags=["Service"])
def home():
    return {"service": "ArchivePulse", "status": "ready", "docs": "/docs", "sample": "/dataset"}


@app.get("/dataset", tags=["Service"])
def sample_dataset():
    """Return the included fictional sensor records; missing CSV values become JSON null."""
    try:
        df = pd.read_csv(DATA)
        records = df.astype(object).where(pd.notna(df), None).to_dict(orient="records")
    except (OSError, pd.errors.ParserError, pd.errors.EmptyDataError) as exc:
        raise HTTPException(status_code=500, detail="Sample dataset is unavailable or unreadable.") from exc
    return {"synthetic": True, "total": len(records), "records": records}


@app.post("/actions/summary", response_model=SummaryResult, tags=["Custom actions"], operation_id="summariseHumidity", responses={400: {"description": "No valid readings"}})
def summary(body: Readings):
    """Compute mean, median, population standard deviation and range."""
    s = valid_series(body.readings)
    return SummaryResult(total=len(body.readings), valid=len(s), missing=len(body.readings)-len(s),
                         mean=round(float(s.mean()), 4), median=float(s.median()),
                         population_std=round(float(s.std(ddof=0)), 4),
                         minimum=float(s.min()), maximum=float(s.max()))


@app.post("/actions/outliers", response_model=OutlierResult, tags=["Custom actions"], operation_id="detectHumidityOutliers", responses={400: {"description": "Fewer than four valid readings"}})
def outliers(body: Readings):
    """Flag readings outside Q1 − 1.5×IQR and Q3 + 1.5×IQR (linear quartiles)."""
    s = valid_series(body.readings, minimum=4)
    q1, q3 = float(s.quantile(.25)), float(s.quantile(.75))
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    flagged = s[(s < low) | (s > high)]
    return OutlierResult(valid=len(s), missing=len(body.readings)-len(s), q1=q1, q3=q3,
                         iqr=iqr, lower_fence=low, upper_fence=high,
                         outliers=[FlaggedReading(index=int(i), value=float(v)) for i, v in flagged.items()])


@app.post("/actions/range-check", response_model=RangeResult, tags=["Custom actions"], operation_id="checkHumidityRange", responses={400: {"description": "No valid readings"}})
def range_check(body: RangeRequest):
    """Compare against caller-supplied inclusive bounds, not universal safety standards."""
    s = valid_series(body.readings)
    flagged = s[(s < body.lower) | (s > body.upper)]
    return RangeResult(valid=len(s), missing=len(body.readings)-len(s), lower=body.lower, upper=body.upper,
                       within_range=len(s)-len(flagged), outside_percent=round(100*len(flagged)/len(s), 4),
                       outside_range=[FlaggedReading(index=int(i), value=float(v)) for i, v in flagged.items()])

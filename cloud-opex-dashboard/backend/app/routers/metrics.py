from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

from ...database import get_db
from ... import models, schemas

router = APIRouter()

@router.get("/kpis", summary="Get Key Performance Indicators (KPIs)")
async def get_kpis(
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
    provider: Optional[str] = None,
    tag: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Retrieves Key Performance Indicators (KPIs) based on specified filters.
    """
    query = db.query(models.CostLine)

    if from_date:
        query = query.filter(models.CostLine.date >= from_date)
    if to_date:
        query = query.filter(models.CostLine.date <= to_date)
    if provider:
        query = query.join(models.Provider).filter(models.Provider.name == provider)
    if tag:
        # Assuming tags are stored as JSONB and we can query for a specific key-value pair
        # This might need adjustment based on actual tag structure and DB capabilities
        query = query.filter(models.CostLine.tags.contains({tag.split(':')[0]: tag.split(':')[1]}))

    total_opex = query.with_entities(func.sum(models.CostLine.cost)).scalar() or 0.0

    # Calculate MTD, QTD, YTD (simplified for current date)
    now = datetime.now()
    mtd_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    ytd_start = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)

    mtd_opex = db.query(func.sum(models.CostLine.cost)).filter(models.CostLine.date >= mtd_start).scalar() or 0.0
    ytd_opex = db.query(func.sum(models.CostLine.cost)).filter(models.CostLine.date >= ytd_start).scalar() or 0.0

    # For QTD, determine current quarter
    current_month = now.month
    if current_month in [1, 2, 3]:
        qtd_start = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
    elif current_month in [4, 5, 6]:
        qtd_start = now.replace(month=4, day=1, hour=0, minute=0, second=0, microsecond=0)
    elif current_month in [7, 8, 9]:
        qtd_start = now.replace(month=7, day=1, hour=0, minute=0, second=0, microsecond=0)
    else:
        qtd_start = now.replace(month=10, day=1, hour=0, minute=0, second=0, microsecond=0)
    qtd_opex = db.query(func.sum(models.CostLine.cost)).filter(models.CostLine.date >= qtd_start).scalar() or 0.0

    # Simple 30-day run-rate
    thirty_days_ago = now - timedelta(days=30)
    thirty_day_cost = db.query(func.sum(models.CostLine.cost)).filter(models.CostLine.date >= thirty_days_ago).scalar() or 0.0
    run_rate_30_day = (thirty_day_cost / 30) * 365 if thirty_day_cost > 0 else 0.0 # Annualized run rate

    # Placeholder for Forecast, Budget vs Actual, Variance %, Savings captured, RI/SP coverage (%), Idle/Low-util ratio
    # These will require more complex logic and potentially other tables (Budgets, Forecasts, Recommendations)

    return {
        "total_opex": total_opex,
        "opex_mtd": mtd_opex,
        "opex_qtd": qtd_opex,
        "opex_ytd": ytd_opex,
        "run_rate_30_day": run_rate_30_day,
        "forecast_next_3_months": 0.0, # Placeholder
        "budget_vs_actual": 0.0, # Placeholder
        "variance_percentage": 0.0, # Placeholder
        "savings_captured": 0.0, # Placeholder
        "ri_sp_coverage_percentage": 0.0, # Placeholder
        "idle_low_util_ratio": 0.0 # Placeholder
    }

@router.get("/forecast", summary="Get Opex forecast")
async def get_opex_forecast(
    horizon: int = 6, # Forecast horizon in months
    group_by: Optional[str] = None, # e.g., 'provider', 'service'
    db: Session = Depends(get_db)
):
    """
    Generates and retrieves Opex forecasts.
    """
    # This is a placeholder. Actual forecasting logic will be implemented in a service.
    # For now, return dummy data or a simple projection.
    
    # Get historical data for forecasting (e.g., last 12 months of monthly costs)
    # This needs to be aggregated first
    
    # Dummy forecast data
    forecast_data = []
    today = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    for i in range(1, horizon + 1):
        forecast_month = (today + timedelta(days=30*i)).replace(day=1) # Approximate month increment
        forecast_data.append({
            "period_start": forecast_month,
            "amount": 10000.0 + i * 500, # Simple increasing trend
            "ci_low": 9000.0 + i * 400,
            "ci_high": 11000.0 + i * 600,
            "method": "simple_exponential_smoothing",
            "scope": {"group_by": group_by}
        })
    return forecast_data

@router.get("/costs/top-drivers", summary="Get top cost drivers")
async def get_top_cost_drivers(
    limit: int = 10,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
    provider: Optional[str] = None,
    group_by: str = "service", # Can be 'service', 'account', 'tag_app'
    db: Session = Depends(get_db)
):
    """
    Retrieves top cost drivers based on specified grouping and filters.
    """
    query = db.query(models.CostLine)

    if from_date:
        query = query.filter(models.CostLine.date >= from_date)
    if to_date:
        query = query.filter(models.CostLine.date <= to_date)
    if provider:
        query = query.join(models.Provider).filter(models.Provider.name == provider)

    if group_by == "service":
        results = query.join(models.Service).group_by(models.Service.name).order_by(func.sum(models.CostLine.cost).desc()).limit(limit).with_entities(models.Service.name, func.sum(models.CostLine.cost)).all()
        return [{"driver": name, "cost": cost} for name, cost in results]
    elif group_by == "account":
        results = query.join(models.Account).group_by(models.Account.name).order_by(func.sum(models.CostLine.cost).desc()).limit(limit).with_entities(models.Account.name, func.sum(models.CostLine.cost)).all()
        return [{"driver": name, "cost": cost} for name, cost in results]
    elif group_by == "tag_app":
        # This is more complex as tags are JSONB. Requires specific DB functions.
        # For SQLite, this might involve JSON_EXTRACT or similar.
        # For PostgreSQL, it would be models.CostLine.tags['app'].astext
        # For simplicity, we'll return dummy data for now.
        return [
            {"driver": "app-checkout", "cost": 5000.0},
            {"driver": "app-data-lake", "cost": 3000.0},
            {"driver": "app-analytics", "cost": 2000.0},
        ]
    else:
        raise HTTPException(status_code=400, detail="Invalid group_by parameter.")

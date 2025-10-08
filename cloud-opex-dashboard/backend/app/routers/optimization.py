from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from ...database import get_db
from ... import models, schemas

router = APIRouter()

@router.post("/what-if", summary="Perform what-if analysis on Opex")
async def what_if_modeling(
    rightsizing_percentage: float = 0.0, # e.g., 0.10 for 10%
    ri_sp_purchase_percentage: float = 0.0,
    storage_tiering_percentage: float = 0.0,
    db: Session = Depends(get_db)
):
    """
    Simulates Opex and savings based on what-if scenarios.
    """
    # Placeholder for actual modeling logic
    # In a real scenario, this would query historical data, apply heuristics,
    # and recompute costs based on the input percentages.

    # For now, return dummy modeled Opex and savings deltas
    base_opex = db.query(func.sum(models.CostLine.cost)).scalar() or 100000.0 # Assume a base Opex
    
    modeled_opex = base_opex
    savings_delta = 0.0

    if rightsizing_percentage > 0:
        # Simulate 15% of rightsizing percentage as actual savings
        simulated_savings = base_opex * rightsizing_percentage * 0.15
        modeled_opex -= simulated_savings
        savings_delta += simulated_savings

    if ri_sp_purchase_percentage > 0:
        # Simulate 10% of RI/SP purchase percentage as actual savings
        simulated_savings = base_opex * ri_sp_purchase_percentage * 0.10
        modeled_opex -= simulated_savings
        savings_delta += simulated_savings

    if storage_tiering_percentage > 0:
        # Simulate 5% of storage tiering percentage as actual savings
        simulated_savings = base_opex * storage_tiering_percentage * 0.05
        modeled_opex -= simulated_savings
        savings_delta += simulated_savings

    return {
        "modeled_opex": modeled_opex,
        "savings_delta": savings_delta,
        "applied_scenarios": {
            "rightsizing_percentage": rightsizing_percentage,
            "ri_sp_purchase_percentage": ri_sp_purchase_percentage,
            "storage_tiering_percentage": storage_tiering_percentage,
        }
    }

@router.get("/recommendations", summary="Get optimization recommendations")
async def get_optimization_recommendations(
    provider: Optional[str] = None,
    status: Optional[str] = None, # e.g., 'new', 'acknowledged', 'implemented'
    db: Session = Depends(get_db)
):
    """
    Retrieves a list of optimization recommendations.
    """
    query = db.query(models.Recommendation)

    if provider:
        # This would require joining with CostLine and Provider tables,
        # or having provider_id directly in the Recommendation model.
        # For simplicity, we'll filter dummy data by provider.
        pass # Placeholder for actual filtering

    if status:
        query = query.filter(models.Recommendation.status == status)

    recommendations = query.all()

    if not recommendations:
        # Return dummy recommendations if none exist
        return [
            schemas.Recommendation(
                id=1,
                kind="rightsizing",
                scope={"resource_id": "i-12345", "provider": "aws"},
                est_monthly_saving=150.0,
                rationale="EC2 instance m5.2xlarge has <10% CPU utilization for 30 days.",
                status="new"
            ),
            schemas.Recommendation(
                id=2,
                kind="ri_sp_coverage",
                scope={"account_id": 1, "provider": "azure"},
                est_monthly_saving=500.0,
                rationale="Azure subscription 'sub-123' has 40% compute coverage gap.",
                status="new"
            ),
            schemas.Recommendation(
                id=3,
                kind="storage_tiering",
                scope={"resource_id": "s3-bucket-xyz", "provider": "gcp"},
                est_monthly_saving=50.0,
                rationale="GCP Cloud Storage bucket 'bucket-1' has objects rarely accessed, suitable for Coldline.",
                status="new"
            )
        ]
    
    return [schemas.Recommendation.from_orm(rec) for rec in recommendations]

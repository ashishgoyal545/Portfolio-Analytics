from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from datetime import datetime

from ...database import get_db
from ... import models, schemas

router = APIRouter()

# Placeholder for static JSON data for roadmap, risks, decision log
# In a real application, these would likely be stored in the database
# or a separate content management system.
ROADMAP_MILESTONES = [
    {"id": 1, "name": "Phase 1: Data Ingestion Complete", "date": "2024-03-31", "status": "Completed"},
    {"id": 2, "name": "Phase 2: Core Metrics & Forecasting", "date": "2024-06-30", "status": "In Progress"},
    {"id": 3, "name": "Phase 3: Optimization Engine", "date": "2024-09-30", "status": "Planned"},
    {"id": 4, "name": "Phase 4: Executive Dashboards", "date": "2024-12-31", "status": "Planned"},
]

RISKS_REGISTER = [
    {"id": 1, "description": "Data quality issues from source systems", "severity": "High", "status": "Open", "mitigation": "Implement robust data validation in ETL"},
    {"id": 2, "description": "Lack of engineering team bandwidth", "severity": "Medium", "status": "Open", "mitigation": "Prioritize features, hire additional resources"},
]

DECISION_LOG = [
    {"id": 1, "decision": "Adopt FastAPI for backend", "rationale": "Performance, async support, Pydantic integration", "date": "2023-10-15"},
    {"id": 2, "decision": "Use React+Vite for frontend", "rationale": "Fast development, modern tooling", "date": "2023-10-20"},
]

@router.get("/roadmap", summary="Get roadmap milestones")
async def get_roadmap_milestones():
    """
    Retrieves a list of project roadmap milestones.
    """
    return ROADMAP_MILESTONES

@router.get("/risks", summary="Get risks register")
async def get_risks_register():
    """
    Retrieves the project's risks register.
    """
    return RISKS_REGISTER

@router.get("/decisions", summary="Get decision log")
async def get_decision_log():
    """
    Retrieves the project's decision log.
    """
    return DECISION_LOG

@router.get("/status-at-a-glance", summary="Get overall project status")
async def get_status_at_a_glance():
    """
    Retrieves a high-level overview of project status (RAG: Red, Amber, Green).
    """
    # This would typically be derived from various metrics and manual inputs.
    # For now, return dummy data.
    return {
        "operations_status": "Green",
        "delivery_status": "Amber",
        "finance_status": "Green",
        "overall_summary": "Project is on track, but delivery needs attention due to resource constraints."
    }

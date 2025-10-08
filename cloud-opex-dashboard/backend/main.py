from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .app.routers import ingestion, metrics, optimization, auth, reports, portfolio

app = FastAPI(
    title="Cloud Opex Optimization & Portfolio Analytics API",
    description="API for centralizing multi-cloud Opex, forecasting, and optimization.",
    version="0.1.0",
)

# CORS middleware to allow frontend to communicate with backend
origins = [
    "http://localhost",
    "http://localhost:3000", # Frontend URL
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(ingestion.router, prefix="/ingest", tags=["Ingestion"])
app.include_router(metrics.router, prefix="/metrics", tags=["Metrics"])
app.include_router(optimization.router, prefix="/optimize", tags=["Optimization"])
app.include_router(reports.router, prefix="/reports", tags=["Reports"])
app.include_router(portfolio.router, prefix="/portfolio", tags=["Portfolio"])

@app.get("/")
async def read_root():
    return {"message": "Cloud Opex Optimization & Portfolio Analytics Dashboard Backend"}

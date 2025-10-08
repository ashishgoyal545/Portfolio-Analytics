# Cloud Opex Optimization & Portfolio Analytics Dashboard - Architecture

## Overview

This document outlines the architecture of the "Cloud Opex Optimization & Portfolio Analytics Dashboard" web application. The application is designed to centralize multi-cloud spending data (AWS, Azure, GCP), model Operating Expenses (Opex), forecast run-rate, and provide optimization insights and executive dashboards.

## Goals

*   **Centralize Opex:** Consolidate cost data from AWS, Azure, and GCP into a unified framework.
*   **Forecasting & Variance Analysis:** Provide monthly/quarterly run-rate forecasting and variance analysis against planned budgets.
*   **Savings Opportunities:** Detect and highlight opportunities for cost savings (e.g., idle/underutilized resources, RI/SP coverage gaps, storage tiering).
*   **Executive Reporting:** Generate executive-level reports with key performance indicators (KPIs), trendlines, top cost drivers, risks, and opportunities.
*   **What-If Modeling:** Enable users to perform "what-if" scenarios to simulate the impact of various optimization initiatives.

## High-Level Architecture

The application follows a microservices-oriented architecture, consisting of a backend API, a frontend web application, and a PostgreSQL database, all orchestrated using Docker.

```mermaid
graph TD
    User[User Browser] -->|HTTP/S| Frontend(React App)
    Frontend -->|HTTP/S (API Calls)| Backend(FastAPI App)
    Backend -->|SQL| Database(PostgreSQL)
    DataSources(AWS/Azure/GCP Cost Exports) -->|CSV Upload / Folder Watch| Backend
```

## Components

### 1. Frontend (React + Vite, TypeScript, TanStack Query, Recharts, TailwindCSS)

*   **Technology:** React for UI, Vite for fast development, TypeScript for type safety, TanStack Query for data fetching/caching, Recharts for data visualization, TailwindCSS for styling.
*   **Purpose:** Provides an interactive web interface for users to:
    *   View executive dashboards with KPIs, trends, and forecasts.
    *   Explore cost drivers and optimization recommendations.
    *   Perform what-if modeling.
    *   Manage users (admin role).
    *   Upload cost export CSVs.
*   **Deployment:** Served as static files by Nginx within a Docker container.

### 2. Backend (Python FastAPI, SQLAlchemy, Pydantic, scikit-learn/Pandas)

*   **Technology:** FastAPI for the API framework, SQLAlchemy for ORM, Pydantic for data validation, Pandas for ETL operations, scikit-learn (or statsmodels) for forecasting.
*   **Purpose:**
    *   Exposes RESTful API endpoints for data ingestion, metrics, forecasting, optimization, authentication, and reporting.
    *   Handles data normalization and storage into the database.
    *   Implements business logic for Opex modeling, forecasting, and optimization heuristics.
    *   Manages user authentication and role-based access control (RBAC).
    *   Generates executive PDF reports.
*   **Modules:**
    *   `app/routers/`: Defines API endpoints (e.g., `ingestion.py`, `metrics.py`, `optimization.py`, `auth.py`, `reports.py`, `portfolio.py`).
    *   `etl/`: Contains CSV parsers (`aws_parser.py`, `azure_parser.py`, `gcp_parser.py`) and the `normalizer.py` for standardizing and storing data.
    *   `models.py`: SQLAlchemy ORM models for database entities.
    *   `schemas.py`: Pydantic models for API request/response validation.
    *   `database.py`: Database connection and session management.
*   **Deployment:** Runs as a Uvicorn server within a Docker container.

### 3. Database (PostgreSQL)

*   **Technology:** PostgreSQL (with SQLite fallback for local development).
*   **Purpose:** Stores all application data, including:
    *   Normalized multi-cloud cost lines.
    *   Provider, account, service, and resource metadata.
    *   User information and roles.
    *   Budget and forecast data.
    *   Optimization recommendations.
*   **Schema:** Defined in `backend/models.py`. Key tables include `users`, `providers`, `accounts`, `services`, `resources`, `cost_lines`, `budgets`, `forecasts`, `recommendations`.
*   **Deployment:** Runs as a separate PostgreSQL container. Data is persisted using Docker volumes.

## Data Flow

1.  **Data Ingestion:**
    *   Users upload multi-cloud cost export CSVs via the frontend, which calls the `/ingest/upload` API endpoint.
    *   Alternatively, CSVs can be dropped into the `data/inbox` directory, and the `/ingest/scan` endpoint can be triggered.
    *   The backend uses Pandas-based parsers (`aws_parser.py`, `azure_parser.py`, `gcp_parser.py`) to standardize the CSV data.
    *   The `normalizer.py` module then maps this standardized data to the application's database models, handling deduplication and bulk inserts for performance.
2.  **Metrics & Forecasting:**
    *   Frontend requests KPIs, cost trends, and forecasts from the `/metrics` API endpoints.
    *   The backend queries the `cost_lines` table, aggregates data, and applies forecasting models (e.g., exponential smoothing from scikit-learn) to generate predictions.
3.  **Optimization:**
    *   The frontend displays optimization recommendations fetched from `/optimize/recommendations`.
    *   Users can interact with "what-if" scenarios via `/optimize/what-if`, where the backend simulates cost changes based on user inputs and optimization heuristics.
4.  **Executive Reporting:**
    *   The frontend can trigger the generation of PDF reports via `/reports/executive.pdf`, which compiles data from various metrics and presents it in a concise format.

## Security

*   **Authentication:** JWT-based authentication (Simple JWT) for user login.
*   **Authorization:** Role-based access control (RBAC) implemented at the API level using FastAPI dependencies. Roles include `admin`, `finance`, `exec`, and `engineer`, each with specific permissions.
*   **Secrets Management:** Sensitive information like `SECRET_KEY` for JWT should be managed via environment variables (e.g., `.env` files for local development, Docker secrets/Kubernetes secrets for production).

## Development & Operations

*   **Containerization:** Docker and Docker Compose are used to define, run, and link the backend, frontend, and database services.
*   **Code Quality:** `ruff`/`black` for Python formatting/linting, `eslint`/`prettier` for TypeScript/React.
*   **Testing:** `pytest` for backend unit/integration tests, `Playwright` for frontend E2E tests.
*   **Makefile:** Provides convenient commands for `up`, `down`, `build`, `seed`, `test`, `fmt`, and `clean` operations.
*   **Documentation:** `README.md` for project overview, `docs/ARCHITECTURE.md` for detailed architecture, and OpenAPI auto-generated from FastAPI for API documentation.

## Future Enhancements

*   **Advanced Forecasting:** Integrate more sophisticated models like Prophet or ARIMA.
*   **Real-time Data Ingestion:** Implement streaming data ingestion from cloud provider APIs instead of CSV uploads.
*   **Enhanced Tagging:** More flexible and dynamic tag management.
*   **Alerting:** Integrate with notification services for cost anomalies or optimization opportunities.
*   **Multi-tenancy:** Support multiple organizations or business units with isolated data.
*   **UI/UX Improvements:** Richer interactive dashboards, custom report builders.

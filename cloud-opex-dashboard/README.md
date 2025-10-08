# Cloud Opex Optimization & Portfolio Analytics Dashboard

## Project Overview

This project delivers a production-ready "Cloud Opex Optimization & Portfolio Analytics Dashboard" web application. It is designed to ingest multi-cloud cost exports (AWS, Azure, GCP), model Operating Expenses (Opex), forecast run-rate, and surface optimization insights and executive dashboards. The primary goal is to provide financial transparency, cost efficiency, and enable data-driven decision-making for senior leadership regarding enterprise cloud infrastructure.

## Goals

*   **Centralize Opex:** Consolidate multi-cloud spending data (AWS, Azure, GCP) into a unified reporting and forecasting framework.
*   **Forecasting & Variance Analysis:** Provide monthly/quarterly run-rate forecasting and variance analysis against planned budgets.
*   **Savings Opportunities:** Detect savings opportunities by identifying idle/underutilized resources, Reserved Instance (RI)/Savings Plan (SP) coverage gaps, and storage tiering possibilities.
*   **Executive Reporting:** Produce executive views including Key Performance Indicators (KPIs), trendlines, top cost drivers, and risks/opportunities.
*   **What-If Modeling:** Allow users to perform "what-if" scenarios (e.g., apply a 10% commit increase, rightsize 20% of M5.2xlarge instances) to recompute modeled Opex and savings deltas.

## Tech Stack

The application is built with a modern, opinionated tech stack:

*   **Backend:** Python FastAPI, SQLAlchemy, Pydantic, scikit-learn (for forecasting), Pandas (for ETL).
*   **Database:** PostgreSQL (with SQLite for local development).
*   **Frontend:** React + Vite, TypeScript, TanStack Query, Recharts (for charts), TailwindCSS.
*   **Authentication:** Simple JWT (email/password) with role-based access (admin, finance, exec, engineer).
*   **Infrastructure/DevOps:** Docker & docker-compose, ruff/black (Python linting/formatting), eslint/prettier (TypeScript linting/formatting), pytest (API testing), Playwright (UI testing), Makefile.
*   **Documentation:** `README.md`, OpenAPI auto-generated from FastAPI, `docs/ARCHITECTURE.md`.

## Features & Requirements

### Data Ingestion
*   Support for uploading AWS CUR simplified CSV, Azure Cost Management export CSV, and GCP Billing export CSV.
*   Normalization of multi-cloud data into unified database tables (providers, accounts, projects, services, resources, cost_lines).
*   Background ETL job for data validation, field mapping, deduplication, and storage (optimized for 10k–1M cost lines using bulk inserts).
*   Provision of seed/sample data with 12–18 months of mock data for all three clouds.

### Modeling & Metrics
*   Daily & monthly aggregation by provider, account/subscription/project, service, tag (e.g., env, app, owner), and resource type.
*   Key Performance Indicators (KPIs): Total Opex (MTD/QTD/YTD), Run-rate (daily/30-day), Forecast (next 3/6/12 months), Budget vs Actual, Variance %, Savings captured, RI/SP coverage (%), Idle/Low-util ratio.
*   Forecasting: Initial implementation with simple exponential smoothing, with a pluggable interface for Prophet or ARIMA. Stores predictions with confidence intervals.
*   Variance Analysis: Highlights anomalies greater than a configurable percentage vs. plan or rolling mean.

### Optimization Engine
*   Heuristics for:
    *   **Rightsizing:** Simulates savings based on CPU/Memory utilization thresholds.
    *   **Reserved Instances / Savings Plans:** Identifies coverage gaps and simulates potential savings.
    *   **Storage Tiering:** Recommends class moves (e.g., S3/Blob/GCS) based on access frequency.
*   Calculates potential monthly and annual savings with rationale and impacted resources.
*   Supports "what-if" inputs (% rightsizing, % RI/SP purchase, % storage tiering) to recompute modeled Opex and savings deltas.

### Executive Dashboard (Frontend)
*   **Cards:** Displays key metrics like Total Opex, Run-rate, Forecast (next 3 months), Variance vs. Budget, Savings Pipeline.
*   **Charts:** Monthly trend by provider, stacked by service, top 10 cost drivers, forecast line with confidence interval band.
*   **Tables:** Lists Risks & Opportunities, Top Recommendations with dollar impact and priority.
*   **Filters:** Allows filtering by time range, provider, Business Unit/application tag, and environment.
*   **Export:** Enables CSV export for tables, PNG export for charts, and 1-click "Exec PDF" report generation (server-side).

### Portfolio Views
*   Roadmap milestones (initially static JSON).
*   Risks register and decision log (simple CRUD).
*   "Status at a glance" widget with RAG (Red, Amber, Green) statuses for operations, delivery, and finance.

### Security & Roles
*   **exec:** Read-only access to executive pages and report export.
*   **finance:** Full analytics, what-if modeling, and exports.
*   **engineer:** Optimization details and resource lists.
*   **admin:** User management and data ingestion controls.

## Repository Layout

```
cloud-opex-dashboard/
  backend/
    app/                # FastAPI routers, models, services
      routers/          # API endpoint definitions (ingestion, metrics, optimization, auth, reports, portfolio)
    etl/                # CSV parsers (aws.py, azure.py, gcp.py), normalizer.py
    tests/              # Backend unit and integration tests
    Dockerfile
    main.py             # Main FastAPI application
    database.py         # SQLAlchemy database setup
    models.py           # SQLAlchemy ORM models
    schemas.py          # Pydantic schemas
    requirements.txt    # Python dependencies
  frontend/
    src/                # React pages, components, charts, API client
    vite.config.ts
    Dockerfile
    package.json        # Node.js dependencies
  db/
    migrations/         # Database migration scripts (e.g., Alembic)
    seed/               # Scripts for seeding initial data
  data/
    inbox/              # Directory for watched CSV uploads
    samples/            # Sample CSVs for seeding
  Makefile              # Build, run, test, and utility commands
  docker-compose.yml    # Docker Compose configuration
  README.md             # Project overview and setup instructions
  docs/
    ARCHITECTURE.md     # Detailed architecture documentation
```

## Getting Started

To set up and run the project locally using Docker Compose:

1.  **Navigate to the project root:**
    ```bash
    cd cloud-opex-dashboard
    ```

2.  **Build and start the services:**
    This command will build the Docker images for the backend and frontend, create the PostgreSQL database, and start all services in detached mode.
    ```bash
    make up
    ```

3.  **Seed the database with sample data:**
    This will create dummy AWS, Azure, and GCP CSV files in `data/samples` and then ingest them into the database.
    ```bash
    make seed
    ```

4.  **Access the application:**
    *   **Frontend:** Open your browser to `http://localhost:3000`
    *   **Backend API (Swagger UI):** Open your browser to `http://localhost:8000/docs`

## Development Commands

The `Makefile` provides several useful commands for development:

*   `make up`: Builds and starts all Docker services in detached mode.
*   `make down`: Stops and removes all Docker services, networks, and volumes.
*   `make build`: Builds the Docker images for backend and frontend.
*   `make seed`: Creates sample CSVs and ingests them into the database.
*   `make test`: Runs backend (pytest) and frontend (npm test) tests.
*   `make fmt`: Formats and lints backend (ruff, black) and frontend (eslint, prettier) code.
*   `make clean`: Stops and removes Docker services, cleans up volumes, virtual environments, and generated files.

## Acceptance Criteria (Summary)

*   Successfully upload CSVs (or drop into `/data/inbox`) and see normalized data in the PostgreSQL database.
*   The Executive Dashboard loads and displays KPIs, cost trends, forecasts with confidence intervals, and top cost drivers.
*   The Optimization page lists savings recommendations with dollar impact and supports live "what-if" modeling.
*   Ability to export data to CSV/PNG and generate a concise Executive PDF report.
*   Role-based access control is enforced for different user types.
*   All code includes relevant tests and documentation.

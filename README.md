# CineMax Operations & BI System (MySQL + FastAPI + POS Dashboard)

[![Python](https://shields.io)](https://python.org)
[![FastAPI](https://shields.io)](https://tiangolo.com)
[![MySQL](https://shields.io)](https://mysql.com)

> **Enterprise-ready relational database, REST API microservice, and real-time POS & Business Intelligence dashboard built to eliminate manual spreadsheet reconciliation and double-booking errors.**

---

## The Challenge
Growing multi-location operators often rely on disconnected spreadsheets and manual entry to track daily schedules, seat inventory, and customer transactions. For **CineMax**, managing movies, screening rooms, showtimes, customer profiles, and ticket sales manually created data silos, overbooking errors, and delayed financial reporting.

## The Solution
I architected a normalized **MySQL relational database** paired with a layered **Python (FastAPI) REST microservice** and an **interactive POS & BI web dashboard**—serving as a single source of truth that enforces strict data integrity while automating operational workflows and financial reporting.

```mermaid
flowchart LR
    UI[POS & BI Web Dashboard] -->|REST / JSON + X-API-Key| API[FastAPI Layered Microservice]
    BI[Power BI / Looker / n8n] -->|GET /api/v1/bi/*| API
    API -->|Connection Pool| DB[(MySQL 8.0 Normalized DB)]
    DB -.->|Enforces PK, FK & UNIQUE| DB
```

## Key Architectural Highlights
* **5-Table Normalized Schema & Anti-Overbooking Engine:** Structured `movies`, `screens`, `showtimes`, `customers`, and `tickets` using strict Primary Keys (PK), Foreign Keys (FK), and composite `UNIQUE` constraints on `(showtime_id, seat)` to block duplicate bookings directly at the database engine level.
* **Layered FastAPI Microservice:** Built a production-ready REST API featuring MySQL Connection Pooling (`MySQLConnectionPool`), Pydantic schema validation, UTF-8 encoding, environment-based secret management (`.env`), and `X-API-Key` header authentication.
* **Interactive POS & Live BI Dashboard:** Engineered a full-stack interface connected to real-time JSON analytics endpoints (`/api/v1/bi/showtime-performance`), featuring dynamic seat maps tied to actual screen capacities, instant customer onboarding, reservation/cancellation workflows, and per-customer purchase ledgers.

## Repository Structure
```text
cinemax-mysql-bi-system/
├── app/
│   ├── config.py          # Environment variables & API key configuration
│   └── database.py        # Thread-safe MySQL Connection Pool
├── frontend/
│   └── index.html         # Interactive POS & Real-Time BI Dashboard (English)
├── sql/
│   ├── 01_schema_ddl.sql  # Normalized relational DDL schema
│   ├── 02_seed_and_lifecycle_dml.sql # Seed data & transactional lifecycle
│   └── 03_bi_reporting_queries.sql   # Executive KPI & occupancy queries
├── .env.example           # Environment configuration template
├── main.py                # FastAPI REST endpoints & Swagger UI
└── requirements.txt       # Frozen Python dependencies
```

## Quick Start (Local / Docker)
1. **Clone & configure environment:**
   ```bash
   git clone https://github.com
   cd cinemax-mysql-bi-system
   cp .env.example .env
   ```
2. **Install dependencies & start API:**
   ```bash
   pip install -r requirements.txt
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```
3. **Access interfaces:**
   * **POS & BI Dashboard:** `http://localhost:8000/`
   * **Interactive Swagger API Docs:** `http://localhost:8000/docs`

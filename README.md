# InsightPulse AI — Full-Stack Business Analytics Platform

\<p align="center">
&#x20; \<strong>Transforming raw e-commerce data into actionable business intelligence.\</strong>
\</p>

\<p align="center">
&#x20; A full-stack analytics platform combining Python, PostgreSQL, FastAPI, React, TypeScript, and AI-powered business insights.
\</p>

\<p align="center">
&#x20; \<img src="[https://img.shields.io/badge/Python-Analytics-blue?logo=python](https://img.shields.io/badge/Python-Analytics-blue?logo=python)" />
&#x20; \<img src="[https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi)" />
&#x20; \<img src="[https://img.shields.io/badge/React-Frontend-61DAFB?logo=react](https://img.shields.io/badge/React-Frontend-61DAFB?logo=react)" />
&#x20; \<img src="[https://img.shields.io/badge/TypeScript-Frontend-3178C6?logo=typescript](https://img.shields.io/badge/TypeScript-Frontend-3178C6?logo=typescript)" />
&#x20; \<img src="[https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql](https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql)" />
&#x20; \<img src="[https://img.shields.io/badge/Docker-Containerization-2496ED?logo=docker](https://img.shields.io/badge/Docker-Containerization-2496ED?logo=docker)" />
\</p>

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Business Problem](#2-business-problem)
3. [Platform Features](#3-platform-features)
4. [Dashboard Preview](#4-dashboard-preview)
5. [System Architecture](#5-system-architecture)
6. [Dataset](#6-dataset)
7. [Database Design](#7-database-design)
8. [Technology Stack](#8-technology-stack)
9. [Backend API](#9-backend-api)
10. [AI Copilot](#10-ai-copilot)
11. [Project Structure](#11-project-structure)
12. [Getting Started](#12-getting-started)
13. [Environment Configuration](#13-environment-configuration)
14. [Future Improvements](#14-future-improvements)

---

## 1. Project Overview

**InsightPulse AI** is a full-stack business analytics platform designed to transform e-commerce transaction data into meaningful business insights.

The platform combines a Python-based data processing pipeline, PostgreSQL analytical database, FastAPI backend, and an interactive React dashboard.

It provides a centralized environment for monitoring business performance, exploring revenue trends, understanding customer behavior, evaluating product performance, and analyzing regional sales.

An AI Copilot integration is also included to support natural-language business questions.

### What makes InsightPulse AI different?

Instead of building a standalone dashboard, this project brings together multiple layers of a modern analytics application:

- Data processing and analytical modeling
- Relational database design
- REST API development
- Interactive business intelligence dashboards
- AI integration for natural-language analysis
- Containerized database infrastructure

---

## 2. Business Problem

E-commerce businesses generate large volumes of transactional data, but raw data alone does not provide meaningful business intelligence.

Business teams need answers to questions such as:

| Business Question                                  | Analytics Area        |
| -------------------------------------------------- | --------------------- |
| How is revenue changing over time?                 | Revenue Intelligence  |
| Which products generate the most revenue?          | Product Performance   |
| Which customers contribute the most value?         | Customer Intelligence |
| Which countries generate the most sales?           | Regional Analytics    |
| How are customer segments distributed?             | RFM Analysis          |
| What insights can be extracted from business data? | AI Copilot            |

InsightPulse AI aims to make these insights accessible through a centralized analytics application.

---

## 3. Platform Features

### Business Overview

A centralized view of key business performance indicators:

- Total Revenue
- Total Orders
- Total Customers
- Total Products
- Units Sold

### Revenue Intelligence

Analyze revenue performance through monthly trends, revenue distribution, and order metrics.

### Customer Intelligence

Explore customer behavior using RFM-based segmentation and customer spending analysis.

### Product Performance

Identify high-performing products and compare product-level revenue and sales volume.

### Regional Analytics

Understand sales distribution across countries and identify important regional contributors.

### AI Copilot

An AI integration designed to support natural-language business questions and generate contextual responses.

### Reports

A dedicated section for business reporting and analytical summaries.

---

## 4. Dashboard Preview

The platform is designed around a modern dark-themed analytics interface.

![InsightPulse AI Dashboard](screenshots/insightpulse-dashboard.png)

_Illustrative dashboard design preview. This image is a design concept, not a screenshot of live application data._

---

## 5. System Architecture

InsightPulse AI follows a layered architecture that separates data processing, storage, backend services, and frontend presentation.

```text
              E-Commerce Dataset
               UCI Online Retail II
                       |
                       v
             Python Data Processing
             ├── Data Ingestion
             ├── Cleaning
             └── Transformation
                       |
                       v
              Analytical Data Model
              ├── Fact Sales
              ├── Dimension Tables
              └── RFM Analysis
                       |
                       v
                  PostgreSQL
                 Docker Container
                       |
                       v
                 FastAPI Backend
                 ├── Database Layer
                 ├── Overview API
                 ├── Revenue API
                 ├── Customer API
                 ├── Product API
                 ├── Regional API
                 └── AI Copilot API
                       |
                       v
             React + TypeScript Frontend
                 ├── Business Overview
                 ├── Revenue Intelligence
                 ├── Customer Intelligence
                 ├── Product Performance
                 ├── Regional Analytics
                 ├── AI Copilot
                 └── Reports
                       |
                       v
               Business Insights
```

---

## 6. Dataset

**Dataset:** [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)

The project uses historical e-commerce transaction data from a UK-based online retailer with international customers.

| Attribute        | Details                         |
| ---------------- | ------------------------------- |
| Source           | UCI Machine Learning Repository |
| Format           | Excel                           |
| Original Records | 1,067,371                       |
| Columns          | 8                               |
| Date Range       | December 2009 – December 2011   |
| Business Domain  | E-commerce                      |
| Currency         | GBP                             |

### Analytical Data

The processed dataset contains approximately:

| Dataset              | Records |
| -------------------- | ------: |
| Cleaned Transactions | 793,610 |
| Fact Sales           | 793,609 |
| Customers            |   5,878 |
| Products             |   4,631 |
| Dates                |     604 |
| Regions              |      41 |
| RFM Analysis         |   5,878 |

---

## 7. Database Design

PostgreSQL is used as the primary analytical database.

The database follows a dimensional modeling approach with fact and dimension tables.

### Core Tables

| Table          | Purpose                             |
| -------------- | ----------------------------------- |
| `fact_sales`   | Transaction-level sales information |
| `dim_customer` | Customer attributes                 |
| `dim_product`  | Product information                 |
| `dim_date`     | Date dimensions                     |
| `dim_region`   | Country and regional information    |
| `rfm_analysis` | Customer segmentation metrics       |

The database is hosted in a Docker container for consistent local development.

---

## 8. Technology Stack

| Layer                 | Technologies           |
| --------------------- | ---------------------- |
| Programming Language  | Python                 |
| Data Processing       | Pandas, NumPy          |
| Database              | PostgreSQL             |
| Database Connectivity | SQLAlchemy, Psycopg    |
| Backend Framework     | FastAPI                |
| Frontend Framework    | React                  |
| Frontend Language     | TypeScript             |
| Build Tool            | Vite                   |
| Visualization         | Recharts               |
| API Communication     | Axios, REST APIs       |
| AI Integration        | OpenAI API             |
| Infrastructure        | Docker, Docker Compose |
| Version Control       | Git, GitHub            |

---

## 9. Backend API

The backend is developed using FastAPI and provides REST endpoints for analytics and AI functionality.

### Analytics Endpoints

| Method | Endpoint                              | Description                   |
| ------ | ------------------------------------- | ----------------------------- |
| GET    | `/health`                             | Backend health check          |
| GET    | `/health/db`                          | Database connectivity check   |
| GET    | `/api/v1/analytics/overview`          | Business overview metrics     |
| GET    | `/api/v1/analytics/monthly-revenue`   | Monthly revenue analysis      |
| GET    | `/api/v1/analytics/regions`           | Regional performance          |
| GET    | `/api/v1/analytics/top-products`      | Top-performing products       |
| GET    | `/api/v1/analytics/customer-segments` | RFM customer segments         |
| POST   | `/api/v1/ai/ask`                      | Natural-language AI questions |

Interactive API documentation is available through Swagger UI:

`http://127.0.0.1:8000/docs`

---

## 10. AI Copilot

InsightPulse AI includes an OpenAI-powered backend integration designed to answer business-related questions.

The AI service can be configured using an OpenAI API key.

Example questions:

- What are the major business performance indicators?
- Which areas of the business should be investigated?
- How can customer segmentation support business decisions?
- What insights can be drawn from sales performance?

**Note:** The backend supports demo mode when an API key is not configured. Live AI responses require a valid OpenAI API key. The natural-language interface and its complete integration are still under development.

---

## 11. Project Structure

```text
InsightPulse-main/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── ai.py
│   │   │   └── analytics.py
│   │   ├── core/
│   │   │   └── database.py
│   │   ├── services/
│   │   │   └── openai_service.py
│   │   └── main.py
│   └── tests/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   └── dashboard/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── types/
│   │   ├── App.tsx
│   │   ├── App.css
│   │   └── index.css
│   ├── package.json
│   └── vite.config.ts
│
├── data/
│   ├── raw/
│   └── processed/
│
├── database/
│   ├── schema.sql
│   ├── staging.sql
│   ├── transformations.sql
│   └── analytical_views.sql
│
├── scripts/
│   └── load_processed_data.py
│
├── src/
│   ├── database/
│   ├── pipeline.py
│   └── utils/
│
├── screenshots/
│   └── insightpulse-dashboard.png
│
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
├── run_pipeline.py
└── README.md
```

---

## 12. Getting Started

### Prerequisites

- Python
- Node.js and npm
- Docker Desktop
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Aayushh001/InsightPulse-AI.git
cd InsightPulse-AI
```

### 2. Create and activate a Python environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Update the environment variables if your local database configuration differs.

### 5. Start PostgreSQL

```bash
docker compose up -d
```

### 6. Start the FastAPI backend

From the project root:

```bash
uvicorn backend.app.main:app --reload
```

Backend:

`http://127.0.0.1:8000`

Swagger documentation:

`http://127.0.0.1:8000/docs`

### 7. Start the React frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

`http://localhost:5173`

---

## 13. Environment Configuration

The application uses environment variables for database connectivity and AI configuration.

Important configuration variables include:

```env
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
```

Database configuration should match the settings in your local `.env.example` and Docker Compose configuration.

**Security:** Never commit your actual `.env` file or expose API keys in source code.

---

## 14. Future Improvements

The following improvements can extend the platform:

- Complete the AI Copilot frontend and analytics context integration.
- Add functional date-range filters.
- Implement downloadable business reports.
- Add automated data refresh and scheduled ETL execution.
- Introduce role-based authentication and authorization.
- Add caching with Redis for frequently requested analytics.
- Introduce automated testing and CI/CD workflows.
- Add advanced forecasting and customer churn analysis.
- Improve observability, logging, and deployment infrastructure.

---

## Acknowledgements

- [UCI Machine Learning Repository — Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
- [FastAPI](https://fastapi.tiangolo.com/)
- [React](https://react.dev/)
- [PostgreSQL](https://www.postgresql.org/)
- [OpenAI API](https://platform.openai.com/docs/)

---

\<p align="center"> Built with Python, FastAPI, React, PostgreSQL, and AI. \</p>

\<p align="center"> \<strong>InsightPulse AI\</strong> \</p>

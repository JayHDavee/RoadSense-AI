# 🛣️ RoadSense AI — Road Quality Monitoring System

> An AI-powered platform for automated road quality testing, fraud detection, and government oversight across construction projects.

---

## 📋 Table of Contents
- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Workflow](#workflow)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Running Locally](#running-locally)
- [API Reference](#api-reference)
- [Future Work](#future-work)

---

## Overview

RoadSense AI digitizes and automates the road quality inspection process for government construction projects. It assigns road stretches to certified engineers, validates their field test submissions using GPS geo-fencing and AI video analysis, and surfaces fraud risks to government officials via a real-time dashboard.

**Key Problems Solved:**
- Manual, paper-based road quality tests are slow and easy to falsify
- No geo-verification of whether engineers were physically on-site
- Duplicate video uploads used to fake multiple test completions
- No centralized fraud scoring visible to government oversight

---

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     CLIENTS                             │
│  Next.js Web (Engineer/Contractor/Govt Dashboard)       │
│  Flutter Mobile App (Field Engineer)                    │
└────────────────────┬────────────────────────────────────┘
                     │ HTTPS
┌────────────────────▼────────────────────────────────────┐
│               FastAPI Backend (Python)                  │
│  /auth  /assignments  /tests  /media  /reports          │
│  JWT Auth · RBAC · Geo-fence Validation                 │
└──────┬──────────────┬──────────────┬────────────────────┘
       │              │              │
┌──────▼──────┐ ┌─────▼──────┐ ┌────▼──────────────────┐
│  PostgreSQL  │ │   Redis    │ │        MinIO          │
│  + PostGIS   │ │  (Queue)   │ │  (Media File Store)   │
│  (Database) │ └─────┬──────┘ └───────────────────────┘
└─────────────┘       │
               ┌──────▼──────────────────────┐
               │    Celery Worker            │
               │  Fraud Scoring Engine       │
               │  YOLOv8 Equipment Detector  │
               │  Video Duplicate Hash Check │
               └─────────────────────────────┘
```

---

## Workflow

### 1. Assignment Phase
```
Admin creates Project (road stretch GeoLineString)
    → Assignment Engine slices road into segments using PostGIS
    → Assigns each segment to a certified Field Engineer
    → Engineer notified via mobile app
```

### 2. Field Testing Phase
```
Engineer arrives on-site
    → GPS coordinates captured (must be within 50m of assigned location)
    → Engineer fills digital test form (thickness, material, compaction)
    → Records video evidence of equipment and road surface
    → Submits via Flutter mobile app or web portal
```

### 3. AI Validation Phase
```
Submission received by FastAPI
    → SHA-256 hash generated for video (duplicate check)
    → Celery task dispatched to fraud scoring worker
    → YOLOv8 scans video frames for required equipment
    → Geo-fence validated: drift > 50m → automatic fraud flag
    → Composite fraud risk score (0–100) computed
    → Result stored; contractor and govt dashboard updated
```

### 4. Oversight Phase
```
Government Dashboard shows:
    → Real-time risk heatmap per road sector
    → Fraud alert feed with reasons
    → Audit trail for each submission
    → PDF certificate generation for compliant tests
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Backend API** | Python 3.11, FastAPI, Uvicorn |
| **Database** | PostgreSQL 15 + PostGIS (geo-spatial queries) |
| **ORM & Migrations** | SQLAlchemy, GeoAlchemy2, Alembic |
| **Task Queue** | Celery + Redis |
| **Object Storage** | MinIO (S3-compatible, local dev) |
| **AI / CV** | YOLOv8 (Ultralytics), OpenCV |
| **Auth** | JWT (PyJWT), Passlib bcrypt |
| **Frontend** | Next.js 16, React 19, Tailwind CSS v4 |
| **Mobile** | Flutter 3 (Dart), Geolocator, Image Picker |
| **Containerization** | Docker, Docker Compose |

---

## Project Structure

```
roadsense/
├── backend/
│   ├── app/
│   │   ├── api/           # FastAPI routers (auth, assignments, tests, media, reports)
│   │   ├── models/        # SQLAlchemy ORM models
│   │   ├── services/      # Assignment engine, fraud scorer
│   │   ├── db/            # Database connection, seed script
│   │   └── main.py        # FastAPI app entry point
│   ├── alembic/           # Database migrations
│   └── requirements.txt
├── frontend/
│   └── src/app/
│       ├── page.tsx                     # Login / role selection page
│       └── dashboard/
│           ├── engineer/page.tsx        # Engineer assignments view
│           ├── contractor/page.tsx      # Contractor compliance view
│           └── government/page.tsx     # Govt risk heatmap & alerts
└── mobile/
    └── lib/
        ├── main.dart
        └── screens/assignment_list.dart
```

---

## Running Locally

### Prerequisites
- Docker Desktop running
- Node.js v20+
- Python 3.11+

### 1. Start Infrastructure
```bash
cd roadsense
docker-compose up -d
```

### 2. Start Backend
```bash
cd backend
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python -m app.db.seed        # seed demo data
uvicorn app.main:app --reload
# API running at http://localhost:8000
# Swagger docs at http://localhost:8000/docs
```

### 3. Start Frontend
```bash
cd frontend
npm install
npm run dev
# Dashboard at http://localhost:3000
```

### Demo Accounts (after seeding)
| Role | Email | Password |
|---|---|---|
| Engineer | engineer1@roadsense.ai | test1234 |
| Contractor | contractor1@roadsense.ai | test1234 |
| Govt Admin | admin@roadsense.ai | test1234 |

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/auth/login` | Authenticate user, returns JWT |
| `GET` | `/assignments/` | List assignments for logged-in user |
| `POST` | `/assignments/create` | Create new test assignment |
| `POST` | `/tests/submit` | Submit a test result with geo-check |
| `POST` | `/media/upload` | Upload video/image, returns file hash |
| `GET` | `/reports/generate-pdf/{id}` | Download PDF certificate |

---

## Future Work

### 🌍 Citizen Road Damage Reporting Portal
One of the most impactful extensions of RoadSense AI would be empowering **ordinary citizens** to directly report road damage to local authorities:

- **Mobile-first damage report form**: Citizens open a simple web/app interface and upload a photo or short video of a pothole, crack, or road collapse directly from their phone camera.
- **Automatic geo-tagging**: The device GPS coordinates are captured automatically at the time of upload, precisely locating the damage on a map without requiring any manual input.
- **AI damage severity classification**: The YOLOv8 model (already integrated) would be extended to classify road damage type (pothole, cracking, subsidence) and severity level (Low / Medium / Critical) from citizen photos.
- **Authority alert routing**: Based on the GPS location, the system automatically identifies the responsible municipal ward or PWD (Public Works Department) division and sends an alert with a deadline. Critical damage would trigger an immediate SMS/email escalation.
- **Real-time status tracking**: Citizens receive a ticket ID and can track the status of their report (Received → Assigned → Work in Progress → Resolved) through a public-facing portal, creating transparency and accountability.
- **Deadline enforcement dashboard**: Government officials see an aging report of unresolved complaints sorted by severity and days overdue, ensuring no report falls through the cracks.
- **Incentivization model**: Citizens who report verified damage could receive acknowledgment points or recognition, crowdsourcing real-time road condition data at scale.

> This extension transforms RoadSense AI from a **contractor monitoring tool** into a **full civic infrastructure health platform** — bridging the gap between the public and the authorities responsible for maintaining safe roads.

### Other Planned Improvements
- **Live Mapbox/Google Maps integration** for geographic heatmaps
- **WhatsApp/SMS notifications** for engineers and contractors via Twilio
- **Offline-first Flutter app** for engineers in low-connectivity field areas
- **Multi-city support** with district-level administrative boundaries
- **Predictive analytics** — ML model to predict which road stretches will fail QC based on contractor history

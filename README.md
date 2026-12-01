# Warehouse Management System — API

<p align="center">
  <strong>A role-aware warehouse management REST API built with Django REST Framework.</strong>
  <br />
  Provides authentication, warehouse operations, pallet management, shuttle monitoring, operation tracking, and occupancy analytics.
</p>

---

## Overview

The Warehouse Management System backend powers a grid-based warehouse application designed to manage storage locations, pallet movement, operational activity, and warehouse visibility across different user roles.

Built with **Django** and **Django REST Framework**, the API provides persistent data storage, authentication, and role-based access control for the frontend application.

## Features

| Feature | Description |
|---|---|
| Authentication | Token-based authentication |
| Role-based permissions | Admin, Technician and Auditor access |
| Warehouse map | Storage slot status and warehouse layout data |
| Pallet operations | Loading and unloading workflows |
| Shuttle monitoring | Shuttle status and battery information |
| Operation history | Recorded warehouse operations |
| Occupancy analytics | Historical warehouse occupancy data |
| User management | Admin-controlled user management |

## Architecture

```mermaid
flowchart TD
    A[React Frontend] --> B[Django REST API]
    B --> C[Authentication & Permissions]
    C --> D[Warehouse Services]
    D --> E[SQLite Database]
    E --> F[Slots, Pallets, History, Shuttle & Users]
```

### Technology Stack

- **Framework:** Django
- **API:** Django REST Framework
- **Authentication:** Token Authentication
- **Database:** SQLite
- **Language:** Python

## API Overview

| Endpoint | Method | Description |
|---|---|---|
| `/api/login/` | POST | Authenticate user |
| `/api/map/` | GET | Retrieve warehouse map |
| `/api/load/` | POST | Load a pallet |
| `/api/unload/` | POST | Unload a pallet |
| `/api/shuttle/` | GET | Retrieve shuttle information |
| `/api/history/` | GET | Retrieve operation history |
| `/api/occupancy-history/` | GET | Retrieve occupancy analytics |
| `/api/users/` | GET / POST / PATCH | Manage users |

<sub>Access to endpoints is governed by authentication and role-based permissions.</sub>

## Access Control

| Role | Permissions |
|---|---|
| **Admin** | Full warehouse and user management capabilities |
| **Technician** | Pallet loading and unloading operations |
| **Auditor** | Read-only access to warehouse information and analytics |

Permissions are enforced by the backend rather than relying solely on frontend visibility.

## Getting Started

### Prerequisites

- Python 3.10+
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Mohitmandhyani/warehouse-api.git
cd warehouse-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate the environment:

**Windows**

```bash
.venv\Scripts\activate
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the environment

Use `.env.example` as a reference for the environment variables required by the application.

Configure your environment before running the server. Do not use production secrets in development or commit secret credentials to the repository.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Run the development server

```bash
python manage.py runserver
```

The API will be available at:

`http://127.0.0.1:8000/api/`

## Configuration

The backend supports environment-based configuration for deployment and local development.

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Django secret key |
| `DJANGO_DEBUG` | Debug mode |
| `DJANGO_ALLOWED_HOSTS` | Allowed hostnames |
| `DJANGO_CORS_ALLOWED_ORIGINS` | Allowed frontend origins |
| `EVAL_ADMIN_USERNAME` | Seed administrator username |
| `EVAL_ADMIN_PASSWORD` | Seed administrator password |
| `EVAL_AUDITOR_USERNAME` | Seed auditor username |
| `EVAL_AUDITOR_PASSWORD` | Seed auditor password |
| `EVAL_TECHNICIAN_USERNAME` | Seed technician username |
| `EVAL_TECHNICIAN_PASSWORD` | Seed technician password |

Refer to `.env.example` for the configuration template.

## Project Structure

```text
warehouse-api/
├── config/
│   └── settings.py
├── warehouse/
│   ├── models.py
│   ├── views.py
│   ├── permissions.py
│   ├── auth_views.py
│   └── ...
├── manage.py
├── requirements.txt
└── README.md
```

<sub>Structure may evolve as the application develops.</sub>

## Frontend

The API is consumed by the Warehouse Management System frontend.

**Frontend Repository:**  
https://github.com/Mohitmandhyani/warehouse-ui

## Security

- Authentication required for protected endpoints.
- Role-based permissions enforced on backend endpoints.
- Environment-based configuration for deployment.
- Database and environment files excluded from version control.

## Project

Developed as part of a Full-Stack Software Engineer take-home assignment.

---

<p align="center">
  <strong>Warehouse Management System</strong>
  <br />
  Django REST Framework · Python · SQLite
</p>

# Warehouse Management System — Backend Design

## 1. Overview

The backend is responsible for persistent warehouse data, authentication, authorization, operational workflows, and analytical data exposed to the frontend.

The application is built with Django and Django REST Framework and uses SQLite for persistent local storage.

## 2. Architecture

The backend follows Django's application structure, separating configuration, models, views, authentication, and permission logic.

```mermaid
flowchart TD
    A[Frontend Client] --> B[REST API]
    B --> C[Authentication]
    C --> D[Role-Based Permissions]
    D --> E[API Views]
    E --> F[Models]
    F --> G[SQLite Database]
```

## 3. Data Model

The backend manages the following core entities:

- **StorageSlot:** Represents warehouse storage locations and their occupancy state.
- **Pallet:** Stores pallet identification, barcode, product, quantity and destination details.
- **OperationHistory:** Records warehouse loading and unloading operations.
- **Shuttle:** Tracks shuttle identification, status and battery information.
- **DailyWarehouseSnapshot:** Stores warehouse occupancy snapshots for historical analytics.
- **UserProfile:** Associates application roles with users.

## 4. Authentication and Authorization

The backend uses token-based authentication.

Application roles:

| Role | Access |
|---|---|
| Admin | Management and operational access, including user management |
| Technician | Pallet loading and unloading |
| Auditor | Read-only warehouse access |

Permissions are enforced by backend permission classes and endpoint-level restrictions.

## 5. Operational Workflows

### Loading

1. An authorized user submits pallet information and a target location.
2. The backend validates the request and permissions.
3. The storage and pallet data are updated.
4. The operation is recorded in the history.

### Unloading

1. An authorized user requests unloading of an occupied location.
2. The backend validates the request and permissions.
3. The pallet and slot state are updated.
4. The operation is recorded in the history.

### User Management

Administrators can create users, update roles, and manage active status through the user-management endpoint.

Additional validations prevent certain unsafe account-management operations, including deactivation of the last active administrator.

## 6. API Design

The API exposes endpoints for:

- Authentication
- Warehouse map data
- Pallet loading
- Pallet unloading
- Shuttle status
- Operation history
- Occupancy history
- User management

The frontend communicates with the API using HTTP requests and authentication tokens.

## 7. Historical Analytics

Occupancy snapshots and operation records support historical warehouse reporting.

The occupancy history endpoint provides historical data used by the auditor dashboard to inspect occupancy trends.

## 8. Persistence

SQLite is used as the database for the project.

Django migrations are used to manage database schema changes.

## 9. Security Considerations

- Authentication on protected endpoints.
- Backend-enforced role permissions.
- Environment-driven configuration.
- Sensitive environment files excluded from version control.
- Validation of user-management operations.

## 10. Design Tradeoffs

SQLite keeps the application simple to run, configure and evaluate.

The API is structured to separate permission logic, request handling and persistence, making future migration to a larger database or expanded application architecture possible.

---

*Backend design documentation for the Warehouse Management System.*

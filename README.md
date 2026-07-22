# Project Management API with Role-Based Access Control (RBAC)

## Project Overview

This project is a backend REST API developed using FastAPI. It provides a Project Management System with Role-Based Access Control (RBAC), Activity Tracking, Notification Management, and Audit Logging.

The application uses JWT Authentication for secure access, SQLAlchemy ORM for database operations, Alembic for database migrations, and Background Tasks for asynchronous notifications.

---

# Features

## Authentication

- User Signup
- User Login
- User Logout
- JWT Authentication
- Current User Profile

---

## Role-Based Access Control (RBAC)

### Admin

- Create Projects
- Update Projects
- Delete Projects
- Manage Project Members
- Assign Tasks
- View All Projects
- View All Tasks
- View Project Analytics

### Manager

- Create Projects
- Update Projects
- Assign Tasks
- Reassign Tasks
- Update Task Deadlines
- View Projects
- View Analytics

### Member

- View Assigned Projects
- View Assigned Tasks
- Update Task Status

---

# Activity Log System

The system automatically records important user activities.

### Activities Tracked

- User Login
- User Logout
- Project Created
- Project Updated
- Project Deleted
- Task Created
- Task Reassigned
- Task Status Updated
- Task Deadline Updated
- Task Completed
- Project Member Added

---

# Notification System

Notifications are automatically generated for:

- Task Assigned
- Task Reassigned
- Task Deadline Updated
- Project Updated
- Task Completed
- New Member Added to Project

---

# Audit Trail

The system maintains audit logs for important data changes.

### Audit Examples

- Project Name Changed
- Project Description Changed
- Task Assignment Changed
- Task Status Changed
- Task Due Date Changed

---

# Notification APIs

- GET /notifications
- GET /notifications/unread
- PUT /notifications/{id}/read
- PUT /notifications/read-all
- DELETE /notifications/{id}

---

# Activity APIs

- GET /activities
- GET /activities/user/{user_id}
- GET /activities/project/{project_id}
- Filter Activities by Action
- Filter Activities by Date

---

# Technologies Used

- FastAPI
- Python
- SQLAlchemy ORM
- SQLite
- Pydantic
- JWT Authentication
- Alembic
- Background Tasks
- Uvicorn

---

# Database Tables

### Users

- id
- full_name
- email
- password
- role

### Projects

- id
- name
- description
- created_by
- created_at

### Project Members

- id
- project_id
- user_id

### Tasks

- id
- title
- description
- status
- priority
- due_date
- assigned_to
- project_id

### Activity Logs

- id
- user_id
- action
- entity_type
- entity_id
- description
- created_at

### Notifications

- id
- user_id
- title
- message
- is_read
- created_at

### Audit Logs

- id
- entity_type
- entity_id
- field_name
- old_value
- new_value
- changed_by
- changed_at

---

# API Endpoints

## Authentication

- POST /auth/signup
- POST /auth/login
- POST /auth/logout
- GET /auth/me

## Projects

- POST /projects
- GET /projects
- GET /projects/{id}
- PUT /projects/{id}
- DELETE /projects/{id}
- GET /projects/{id}/analytics

## Project Members

- POST /projects/{id}/members
- GET /projects/{id}/members

## Tasks

- POST /tasks
- GET /tasks
- GET /tasks/{id}
- PUT /tasks/{id}
- DELETE /tasks/{id}
- PATCH /tasks/{task_id}/status

## Activities

- GET /activities
- GET /activities/user/{user_id}
- GET /activities/project/{project_id}

## Notifications

- GET /notifications
- GET /notifications/unread
- PUT /notifications/{id}/read
- PUT /notifications/read-all
- DELETE /notifications/{id}

## Audit Logs

- GET /audit-logs
- GET /audit-logs/{entity_type}/{entity_id}

---

# Installation

## Clone Repository

```bash
git clone <repository_url>
```

## Move to Project Folder

```bash
cd Project_Management_RBAC
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Run Alembic Migration

```bash
alembic upgrade head
```

## Run Server

```bash
uvicorn app.main:app --reload
```

---

# API Documentation

Swagger UI

```
http://127.0.0.1:8000/docs
```

ReDoc

```
http://127.0.0.1:8000/redoc
```

---

# Project Structure

```
Project_Management_RBAC
│
├── alembic/
├── app/
│   ├── routers/
│   ├── utils/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── dependencies.py
│   └── config.py
│
├── .env
├── requirements.txt
├── alembic.ini
└── README.md
```

---

# Author

**Kishore Varma**
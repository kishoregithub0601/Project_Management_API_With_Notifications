# Project Management API with Role-Based Access Control (RBAC)

## Project Overview

This project is a backend REST API developed using FastAPI. It provides a Project Management System with Role-Based Access Control (RBAC), allowing users to manage projects, project members, and tasks based on their assigned roles.

The application uses JWT Authentication for secure access and SQLAlchemy ORM for database operations.

---

## Features

### Authentication
- User Signup
- User Login
- JWT Authentication
- Current User Profile

### Role-Based Access Control (RBAC)

#### Admin
- Create Projects
- Update Projects
- Delete Projects
- Manage Project Members
- Assign Tasks
- View All Projects
- View All Tasks
- View Project Analytics

#### Manager
- Create Projects
- Update Projects
- Assign Tasks
- Reassign Tasks
- Update Task Deadlines
- View All Projects
- View Project Analytics

#### Member
- View Assigned Projects
- View Assigned Tasks
- Update Own Task Status

---

## Technologies Used

- FastAPI
- Python
- SQLAlchemy ORM
- SQLite
- Pydantic
- JWT Authentication
- Alembic
- Uvicorn

---

## Database Tables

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

### ProjectMembers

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

---

## API Endpoints

### Authentication

- POST /auth/signup
- POST /auth/login
- GET /auth/me

### Projects

- POST /projects
- GET /projects
- GET /projects/{id}
- PUT /projects/{id}
- DELETE /projects/{id}
- GET /projects/{id}/analytics

### Project Members

- POST /projects/{id}/members
- GET /projects/{id}/members

### Tasks

- POST /tasks
- GET /tasks
- GET /tasks/{id}
- PUT /tasks/{id}
- DELETE /tasks/{id}
- PATCH /tasks/{task_id}/status

---

## Installation

### Clone Repository

```bash
git clone <repository_url>
```

### Move to Project Folder

```bash
cd Project_Management_RBAC
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Alembic Migration

```bash
alembic upgrade head
```

### Run Server

```bash
uvicorn app.main:app --reload
```

---

## API Documentation

Swagger UI

```
http://127.0.0.1:8000/docs
```

ReDoc

```
http://127.0.0.1:8000/redoc
```

---

## Project Structure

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

## Author
Kishore Varma

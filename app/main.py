from fastapi import FastAPI

from app.database import Base, engine
from app.routers import auth,projects, project_members, tasks, activities, notifications,audit_logs

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Project Management API",
    version="1.0.0"
)

app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(project_members.router)
app.include_router(tasks.router)
app.include_router(activities.router)
app.include_router(notifications.router)
app.include_router(audit_logs.router)


@app.get("/")
def home():
    return {
        "message": "Project Management API is Running Successfully!"
    }
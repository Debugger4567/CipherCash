from fastapi import FastAPI
from app.database import create_db_and_tables
from app.models.user import User  # Import models so SQLModel knows about them

app = FastAPI()

@app.on_event("startup")
def on_startup():
    try:
        create_db_and_tables()
    except Exception as e:
        print("⚠️ Database not ready:", e)


@app.get("/")
def root():
    return {"status": "ok"}


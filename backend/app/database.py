from sqlmodel import SQLModel, create_engine
from sqlalchemy.pool import NullPool
from dotenv import load_dotenv
from app.models.user import User
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(
    DATABASE_URL,
    poolclass=NullPool,  # required for Supabase
    echo=True,
)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

"""
Database setup using SQLAlchemy ORM.
Stores raw sensor readings (voltage, current, power) with timestamps.

Uses SQLite locally by default (zero setup). In production, set the
DATABASE_URL env var to a Postgres connection string (e.g. from Render or
Supabase) and it will be used automatically -- nothing else in the app
needs to change.
"""
import os

from sqlalchemy import create_engine, Column, Integer, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./energy.db")

# Render/Supabase sometimes hand out "postgres://" URLs; SQLAlchemy 2.x
# requires the "postgresql://" scheme.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Reading(Base):
    __tablename__ = "readings"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, index=True, nullable=False)
    voltage = Column(Float, nullable=False)      # volts
    current = Column(Float, nullable=False)      # amps
    power = Column(Float, nullable=False)         # watts


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

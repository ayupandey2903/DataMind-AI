import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase


# 1. Find the project's root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# 2. Load private environment variables
load_dotenv(BASE_DIR / ".env")


# 3. Read database credentials
DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")


# 4. Construct the database connection URL
DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
    query={"charset": "utf8mb4"}
)


# 5. Create the database engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


# 6. Create a database session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# 7. Base class for future database models
class Base(DeclarativeBase):
    pass


# 8. Function to test database connectivity
def check_database_connection():
    with engine.connect() as connection:
        return connection.execute(
            text("SELECT 1")
        ).scalar_one()

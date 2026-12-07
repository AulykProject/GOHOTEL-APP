# File: database.py
# Lapisan 1: Konfigurasi Engine MySQL & Session SQLAlchemy

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Ganti PASSWORD_KAMU dengan password root MySQL di laptopmu
DATABASE_URL = "mysql+pymysql://root:12341234@localhost:3306/gohotel_db"

engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
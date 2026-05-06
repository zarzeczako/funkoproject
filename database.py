from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime
import os
from dotenv import load_dotenv

load_dotenv()
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./fallback.db")
engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class EvaluationRecord(Base):
    __tablename__ = "evaluations"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    raw_title = Column(String)
    matched_item = Column(String)
    asking_price = Column(Float)
    predicted_fmv = Column(Float)
    expected_profit = Column(Float)
    is_anomaly = Column(Boolean)
    status = Column(String)
    yolo_status = Column(String, default="NONE") # <--- 🚀 NOWOŚĆ: Miejsce na wynik z YOLO

# --- NOWA TABELA: ZŁOTY KATALOG ---
class FunkoCatalog(Base):
    __tablename__ = "funko_catalog"
    id = Column(Integer, primary_key=True, index=True)
    hobbydb_id = Column(String, unique=True, index=True) # ID z PopPriceGuide
    official_title = Column(String, index=True)
    franchise = Column(String) # np. Star Wars, Anime
    estimated_value = Column(Float) # Oficjalne FMV
    image_url = Column(String) # Link do zdjęcia na front!
    last_updated = Column(DateTime, default=datetime.datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
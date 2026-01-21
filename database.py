from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///./modameta.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ClothingItem(Base):
    __tablename__ = "wardrobe"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    category = Column(String)
    color = Column(String)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
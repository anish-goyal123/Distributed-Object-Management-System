from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# The format is dialect+driver://username:password@host:port/database
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:sqlPassword%40123@localhost:3306/ecommerce_db"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
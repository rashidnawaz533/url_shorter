from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import app.config as config

Base = declarative_base()


engine = create_engine(config.DATABASE_URL)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()
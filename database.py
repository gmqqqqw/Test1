import os
import sys

from sqlalchemy import Column, Float, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()


class CropPlan(Base):
    __tablename__ = 'crop_plans'

    id = Column(Integer, primary_key=True)
    crop = Column(String)
    year = Column(Integer)
    area = Column(Float)
    yield_ = Column(Float)
    volume = Column(Float)
    waste = Column(Float)
    seeds = Column(Float)
    sales = Column(Float)


def db_path():
    base = os.path.dirname(
        sys.executable if getattr(sys, 'frozen', False) else os.path.abspath(__file__)
    )
    return os.path.join(base, 'finance.db')


engine = create_engine(f'sqlite:///{db_path()}')
Base.metadata.create_all(engine)
session = sessionmaker(bind=engine)()

CROPS = ['Подсолнечник', 'Ячмень', 'Пшеница']

SEED_NORMS = {
    'Подсолнечник': 0.2,
    'Ячмень': 2.9,
    'Пшеница': 2.5,
}

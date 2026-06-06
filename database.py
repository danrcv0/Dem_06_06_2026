from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Optional
import os
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Date, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

DATABASE_URL = "sqlite:///bookstore.db"
Base = declarative_base()


class Database:
    _instance = None
    _engine = None
    _session_factory = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        self._engine = create_engine(DATABASE_URL, echo=False)
        self._session_factory = sessionmaker(bind=self._engine)
        self._create_tables()

    def _create_tables(self):
        Base.metadata.create_all(self._engine)

    def get_session(self) -> Session:
 
        return self._session_factory()

    def get_engine(self):
        return self._engine



db = Database()


def get_session():
    return db.get_session()


def init_db():
    db._create_tables()


def close_db():
    if db._engine:
        db._engine.dispose()



class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, autoincrement=True)
    fio = Column(String(255), nullable=False)
    login = Column(String(100), nullable=False, unique=True)
    password = Column(String(50), nullable=False)
    role = Column(String(50), nullable=False)

    orders = relationship("Order", back_populates="user")

    def __repr__(self):
        return f"<User(id={self.id}, login='{self.login}', role='{self.role}')>"
    
class Book(Base):
    __tablename__ = 'books'

    article = Column(String(20), primary_key=True)
    title = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)
    description = Column(Text)
    supplier = Column(String(255), nullable=False)
    manufacturer = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)
    unit = Column(String(20), nullable=False, default="шт")
    stock = Column(Integer, nullable=False, default=0)
    discount = Column(Integer, default=0)
    image = Column(String(255))

    def __repr__(self):
        return f"<Book(id={self.id}, title='{self.title}', price={self.price})>"


class PickupPoint(Base):
    __tablename__ = 'pickup_points'

    id = Column(Integer, primary_key=True, autoincrement=True)
    address = Column(String(255), nullable=False)

    orders = relationship("Order", back_populates="pickup_point")

    def __repr__(self):
        return f"<PickupPoint(id={self.id}, address='{self.address}')>"


class Order(Base):
    __tablename__ = 'orders'

    id = Column(Integer, primary_key=True, autoincrement=True)
    book_ids = Column(String(500), nullable=False)
    status = Column(String(50), nullable=False, default="Новый")
    pickup_point_id = Column(Integer, ForeignKey('pickup_points.id'))
    order_date = Column(Date, nullable=False)
    delivery_date = Column(Date, nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    pickup_point = relationship("PickupPoint", back_populates="orders")
    user = relationship("User", back_populates="orders")

    def __repr__(self):
        return f"<Order(id={self.id}, status='{self.status}')>"



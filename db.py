"""Database models."""

from sqlalchemy import Column, Integer, String, ForeignKey, create_engine, Boolean, UniqueConstraint
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)
    password = Column(String, nullable=False)
    is_admin = Column(Boolean, default=False)
    
    owner_dashboard = relationship("Dashboard", back_populates="owner", cascade="all, delete-orphan")
    shared_dashboard = relationship("UserDashboards", back_populates="user")
    
class UserDashboards(Base):
    __tablename__ = 'users_dashboards'
    __table_args__ = (UniqueConstraint('user_id', 'dashboard_id'),)
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    dashboard_id = Column(Integer, ForeignKey('dashboards.id'), nullable=False)
    
    permission = Column(String, default='read')
    
    dashboard = relationship("Dashboard", back_populates="shared_user")
    user = relationship("User", back_populates="shared_dashboard")
    
    
class Dashboard(Base):
    __tablename__ = 'dashboards'
    
    id = Column(Integer, primary_key=True)
    title = Column(String)
    owner_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    owner = relationship("User", back_populates="owner_dashboard")
    shared_user = relationship("UserDashboards", back_populates="dashboard", cascade="all, delete-orphan")
    note = relationship("Note", back_populates="dashboard", cascade="all, delete-orphan")
    
class Note(Base):
    __tablename__ = 'notes'
    
    id = Column(Integer, primary_key=True)
    title = Column(String)
    content = Column(String)
    dashboard_id = Column(Integer, ForeignKey('dashboards.id'), nullable=False)
    
    dashboard = relationship("Dashboard", back_populates="note")    

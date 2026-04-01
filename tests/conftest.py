"""Pytest fixtures for testing."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from main import app
from db import Base
from db_session import get_db
from repositories.users import hash_password
from auth import create_token


SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def db_session():
    """Create a test database session."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db_session):
    """Create test client."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def test_user(db_session):
    """Create a test user."""
    from db import User
    
    user = User(
        name="testuser",
        password=hash_password("testpass123"),
        is_admin=False
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_admin(db_session):
    """Create a test admin user."""
    from db import User
    
    admin = User(
        name="admin",
        password=hash_password("adminpass123"),
        is_admin=True
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    return admin


@pytest.fixture
def test_dashboard(db_session, test_user):
    """Create a test dashboard."""
    from db import Dashboard
    
    dashboard = Dashboard(
        title="Test Dashboard",
        owner_id=test_user.id
    )
    db_session.add(dashboard)
    db_session.commit()
    db_session.refresh(dashboard)
    return dashboard


@pytest.fixture
def auth_headers(test_user):
    """Get authentication headers for test user."""
    token = create_token(test_user.id)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_auth_headers(test_admin):
    """Get authentication headers for admin user."""
    token = create_token(test_admin.id)
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def test_note(db_session, test_dashboard):
    """Create a test note."""
    from db import Note
    
    note = Note(
        title="Test Note",
        content="Test content",
        dashboard_id=test_dashboard.id
    )
    db_session.add(note)
    db_session.commit()
    db_session.refresh(note)
    return note
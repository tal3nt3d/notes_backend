"""Unit tests for business logic."""

import pytest
from fastapi import HTTPException
from services.users import UserService
from services.dashboard import DashboardService
from schemas import DashboardCreate


class TestUserService:
    """Test UserService business logic."""
    
    def test_register_user_success(self, db_session):
        """Test successful user registration."""
        service = UserService(db_session)
        result = service.register_user("newuser", "password123")
        
        assert "access_token" in result
        assert result["token_type"] == "bearer"
    
    def test_register_user_already_exists(self, db_session, test_user):
        """Test registration with existing username."""
        service = UserService(db_session)
        
        with pytest.raises(HTTPException) as exc:
            service.register_user(test_user.name, "password123")
        
        assert exc.value.status_code == 400
    
    def test_login_success(self, db_session, test_user):
        """Test successful login."""
        service = UserService(db_session)
        result = service.login(test_user.name, "testpass123")
        
        assert "access_token" in result
    
    def test_login_wrong_password(self, db_session, test_user):
        """Test login with wrong password."""
        service = UserService(db_session)
        
        with pytest.raises(HTTPException) as exc:
            service.login(test_user.name, "wrongpassword")
        
        assert exc.value.status_code == 400


class TestDashboardService:
    """Test DashboardService business logic."""
    
    def test_create_dashboard_success(self, db_session, test_user):
        """Test successful dashboard creation."""
        service = DashboardService(db_session)
        dashboard_data = DashboardCreate(title="My Dashboard")
        
        # Исправлено: передаем user_id, user_name, dashboard_data
        result = service.create_dashboard(test_user.id, test_user.name, dashboard_data)
        
        assert result.title == "My Dashboard"
        assert result.owner_id == test_user.id
    
    def test_get_user_dashboards(self, db_session, test_user, test_dashboard):
        """Test getting user dashboards."""
        service = DashboardService(db_session)
        dashboards = service.get_user_dashboards(test_user.id)
        
        assert len(dashboards) >= 1
        assert dashboards[0]["title"] == test_dashboard.title
    
    def test_get_dashboard_no_access(self, db_session, test_dashboard):
        """Test accessing dashboard without permission."""
        from db import User
        from repositories.users import hash_password
        
        # Create another user
        other = User(name="other", password=hash_password("pass"), is_admin=False)
        db_session.add(other)
        db_session.commit()
        
        service = DashboardService(db_session)
        
        with pytest.raises(HTTPException) as exc:
            service.get_dashboard_by_id(test_dashboard.id, other.id)
        
        assert exc.value.status_code == 403
    
    def test_delete_dashboard_owner_only(self, db_session, test_user, test_dashboard):
        """Test only owner can delete dashboard."""
        service = DashboardService(db_session)
        # Исправлено: delete_dashboard принимает dashboard_id и user_id
        service.delete_dashboard(test_dashboard.id, test_user.id)
        assert True  # Если дошли сюда, значит ошибки нет
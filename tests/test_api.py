"""Integration tests for API endpoints."""

import pytest


class TestAuthEndpoints:
    """Test authentication endpoints."""
    
    def test_register_success(self, client):
        """Test successful registration."""
        response = client.post(
            "/users/register",
            json={"name": "newuser", "password": "pass123"}
        )
        
        assert response.status_code == 200
        assert "access_token" in response.json()
    
    def test_login_success(self, client, test_user):
        """Test successful login."""
        response = client.post(
            "/users/login",
            json={"name": test_user.name, "password": "testpass123"}
        )
        
        assert response.status_code == 200
        assert "access_token" in response.json()
    
    def test_protected_endpoint_without_auth(self, client):
        """Test protected endpoint without token."""
        response = client.get("/dashboards/")
        # API возвращает 403, когда нет токена (через get_current_user)
        assert response.status_code == 403
    
    def test_protected_endpoint_with_auth(self, client, auth_headers):
        """Test protected endpoint with token."""
        response = client.get("/dashboards/", headers=auth_headers)
        assert response.status_code == 200


class TestDashboardEndpoints:
    """Test dashboard API endpoints."""
    
    def test_create_dashboard(self, client, auth_headers):
        """Test creating a dashboard."""
        response = client.post(
            "/dashboards/",
            json={"title": "New Dashboard"},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "New Dashboard"
        assert data["owner_id"] is not None
    
    def test_get_dashboards(self, client, auth_headers, test_dashboard):
        """Test getting dashboards."""
        response = client.get("/dashboards/", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
    
    def test_get_single_dashboard(self, client, auth_headers, test_dashboard):
        """Test getting specific dashboard."""
        response = client.get(f"/dashboards/{test_dashboard.id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_dashboard.id
    
    def test_update_dashboard(self, client, auth_headers, test_dashboard):
        """Test updating dashboard."""
        response = client.put(
            f"/dashboards/{test_dashboard.id}",
            json={"title": "Updated Title"},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        assert response.json()["title"] == "Updated Title"
    
    def test_delete_dashboard(self, client, auth_headers, test_dashboard):
        """Test deleting dashboard."""
        response = client.delete(
            f"/dashboards/{test_dashboard.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 204


class TestNoteEndpoints:
    """Test note API endpoints."""
    
    def test_create_note(self, client, auth_headers, test_dashboard):
        """Test creating a note."""
        response = client.post(
            "/notes/",
            json={
                "title": "Test Note",
                "content": "Test Content",
                "dashboard_id": test_dashboard.id
            },
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Test Note"
    
    def test_get_dashboard_notes(self, client, auth_headers, test_dashboard, test_note):
        """Test getting notes from dashboard."""
        response = client.get(
            f"/notes/dashboard/{test_dashboard.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestHealthEndpoint:
    """Test health check."""
    
    def test_health(self, client):
        """Test health endpoint."""
        response = client.get("/health")
        
        assert response.status_code == 200
        assert response.json() == {"status": "OK"}
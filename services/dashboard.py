"""Dashboard services."""

from typing import List, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from repositories.dashboard import DashboardRepository, ShareRepository
from repositories.users import UserRepository
from schemas import DashboardCreate, DashboardResponse
from services.events import EventService
from kafka_service.event_types import EventType
from fastapi import Request

class DashboardService:
    def __init__(self, db: Session, request: Request = None):
        self.db = db
        self.request = request
        self.dashboard_repo = DashboardRepository(db)
        self.share_repo = ShareRepository(db)
        self.user_repo = UserRepository(db)
    
    def create_dashboard(self, user_id: int, user_name: str, dashboard_data: DashboardCreate) -> DashboardResponse:
        dashboard = self.dashboard_repo.create_dashboard(title=dashboard_data.title, owner_id=user_id)
        EventService.log_event_sync(
            event_type=EventType.DASHBOARD_CREATED,
            user_id=user_id,
            user_name=user_name,
            data={"dashboard_id": dashboard.id, "title": dashboard.title},
            request=self.request
        )
        return DashboardResponse.from_orm(dashboard)
    
    def get_user_dashboards(self, user_id: int) -> List[Dict[str, Any]]:
        dashboards = self.dashboard_repo.get_user_dashboards(user_id)
        result = []
        for dashboard in dashboards:
            result.append({
                "id": dashboard.id,
                "title": dashboard.title,
                "owner_id": dashboard.owner_id,
                "is_owner": dashboard.owner_id == user_id,
                "notes_count": len(dashboard.note) if dashboard.note else 0
            })
        
        return result
    
    def get_dashboard_by_id(self, dashboard_id: int, user_id: int) -> Dict[str, Any]:
        if not self.dashboard_repo.check_access(dashboard_id, user_id, "read"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied to this dashboard")
        
        dashboard = self.dashboard_repo.get_dashboard_by_id(dashboard_id)
        if not dashboard:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dashboard not found")
        
        return {
            "id": dashboard.id,
            "title": dashboard.title,
            "owner_id": dashboard.owner_id,
            "is_owner": dashboard.owner_id == user_id,
            "notes": [
                {
                    "id": note.id,
                    "title": note.title,
                    "content": note.content
                }
                for note in dashboard.note
            ] if dashboard.note else []
        }
    
    def update_dashboard(self, dashboard_id: int, user_id: int, dashboard_data: DashboardCreate) -> DashboardResponse:
        if not self.dashboard_repo.check_access(dashboard_id, user_id, "write"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No write access to this dashboard")
        dashboard = self.dashboard_repo.update_dashboard(dashboard_id, dashboard_data.title)
        if not dashboard:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dashboard not found")
        
        return DashboardResponse.from_orm(dashboard)
    
    def delete_dashboard(self, dashboard_id: int, user_id: int) -> None:
        if not self.dashboard_repo.check_owner(dashboard_id, user_id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only owner can delete dashboard")
        
        if not self.dashboard_repo.delete_dashboard(dashboard_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dashboard not found")
    
    def share_dashboard(self, dashboard_id: int, owner_id: int, owner_name: str, user_name: str, permission: str) -> Dict[str, Any]:
        if not self.dashboard_repo.check_owner(dashboard_id, owner_id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only owner can share dashboard")
        
        user = self.user_repo.get_user_by_name(user_name)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User '{user_name}' not found")
        
        if user.id == owner_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot share dashboard with yourself")
        
        if permission not in ["read", "write"]:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Permission must be 'read' or 'write'")
        
        share = self.share_repo.share_dashboard(dashboard_id, user.id, permission)
        EventService.log_event_sync(
            event_type=EventType.DASHBOARD_SHARED,
            user_id=owner_id,
            user_name=owner_name,
            data={
                "dashboard_id": dashboard_id,
                "shared_with": user_name,
                "permission": permission
            },
            request=self.request
        )
        return {
            "dashboard_id": dashboard_id,
            "shared_with": user_name,
            "permission": share.permission
        }
    
    def revoke_access(self, dashboard_id: int, owner_id: int, user_name: str) -> Dict[str, Any]:
        if not self.dashboard_repo.check_owner(dashboard_id, owner_id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only owner can revoke access")
        
        user = self.user_repo.get_user_by_name(user_name)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User '{user_name}' not found")
        
        if not self.share_repo.revoke_access(dashboard_id, user.id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User does not have access to this dashboard")
        
        return {
            "dashboard_id": dashboard_id,
            "revoked_from": user_name,
            "message": "Access revoked successfully"
        }
    
    def get_dashboard_shares(self, dashboard_id: int, owner_id: int) -> List[Dict[str, Any]]:
        if not self.dashboard_repo.check_owner(dashboard_id, owner_id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only owner can view shares")
        
        shares = self.share_repo.get_dashboard_shares(dashboard_id)
        
        return [
            {
                "user_id": share.user_id,
                "user_name": share.user.name,
                "permission": share.permission
            }
            for share in shares
        ]
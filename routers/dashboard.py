"""Dashboard routes."""

from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from db_session import get_db
from auth import get_current_user
from db import User
from services.dashboard import DashboardService
from schemas import DashboardCreate, DashboardResponse, UserResponse

dashboard_router = APIRouter(prefix="/dashboards", tags=["Dashboards"])

@dashboard_router.post("/", response_model=DashboardResponse)
def create_dashboard(dashboard_data: DashboardCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = DashboardService(db)
    return service.create_dashboard(current_user.id, current_user.name, dashboard_data)


@dashboard_router.get("/")
def get_my_dashboards(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    service = DashboardService(db)
    return service.get_user_dashboards(current_user.id)


@dashboard_router.get("/{dashboard_id}")
def get_dashboard(dashboard_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> Dict[str, Any]:
    service = DashboardService(db)
    return service.get_dashboard_by_id(dashboard_id, current_user.id)


@dashboard_router.put("/{dashboard_id}", response_model=DashboardResponse)
def update_dashboard(dashboard_id: int, dashboard_data: DashboardCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = DashboardService(db)
    return service.update_dashboard(dashboard_id, current_user.id, dashboard_data)


@dashboard_router.delete("/{dashboard_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_dashboard(dashboard_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = DashboardService(db)
    service.delete_dashboard(dashboard_id, current_user.id)
    return None


@dashboard_router.post("/{dashboard_id}/share")
def share_dashboard(dashboard_id: int, user_name: str, permission: str = "read", current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> Dict[str, Any]:
    service = DashboardService(db)
    return service.share_dashboard(
        dashboard_id, current_user.id, user_name, permission
    )


@dashboard_router.delete("/{dashboard_id}/share")
def revoke_access(dashboard_id: int, user_name: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> Dict[str, Any]:
    service = DashboardService(db)
    return service.revoke_access(dashboard_id, current_user.id, user_name)


@dashboard_router.get("/{dashboard_id}/shares")
def get_shares(dashboard_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    service = DashboardService(db)
    return service.get_dashboard_shares(dashboard_id, current_user.id)
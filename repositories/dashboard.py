"""Dashboards repository."""

from sqlalchemy.orm import Session
from typing import List
from db import Dashboard, User, UserDashboards
from sqlalchemy import and_

class DashboardRepository:
    def __init__(self, db: Session):
        self.db = db
        
    def get_dashboard_by_id(self, dashboard_id: int) -> Dashboard:
        return self.db.query(Dashboard).filter(Dashboard.id == dashboard_id).first()
    
    def get_owner_dashboards(self, owner_id: int) -> List[Dashboard]:
        return self.db.query(Dashboard).filter(Dashboard.owner_id == owner_id).all()
    
    def get_shared_dashboards(self, owner_id: int) -> List[Dashboard]:
        return self.db.query(Dashboard).join(UserDashboards, Dashboard.id == UserDashboards.dashboard_id).filter(UserDashboards.user_id != owner_id).all()
    
    def get_user_dashboards(self, user_id: int) -> List[Dashboard]:
        owned_dashboard = self.get_owner_dashboards(user_id)
        shared_dashboard = self.get_shared_dashboards(user_id)
        return list(set(owned_dashboard + shared_dashboard))
    
    def create_dashboard(self, title: str, owner_id: int) -> Dashboard:
        dashboard = Dashboard(title=title, owner_id=owner_id)
        self.db.add(dashboard)
        self.db.commit()
        self.db.refresh(dashboard)
        return dashboard
    
    def update_dashboard(self, dashboard_id: int, title: str) -> Dashboard:
        dashboard = self.get_dashboard_by_id(dashboard_id)
        if dashboard:
            dashboard.title = title
            self.db.commit()
            self.db.refresh(dashboard)
        return dashboard
    
    def delete_dashboard(self, dashboard_id: int) -> bool:
        dashboard = self.get_dashboard_by_id(dashboard_id)
        if dashboard:
            self.db.delete(dashboard)
            self.db.commit()
            return True
        return False
    
    def check_owner(self, dashboard_id: int, user_id: int) -> bool:
        dashboard = self.get_dashboard_by_id(dashboard_id)
        if dashboard:
            return dashboard.owner_id == user_id
        return False
    
    def check_access(self, dashboard_id: int, user_id: int, permission: str = "read") -> bool:
        if self.check_owner(dashboard_id, user_id):
            return True
        share =  self.db.query(UserDashboards).filter(and_(UserDashboards.dashboard_id == dashboard_id, UserDashboards.user_id == user_id)).first()
        if not share:
            return False
        if permission == "read":
            return share.permission in ["read", "write"]
        elif permission == "write":
            return share.permission == "write"
        return False
    
class ShareRepository:
    def __init__(self, db: Session):
        self.db = db
        
    def share_dashboard(self, dashboard_id: int, user_id: int, permission: str = "read") -> UserDashboards:
        exist = self.db.query(UserDashboards).filter(and_(UserDashboards.dashboard_id == dashboard_id, UserDashboards.user_id == user_id)).first()
        if exist:
            exist.permission = permission
            self.db.commit()
            self.db.refresh(exist)
            return exist
        share = UserDashboards(dashboard_id=dashboard_id, user_id=user_id, permission=permission)
        self.db.add(share)
        self.db.commit()
        self.db.refresh(share)
        return share
    
    def revoke_access(self, dashboard_id: int, user_id: int) -> bool:
        share = self.db.query(UserDashboards).filter(and_(UserDashboards.dashboard_id == dashboard_id, UserDashboards.user_id == user_id)).first()
        if share:
            self.db.delete(share)
            self.db.commit()
            return True
        return False
    
    def get_dashboard_shares(self, dashboard_id: int) -> List[UserDashboards]:
        return self.db.query(UserDashboards).filter(UserDashboards.dashboard_id == dashboard_id).all()
    
    def get_user_share(self, dashboard_id: int, user_id: int) -> UserDashboards:
        return self.db.query(UserDashboards).filter(and_(UserDashboards.dashboard_id == dashboard_id, UserDashboards.user_id == user_id)).first()
    
    def get_shared_users(self, dashboard_id: int) -> List[User]:
        shares = self.get_dashboard_shares(dashboard_id)
        user_ids = [share.user_id for share in shares]
        return self.db.query(User).filter(User.id.in_(user_ids)).all()
"""Admin panel."""

from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request
from fastapi import FastAPI
from db import User, Dashboard, Note
from db_session import engine
from repositories.users import verify_password, hash_password
from sqlalchemy.orm import Session
from db_session import SessionLocal
import logging

logger = logging.getLogger(__name__)

class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        username = form.get("username")
        password = form.get("password")
        
        if not username or not password:
            return False
        
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.name == username).first()
            if user and user.is_admin and verify_password(password, user.password):
                request.session.update({"user_id": user.id, "is_admin": True})
                return True
        finally:
            db.close()
        
        return False
    
    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True
    
    async def authenticate(self, request: Request) -> bool:
        if "user_id" not in request.session or not request.session.get("is_admin"):
            return False
        
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.id == request.session["user_id"]).first()
            if user and user.is_admin:
                return True
        finally:
            db.close()
        
        return False


class UserAdmin(ModelView, model=User):
    name = "User"
    name_plural = "Users"
    icon = "fa-solid fa-user"
    
    column_list = [User.id, User.name, User.is_admin]
    column_searchable_list = [User.name]
    column_sortable_list = [User.id, User.name, User.is_admin]
    column_default_sort = [(User.id, True)]
    
    form_columns = [User.name, User.password, User.is_admin]
    form_extra_fields = []
    
    can_create = True
    can_edit = True
    can_delete = True
    can_view_details = True
    
    def on_model_change(self, data, model, is_created):
        if "password" in data and data["password"]:
            data["password"] = hash_password(data["password"])
        return data


class DashboardAdmin(ModelView, model=Dashboard):
    name = "Dashboard"
    name_plural = "Dashboards"
    icon = "fa-solid fa-chalkboard-user"
    
    column_list = [Dashboard.id, Dashboard.title, Dashboard.owner_id]
    column_searchable_list = [Dashboard.title]
    column_sortable_list = [Dashboard.id, Dashboard.title]
    
    can_create = True
    can_edit = True
    can_delete = True
    can_view_details = True


class NoteAdmin(ModelView, model=Note):
    name = "Note"
    name_plural = "Notes"
    icon = "fa-solid fa-note-sticky"
    
    column_list = [Note.id, Note.title, Note.dashboard_id]
    column_searchable_list = [Note.title, Note.content]
    column_sortable_list = [Note.id, Note.title]
    
    can_create = True
    can_edit = True
    can_delete = True
    can_view_details = True


def setup_admin(app: FastAPI) -> Admin:
    admin = Admin(
        app,
        engine,
        title="Notes App Admin",
        base_url="/admin",
        authentication_backend=AdminAuth(secret_key="admin-secret-key-change-in-production"),
    )
    
    admin.add_view(UserAdmin)
    admin.add_view(DashboardAdmin)
    admin.add_view(NoteAdmin)
    
    return admin
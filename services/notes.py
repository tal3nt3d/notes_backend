"""Notes service."""

from typing import List, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from repositories.notes import NoteRepository
from repositories.dashboard import DashboardRepository
from schemas import NoteCreate, NoteResponse


class NoteService:
    def __init__(self, db: Session):
        self.db = db
        self.note_repo = NoteRepository(db)
        self.dashboard_repo = DashboardRepository(db)
    
    def create_note(self, user_id: int, note_data: NoteCreate) -> NoteResponse:
        if not self.dashboard_repo.check_access(note_data.dashboard_id, user_id, "write"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No write access to this dashboard")
        
        dashboard = self.dashboard_repo.get_dashboard_by_id(note_data.dashboard_id)
        if not dashboard:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dashboard not found")
        
        note = self.note_repo.create_note(title=note_data.title, content=note_data.content, dashboard_id=note_data.dashboard_id)
        
        return NoteResponse.from_orm(note)
    
    def get_dashboard_notes(self, dashboard_id: int, user_id: int) -> List[Dict[str, Any]]:
        if not self.dashboard_repo.check_access(dashboard_id, user_id, "read"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied to this dashboard")
        
        dashboard = self.dashboard_repo.get_dashboard_by_id(dashboard_id)
        if not dashboard:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dashboard not found")
        
        notes = self.note_repo.get_dashboard_notes(dashboard_id)
        
        return [
            {
                "id": note.id,
                "title": note.title,
                "content": note.content,
                "dashboard_id": note.dashboard_id,
            }
            for note in notes
        ]
    
    def get_note_by_id(self, note_id: int, user_id: int) -> Dict[str, Any]:
        note = self.note_repo.get_note_by_id(note_id)
        if not note:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
        
        if not self.dashboard_repo.check_access(note.dashboard_id, user_id, "read"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied to this note")
        
        return {
            "id": note.id,
            "title": note.title,
            "content": note.content,
            "dashboard_id": note.dashboard_id,
            "dashboard_title": note.dashboard.title
        }
    
    def update_note(self, note_id: int, user_id: int, note_data: NoteCreate) -> NoteResponse:
        note = self.note_repo.get_note_by_id(note_id)
        if not note:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
        
        if not self.dashboard_repo.check_access(note.dashboard_id, user_id, "write"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No write access to this note")
    
        updated_note = self.note_repo.update_note(note_id=note_id, title=note_data.title, content=note_data.content)
        
        if not updated_note:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Note not found"
            )
        
        return NoteResponse.from_orm(updated_note)
    
    def delete_note(self, note_id: int, user_id: int) -> None:
        note = self.note_repo.get_note_by_id(note_id)
        if not note:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
        
        if not self.dashboard_repo.check_access(note.dashboard_id, user_id, "write"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No write access to delete this note")
        
        if not self.note_repo.delete_note(note_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    
    def move_note(self, note_id: int, target_dashboard_id: int, user_id: int) -> Dict[str, Any]:
        note = self.note_repo.get_note_by_id(note_id)
        if not note:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
        
        if not self.dashboard_repo.check_access(note.dashboard_id, user_id, "write"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No write access to source dashboard")
        
        if not self.dashboard_repo.check_access(target_dashboard_id, user_id, "write"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No write access to target dashboard")
        
        target_dashboard = self.dashboard_repo.get_dashboard_by_id(target_dashboard_id)
        if not target_dashboard:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target dashboard not found")
        
        note.dashboard_id = target_dashboard_id
        self.db.commit()
        self.db.refresh(note)
        
        return {
            "id": note.id,
            "title": note.title,
            "old_dashboard_id": note.dashboard_id,
            "new_dashboard_id": target_dashboard_id,
            "message": "Note moved successfully"
        }
    
    def search_notes(self, user_id: int, query: str, dashboard_id: int = None) -> List[Dict[str, Any]]:
        dashboards = self.dashboard_repo.get_user_dashboards(user_id)
        
        if dashboard_id:
            dashboards = [d for d in dashboards if d.id == dashboard_id]
            if not dashboards:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dashboard not found or access denied")
        
        results = []
        for dashboard in dashboards:
            notes = self.note_repo.get_dashboard_notes(dashboard.id)
            for note in notes:
                if (query.lower() in note.title.lower() or 
                    query.lower() in note.content.lower()):
                    results.append({
                        "id": note.id,
                        "title": note.title,
                        "content": note.content[:50] + "..." if len(note.content) > 50 else note.content,
                        "dashboard_id": dashboard.id,
                        "dashboard_title": dashboard.title
                    })
        
        return results
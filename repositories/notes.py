"""Notes repository."""

from sqlalchemy.orm import Session
from sqlalchemy import and_
from db import Note, Dashboard
from typing import List

class NoteRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_note_by_id(self, note_id: int) -> Note:
        return self.db.query(Note).filter(Note.id == note_id).first()
    
    def get_dashboard_notes(self, dashboard_id: int) -> List[Note]:
        return self.db.query(Note).filter(Note.dashboard_id == dashboard_id).all()
    
    def create_note(self, title: str, content: str, dashboard_id: int) -> Note:
        note = Note(title=title, content=content, dashboard_id=dashboard_id)
        self.db.add(note)
        self.db.commit()
        self.db.refresh(note)
        return note
    
    def update_note(self, title: str, content: str, note_id: int) -> Note:
        note = self.get_note_by_id(note_id)
        if note:
            note.title = title
            note.content = content
            self.db.commit()
            self.db.refresh(note)
        return note
    
    def delete_note(self, note_id: int) -> bool:
        note = self.get_note_by_id(note_id)
        if note:
            self.db.delete(note)
            self.db.commit()
            return True
        return False
    
    def get_dashboard_by_note(self, note_id: int, dashboard_id: int) -> Dashboard:
        note = self.get_note_by_id(note_id)
        if note:
            return note.dashboard
        return None
    
    def check_note_in_dashboard(self, note_id: int, dashboard_id: int) -> bool:
        note = self.get_note_by_id(note_id)
        if note:
            return note.dashboard_id == dashboard_id
        return False
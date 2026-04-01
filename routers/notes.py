"""Note routes."""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from db_session import get_db
from auth import get_current_user
from db import User
from services.notes import NoteService
from schemas import NoteCreate, NoteResponse


notes_router = APIRouter(prefix="/notes", tags=["Notes"])


@notes_router.post("/", response_model=NoteResponse)
def create_note(note_data: NoteCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = NoteService(db)
    return service.create_note(current_user.id, note_data)

@notes_router.get("/dashboard/{dashboard_id}")
def get_dashboard_notes(dashboard_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    service = NoteService(db)
    return service.get_dashboard_notes(dashboard_id, current_user.id)


@notes_router.get("/search")
def search_notes(q: str = Query(..., min_length=1, description="Search query"), dashboard_id: Optional[int] = Query(None, description="Filter by dashboard ID"), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    service = NoteService(db)
    return service.search_notes(current_user.id, q, dashboard_id)


@notes_router.get("/{note_id}")
def get_note(note_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> Dict[str, Any]:
    service = NoteService(db)
    return service.get_note_by_id(note_id, current_user.id)


@notes_router.put("/{note_id}", response_model=NoteResponse)
def update_note(note_id: int, note_data: NoteCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = NoteService(db)
    return service.update_note(note_id, current_user.id, note_data)


@notes_router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = NoteService(db)
    service.delete_note(note_id, current_user.id)
    return None


@notes_router.post("/{note_id}/move")
def move_note(note_id: int, target_dashboard_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> Dict[str, Any]:
    service = NoteService(db)
    return service.move_note(note_id, target_dashboard_id, current_user.id)
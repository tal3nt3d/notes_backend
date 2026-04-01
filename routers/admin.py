"""Admin routers."""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pymongo import MongoClient
from datetime import datetime, timedelta
from db_session import get_db
from auth import get_current_user
from db import User
from repositories.users import UserRepository
from config import settings
from schemas import UserResponse

router = APIRouter(prefix="/admin", tags=["admin"])

def check_admin(current_user: User) -> None:
    if not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")

@router.get("/users", response_model=List[UserResponse])
def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_admin(current_user)
    
    query = db.query(User)
    if search:
        query = query.filter(User.name.contains(search))
    
    users = query.offset(skip).limit(limit).all()
    return users


@router.get("/users/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user by ID (admin only)."""
    check_admin(current_user)
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete user (admin only)."""
    check_admin(current_user)
    
    # Cannot delete yourself
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete yourself"
        )
    
    user_repo = UserRepository(db)
    if not user_repo.delete(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {"message": f"User {user_id} deleted successfully"}


@router.put("/users/{user_id}/make-admin")
def make_admin(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Make user admin (admin only)."""
    check_admin(current_user)
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.is_admin = True
    db.commit()
    
    return {"message": f"User {user.name} is now admin"}


@router.put("/users/{user_id}/remove-admin")
def remove_admin(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove admin role from user (admin only)."""
    check_admin(current_user)
    
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot remove admin role from yourself"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.is_admin = False
    db.commit()
    
    return {"message": f"Admin role removed from user {user.name}"}

def get_mongo_client():
    """Get MongoDB client."""
    return MongoClient(settings.mongodb_url)


@router.get("/events")
def get_events(
    limit: int = Query(50, ge=1, le=500),
    skip: int = Query(0, ge=0),
    event_type: Optional[str] = None,
    user_id: Optional[int] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Get events from MongoDB (admin only)."""
    check_admin(current_user)
    
    client = get_mongo_client()
    db = client[settings.MONGODB_DB]
    collection = db["events"]
    
    query = {}
    
    if event_type:
        query["event_type"] = event_type
    
    if user_id:
        query["user_id"] = user_id
    
    if from_date:
        query["timestamp"] = {"$gte": from_date}
    
    if to_date:
        if "timestamp" in query:
            query["timestamp"]["$lte"] = to_date
        else:
            query["timestamp"] = {"$lte": to_date}
    
    events = list(collection.find(query).sort("timestamp", -1).skip(skip).limit(limit))
    
    for event in events:
        event["_id"] = str(event["_id"])
        if isinstance(event.get("timestamp"), datetime):
            event["timestamp"] = event["timestamp"].isoformat()
    
    total = collection.count_documents(query)
    
    client.close()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "events": events
    }


@router.get("/events/stats")
def get_events_stats(
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Get events statistics (admin only)."""
    check_admin(current_user)
    
    client = get_mongo_client()
    db = client[settings.MONGODB_DB]
    collection = db["events"]
    
    total = collection.count_documents({})
    
    pipeline_by_type = [
        {"$group": {"_id": "$event_type", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    by_type = list(collection.aggregate(pipeline_by_type))
    
    pipeline_by_user = [
        {"$group": {"_id": "$user_name", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]
    by_user = list(collection.aggregate(pipeline_by_user))
    
    last_24h = datetime.utcnow() - timedelta(hours=24)
    last_24h_count = collection.count_documents({
        "timestamp": {"$gte": last_24h.isoformat()}
    })
    
    client.close()
    
    return {
        "total_events": total,
        "last_24h_events": last_24h_count,
        "by_event_type": by_type,
        "top_users": by_user
    }


@router.get("/events/types")
def get_event_types(
    current_user: User = Depends(get_current_user)
) -> List[str]:
    """Get all event types (admin only)."""
    check_admin(current_user)
    
    client = get_mongo_client()
    db = client[settings.MONGODB_DB]
    collection = db["events"]
    
    event_types = collection.distinct("event_type")
    
    client.close()
    
    return sorted(event_types)


@router.delete("/events/cleanup")
def cleanup_events(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Delete events older than specified days (admin only)."""
    check_admin(current_user)
    
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    client = get_mongo_client()
    db = client[settings.MONGODB_DB]
    collection = db["events"]
    
    result = collection.delete_many({
        "timestamp": {"$lt": cutoff_date.isoformat()}
    })
    
    client.close()
    
    return {
        "deleted_count": result.deleted_count,
        "message": f"Deleted {result.deleted_count} events older than {days} days"
    }
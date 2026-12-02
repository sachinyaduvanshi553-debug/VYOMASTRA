"""Mission Management Service."""
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.mission import Mission
from app.schemas.mission import MissionCreate, MissionUpdate


def list_missions(db: Session) -> List[Mission]:
    return db.query(Mission).order_by(Mission.created_at.desc()).all()


def get_mission(db: Session, mission_id: str) -> Optional[Mission]:
    return db.query(Mission).filter(Mission.id == mission_id).first()


def get_mission_by_identifier(db: Session, mission_identifier: str) -> Optional[Mission]:
    return db.query(Mission).filter(Mission.mission_identifier == mission_identifier).first()


def create_mission(db: Session, payload: MissionCreate) -> Mission:
    mission = Mission(**payload.model_dump())
    db.add(mission)
    db.commit()
    db.refresh(mission)
    return mission


def update_mission(db: Session, mission: Mission, payload: MissionUpdate) -> Mission:
    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(mission, key, value)
    db.commit()
    db.refresh(mission)
    return mission


def delete_mission(db: Session, mission: Mission) -> None:
    db.delete(mission)
    db.commit()

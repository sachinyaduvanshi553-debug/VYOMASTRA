"""Mission management API endpoints."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.mission import MissionCreate, MissionUpdate, MissionResponse
from services.mission_service import service as mission_service

router = APIRouter(prefix="/missions", tags=["Missions"])


@router.get("", response_model=List[MissionResponse], summary="List all missions")
def list_missions(db: Session = Depends(get_db)) -> List[MissionResponse]:
    return mission_service.list_missions(db)


@router.post("", response_model=MissionResponse, status_code=status.HTTP_201_CREATED, summary="Create a mission configuration")
def create_mission(payload: MissionCreate, db: Session = Depends(get_db)) -> MissionResponse:
    existing = mission_service.get_mission_by_identifier(db, payload.mission_identifier)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Mission identifier '{payload.mission_identifier}' already exists.",
        )
    return mission_service.create_mission(db, payload)


@router.get("/{mission_id}", response_model=MissionResponse, summary="Get a mission by ID")
def get_mission(mission_id: str, db: Session = Depends(get_db)) -> MissionResponse:
    mission = mission_service.get_mission(db, mission_id)
    if not mission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mission not found.")
    return mission


@router.put("/{mission_id}", response_model=MissionResponse, summary="Update a mission configuration")
def update_mission(mission_id: str, payload: MissionUpdate, db: Session = Depends(get_db)) -> MissionResponse:
    mission = mission_service.get_mission(db, mission_id)
    if not mission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mission not found.")
    return mission_service.update_mission(db, mission, payload)


@router.delete("/{mission_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a mission")
def delete_mission(mission_id: str, db: Session = Depends(get_db)) -> None:
    mission = mission_service.get_mission(db, mission_id)
    if not mission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mission not found.")
    mission_service.delete_mission(db, mission)

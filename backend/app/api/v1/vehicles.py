"""Vehicle and propulsion API endpoints."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.vehicle import Vehicle
from app.schemas.vehicle import VehicleCreate, VehicleResponse
from services.vehicle_service import service as vehicle_service

router = APIRouter(prefix="/vehicles", tags=["Vehicles"])


@router.get("", response_model=List[VehicleResponse], summary="List launch vehicles and educational presets")
def list_vehicles(db: Session = Depends(get_db)) -> List[VehicleResponse]:
    return vehicle_service.list_vehicles(db)


@router.post("", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED, summary="Create a custom educational vehicle")
def create_vehicle(payload: VehicleCreate, db: Session = Depends(get_db)) -> VehicleResponse:
    existing = db.query(Vehicle).filter(Vehicle.name == payload.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Vehicle '{payload.name}' already exists.",
        )
    return vehicle_service.create_vehicle(db, payload)


@router.get("/{vehicle_id}", response_model=VehicleResponse, summary="Get vehicle details by ID")
def get_vehicle(vehicle_id: str, db: Session = Depends(get_db)) -> VehicleResponse:
    vehicle = vehicle_service.get_vehicle(db, vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found.")
    return vehicle

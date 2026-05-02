from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from database import get_connection
from queries.patient_queries import get_all_patients, insert_patient

router = APIRouter(tags=["Patients"])


class PatientCreate(BaseModel):
    name: str
    blood_grp_needed: Optional[str] = None
    resource_needed: str          # ENUM: blood / platelets / plasma / bone_marrow
    hla_type_needed: Optional[str] = None
    city: str
    phone: str
    urgency: str = "moderate"     # ENUM: critical / moderate / low


@router.get("/patients")
def list_patients():
    """GET /patients — return all patients."""
    conn = get_connection()
    if not conn:
        raise HTTPException(503, "Database connection failed")
    try:
        return get_all_patients(conn)
    except Exception as e:
        raise HTTPException(400, str(e))
    finally:
        conn.close()


@router.post("/patient")
def add_patient(body: PatientCreate):
    """POST /patient — register a new patient."""
    conn = get_connection()
    if not conn:
        raise HTTPException(503, "Database connection failed")
    try:
        pid = insert_patient(
            conn,
            name=body.name,
            blood_grp_needed=body.blood_grp_needed or "",
            resource_needed=body.resource_needed,
            hla_type_needed=body.hla_type_needed or "",
            city=body.city,
            phone=body.phone,
            urgency=body.urgency,
        )
        return {"message": "Patient registered", "patient_id": pid}
    except Exception as e:
        raise HTTPException(400, str(e))
    finally:
        conn.close()

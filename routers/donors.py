from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from database import get_connection
from queries.donor_queries import get_all_donors, get_donor_by_id, insert_donor

router = APIRouter(tags=["Donors"])


class DonorCreate(BaseModel):
    name: str
    blood_group: str
    hla_type: Optional[str] = None
    city: str
    contact: str
    resource_types: List[str]   # e.g. ["blood", "bone_marrow"]


@router.get("/donors")
def list_donors():
    """GET /donors — return all donors with their resource types."""
    conn = get_connection()
    if not conn:
        raise HTTPException(503, "Database connection failed")
    try:
        return get_all_donors(conn)
    except Exception as e:
        raise HTTPException(400, str(e))
    finally:
        conn.close()


@router.post("/donor")
def register_donor(body: DonorCreate):
    """POST /donor — register a new donor."""
    conn = get_connection()
    if not conn:
        raise HTTPException(503, "Database connection failed")
    try:
        donor_id = insert_donor(
            conn,
            name=body.name,
            blood_group=body.blood_group,
            hla_type=body.hla_type or "",
            city=body.city,
            phone=body.contact,
            resource_types=body.resource_types,
        )
        return {"message": "Donor registered successfully", "donor_id": donor_id}
    except Exception as e:
        raise HTTPException(400, str(e))
    finally:
        conn.close()

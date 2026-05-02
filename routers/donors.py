from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from database import get_connection
from queries.donor_queries import create_donor, search_donors

router = APIRouter(
    prefix="/donors",
    tags=["donors"],
    responses={404: {"description": "Not found"}},
)

class DonorCreate(BaseModel):
    name: str
    blood_group: str
    city: str
    contact: str
    resource_type: str

@router.post("/")
def register_donor(donor: DonorCreate):
    conn = get_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")
    
    try:
        # Note: We store resource_type if needed, but the current schema 
        # stores phone in the `phone` column.
        donor_id = create_donor(
            conn=conn,
            name=donor.name,
            blood_group=donor.blood_group,
            city=donor.city,
            phone=donor.contact
        )
        return {"message": "Donor successfully registered", "donor_id": donor_id}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()

@router.get("/search/blood")
def search_blood_donors(blood_group: str, city: Optional[str] = None):
    conn = get_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")
    
    try:
        results = search_donors(conn, blood_group=blood_group, city=city)
        return results
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()

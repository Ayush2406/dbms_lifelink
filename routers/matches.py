from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from database import get_connection
from queries.match_queries import find_matches, get_all_matches, insert_match_record

router = APIRouter(tags=["Matches"])


class MatchCreate(BaseModel):
    patient_id: int
    donor_id: int
    resource_type: str


@router.get("/match")
def search_matches(city: str, resource_type: str,
                   blood_group: Optional[str] = None,
                   hla_type: Optional[str] = None):
    """
    GET /match — return matching available donors.
    Matching rules:
      blood/platelets → blood group must match
      plasma          → no blood group filter
      bone_marrow     → HLA type must match
    """
    conn = get_connection()
    if not conn:
        raise HTTPException(503, "Database connection failed")
    try:
        return find_matches(conn, city=city, resource_type=resource_type,
                            blood_group=blood_group, hla_type=hla_type)
    except Exception as e:
        raise HTTPException(400, str(e))
    finally:
        conn.close()


@router.get("/matches")
def list_matches():
    """GET /matches — list all match records."""
    conn = get_connection()
    if not conn:
        raise HTTPException(503, "Database connection failed")
    try:
        return get_all_matches(conn)
    except Exception as e:
        raise HTTPException(400, str(e))
    finally:
        conn.close()


@router.post("/match")
def create_match(body: MatchCreate):
    """
    POST /match — create a match record.
    The DB trigger will automatically set Patient.status = 'fulfilled'.
    """
    conn = get_connection()
    if not conn:
        raise HTTPException(503, "Database connection failed")
    try:
        mid = insert_match_record(conn, body.patient_id, body.donor_id, body.resource_type)
        return {"message": "Match created. Patient status updated via DB trigger.", "match_id": mid}
    except Exception as e:
        raise HTTPException(400, str(e))
    finally:
        conn.close()

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database import get_connection
from queries.record_queries import get_all_records, insert_record

router = APIRouter(tags=["Records"])


class RecordCreate(BaseModel):
    donor_id: int
    center_id: int
    resource_type: str
    donation_date: str   # YYYY-MM-DD


@router.get("/records")
def list_records():
    """GET /records — return all donation records."""
    conn = get_connection()
    if not conn:
        raise HTTPException(503, "Database connection failed")
    try:
        return get_all_records(conn)
    except Exception as e:
        raise HTTPException(400, str(e))
    finally:
        conn.close()


@router.post("/records")
def add_record(body: RecordCreate):
    """
    POST /records — log a donation.
    The DB trigger will automatically update Donor.last_donation_date.
    """
    conn = get_connection()
    if not conn:
        raise HTTPException(503, "Database connection failed")
    try:
        rid = insert_record(conn, body.donor_id, body.center_id,
                            body.resource_type, body.donation_date)
        return {"message": "Donation recorded. Donor last_donation_date updated via DB trigger.", "record_id": rid}
    except Exception as e:
        raise HTTPException(400, str(e))
    finally:
        conn.close()

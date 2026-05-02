from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database import get_connection
from queries.center_queries import get_all_centers, insert_center

router = APIRouter(tags=["Centers"])


class CenterCreate(BaseModel):
    name: str
    city: str
    phone: str
    center_type: str   # blood_bank / hospital


@router.get("/centers")
def list_centers():
    """GET /centers — return all donation centers."""
    conn = get_connection()
    if not conn:
        raise HTTPException(503, "Database connection failed")
    try:
        return get_all_centers(conn)
    except Exception as e:
        raise HTTPException(400, str(e))
    finally:
        conn.close()


@router.post("/centers")
def add_center(body: CenterCreate):
    conn = get_connection()
    if not conn:
        raise HTTPException(503, "Database connection failed")
    try:
        cid = insert_center(conn, body.name, body.city, body.phone, body.center_type)
        return {"message": "Center added", "center_id": cid}
    except Exception as e:
        raise HTTPException(400, str(e))
    finally:
        conn.close()

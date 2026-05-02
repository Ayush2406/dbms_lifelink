from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database import get_connection
from queries.inventory_queries import get_inventory, insert_inventory

router = APIRouter(tags=["Inventory"])


class InventoryCreate(BaseModel):
    center_id: int
    resource_type: str
    blood_group: str
    units_available: int


@router.get("/inventory")
def show_inventory():
    """GET /inventory — show available resources across all centers."""
    conn = get_connection()
    if not conn:
        raise HTTPException(503, "Database connection failed")
    try:
        return get_inventory(conn)
    except Exception as e:
        raise HTTPException(400, str(e))
    finally:
        conn.close()


@router.post("/inventory")
def add_inventory(body: InventoryCreate):
    conn = get_connection()
    if not conn:
        raise HTTPException(503, "Database connection failed")
    try:
        iid = insert_inventory(conn, body.center_id, body.resource_type,
                               body.blood_group, body.units_available)
        return {"message": "Inventory added", "inventory_id": iid}
    except Exception as e:
        raise HTTPException(400, str(e))
    finally:
        conn.close()

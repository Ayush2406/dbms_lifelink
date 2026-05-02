from fastapi import APIRouter, HTTPException
from database import get_connection
from queries.center_queries import get_all_centers

router = APIRouter(
    prefix="/centers",
    tags=["centers"],
    responses={404: {"description": "Not found"}},
)

@router.get("/")
def get_centers():
    conn = get_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")
    
    try:
        results = get_all_centers(conn)
        return results
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()

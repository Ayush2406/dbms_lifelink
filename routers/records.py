from fastapi import APIRouter

router = APIRouter(
    prefix="/records",
    tags=["records"],
    responses={404: {"description": "Not found"}},
)

@router.get("/")
async def get_records():
    return [{"message": "List of records"}]

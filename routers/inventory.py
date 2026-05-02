from fastapi import APIRouter

router = APIRouter(
    prefix="/inventory",
    tags=["inventory"],
    responses={404: {"description": "Not found"}},
)

@router.get("/")
async def get_inventory():
    return [{"message": "List of inventory"}]

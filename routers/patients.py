from fastapi import APIRouter

router = APIRouter(
    prefix="/patients",
    tags=["patients"],
    responses={404: {"description": "Not found"}},
)

@router.get("/")
async def get_patients():
    return [{"message": "List of patients"}]

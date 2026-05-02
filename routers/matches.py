from fastapi import APIRouter

router = APIRouter(
    prefix="/matches",
    tags=["matches"],
    responses={404: {"description": "Not found"}},
)

@router.get("/")
async def get_matches():
    return [{"message": "List of matches"}]

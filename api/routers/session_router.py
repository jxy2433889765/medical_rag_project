from fastapi import APIRouter
from api.services.session_service import session_service
from api.core.responses import ResponseModel

router = APIRouter(prefix="/api/v1/session", tags=["会话管理"])

@router.post("/create", response_model=ResponseModel[str])
async def create_session():
    sid = session_service.create_session()
    return ResponseModel(data=sid)

@router.get("/{session_id}", response_model=ResponseModel)
async def get_session(session_id: str):
    history = session_service.get_history(session_id)
    return ResponseModel(data={"history": history})

@router.delete("/{session_id}")
async def delete_session(session_id: str):
    session_service.delete_session(session_id)
    return ResponseModel(msg="Deleted")
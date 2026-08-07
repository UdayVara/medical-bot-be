from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.common.schemas.common_schema import ApiResponse
from src.middleware.auth_middleware import get_current_user
from src.modules.chat.Schemas.ChatSchema import AskPayload, ConversationSchema
from src.modules.chat.chat_service import AskService, create_conversation
from src.utils.db.get_db import get_db


chat_router = APIRouter()


@chat_router.post("/ask")
async def ask(
    body: AskPayload,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    print("User:", user)

    answer = await AskService(
        question=body.query,
        db=db,
        conversation_id=body.conversationId,
    )

    return {
        "result": answer
    }


@chat_router.post("/conversation", status_code=201,response_model=ApiResponse[ConversationSchema])
async def create_new_conversation(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    conversation = await create_conversation(
        user=user,
        db=db
    )

    return {
        "message": "Conversation created successfully",
        "data": conversation,
        "statusCode": 201
    }
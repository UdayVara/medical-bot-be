from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.common.schemas.common_schema import ApiResponse
from src.middleware.auth_middleware import get_current_user
from src.modules.chat.Schemas.ChatSchema import AskPayload, ConversationSchema
from src.modules.chat.chat_service import AskService, create_conversation,get_conversations
from src.utils.db.get_db import get_db


chat_router = APIRouter()

get_user = Depends(get_current_user)
get_db_session = Depends(get_db)

@chat_router.post("/ask", response_model=str)
async def ask(
    body: AskPayload,
    user: dict = get_user,
    db: Session = get_db_session
):
    print("User:", user)

    answer = await AskService(
        question=body.query,
        db=db,
        conversation_id=body.conversationId,
    )

    return answer


@chat_router.post("/conversation", status_code=201,response_model=ApiResponse[ConversationSchema])
async def create_new_conversation(
    user: dict = get_user,
    db: Session = get_db_session    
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

@chat_router.get("/conversation", response_model=ApiResponse[list[ConversationSchema]])
async def get_conversations_controller(
    user: dict = get_user,
    db: Session = get_db_session
):
    conversations =  get_conversations(
        user=user,
        db=db
    )

    return {
        "message": "Conversations retrieved successfully",
        "data": conversations,
        "statusCode": 200
    }
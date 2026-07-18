from fastapi import APIRouter

from src.modules.chat.Schemas.ChatSchema import AskPayload
from src.modules.chat.chat_service import AskService

chat_router = APIRouter()


@chat_router.post("/ask")
async def ask(body: AskPayload):

    answer = await AskService(body.query)

    return {
        "result": answer
    }
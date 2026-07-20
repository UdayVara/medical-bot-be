from uuid import UUID

from fastapi import HTTPException
from langchain_core.messages import HumanMessage
from sqlalchemy.orm import Session

from src.models.conversation import Conversation
from src.modules.chat.workflow import chat_workflow


async def AskService(question: str):
    result = chat_workflow.invoke(
        {
            "messages": [
                HumanMessage(content=question)
            ]
        }
    )

    last_message = result["messages"][-1]

    return last_message.content


async def create_conversation(user: dict, db: Session):
    try:
        conversation = Conversation(
            title="New Conversation",
            user_id=UUID(user["id"]),
            is_public=False,
        )

        db.add(conversation)
        db.commit()
        db.refresh(conversation)

        return conversation

    except Exception as e:
        db.rollback()

        print("Create Conversation Error:", e)

        raise HTTPException(
            status_code=500,
            detail="Failed to create conversation"
        )
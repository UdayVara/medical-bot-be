from uuid import UUID

from fastapi import HTTPException
from langchain_core.messages import AIMessage, HumanMessage
from sqlalchemy.orm import Session

from src.models.conversation import Conversation
from src.models.messages import Message
from src.modules.chat.workflow import chat_workflow


def save_message(db: Session, conversation_id: UUID, role: str, content: str) -> Message:
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
    )
    db.add(message)
    return message


async def AskService(question: str, db: Session, conversation_id: UUID):
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    history_messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
        .all()
    )

    llm_messages = []
    for item in history_messages:
        if item.role == "user":
            llm_messages.append(HumanMessage(content=item.content))
        elif item.role == "assistant":
            llm_messages.append(AIMessage(content=item.content))

    llm_messages.append(HumanMessage(content=question))

    result = chat_workflow.invoke(
        {
            "messages": llm_messages
        }
    )

    last_message = result["messages"][-1]
    answer = last_message.content

    try:
        save_message(db, conversation.id, "user", question)
        save_message(db, conversation.id, "assistant", answer)
        db.commit()
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to save chat messages") from exc

    return answer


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

def get_conversations(user: dict, db: Session):
    try:
        conversations = db.query(Conversation).filter(Conversation.user_id == UUID(user["id"])).all()
        return conversations
    except Exception as e:
        print("Get Conversations Error:", e)
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve conversations"
        )
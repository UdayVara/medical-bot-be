from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AskPayload(BaseModel):
    query:str = Field(...,description="Query string of User to be asked to AI",min_length=2)
    conversationId:UUID = Field(...,description="Conversation ID to which the query belongs")

class AskResponse(BaseModel):
    result:str = Field(...,description="Result of AI")


class ConversationSchema(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    is_public: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


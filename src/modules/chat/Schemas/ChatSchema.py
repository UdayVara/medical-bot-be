from pydantic import BaseModel, Field


class AskPayload(BaseModel):
    query:str = Field(...,description="Query string of User to be asked to AI",min_length=2)


class AskResponse(BaseModel):
    result:str = Field(...,description="Result of AI")
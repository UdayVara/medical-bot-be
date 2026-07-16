

from fastapi import FastAPI

from src.modules.chat.chat_controller import chat_router
from src.modules.auth.auth_controller import auth_router

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}


app.include_router(auth_router)
app.include_router(chat_router)
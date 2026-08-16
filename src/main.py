from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.modules.chat.chat_controller import chat_router
from src.modules.auth.auth_controller import auth_router

app = FastAPI()

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Next.js local
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"Hello": "World"}

app.include_router(auth_router)
app.include_router(chat_router)
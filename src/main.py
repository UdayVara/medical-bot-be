

from fastapi import FastAPI

from src.modules.auth.auth_controller import auth_router

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}


app.include_router(auth_router)
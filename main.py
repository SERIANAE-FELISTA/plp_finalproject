from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from ai_utils import handle_message  # import our AI logic

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    income: float = None  # optional: user monthly income

@app.post("/chat")
async def chat_endpoint(req: ChatRequest):
    result = handle_message(req.income, req.message)
    return result

@app.get("/")
async def root():
    return {"message": "Chatbot backend is running."}

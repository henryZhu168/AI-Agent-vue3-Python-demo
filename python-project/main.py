from fastapi import FastAPI
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List

from functionTools.calculator import stream_generator

app = FastAPI(title="Agent 服务")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatReq(BaseModel):
    messages: List[dict]


@app.post("/api/chat-stream")
async def chat_stream(req: ChatReq):
    return EventSourceResponse(stream_generator(req.messages), sep="\n")


@app.get("/")
def root():
    return {"msg": "running"}
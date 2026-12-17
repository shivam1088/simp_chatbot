import logging
from fastapi import FastAPI, logger
from fastapi.middleware.cors import CORSMiddleware
from app.endpoints.chat_train_api import router as chat_train_api
from app.endpoints.chat_api import router as chat_api
from app.core import settings
from contextlib import asynccontextmanager


logging.basicConfig(
    level=logging.INFO,
    handlers=[logging.FileHandler("app.log")],  # ⭐ no stdout
)

app = FastAPI(
    title="ATS Chatbot API",
    version="1.0.0",
    docs_url="/model/api/docs",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_train_api, prefix="")
app.include_router(chat_api, prefix="")
# app.include_router(gateway_api)

@app.get("/health")
async def health():
    return {"status": "ok"}

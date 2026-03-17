from fastapi import FastAPI
from app.api.generate_kelompok import router as kelompok_router
from app.api.generate_penguji import router as penguji_router
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

# from app.api.health import router as health_router
# from app.api.db_test import router as db_test_router
# from app.api.chat import router as chat_router
# from app.api.agent_chat import router as agent_router
app = FastAPI(title="AI Agent API")

# app.include_router(health_router)
# app.include_router(db_test_router)
# app.include_router(chat_router)
# app.include_router(agent_router)
# app.include_router(kelompok_api.router)
app.include_router(kelompok_router)
app.include_router(penguji_router)
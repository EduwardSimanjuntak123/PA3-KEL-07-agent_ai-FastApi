from fastapi import APIRouter, Body
from app.agent.penguji_agent import PengujiAgent
import logging
import json

router = APIRouter()

# setup logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AI-PENGUJI")

@router.post("/generate-penguji")
def generate_penguji(data: dict = Body(default={})):

    # 🔹 LOG DATA MASUK
    logger.info("===== DATA MASUK DARI LARAVEL =====")
    logger.info(json.dumps(data, indent=4))
    logger.info("===================================")

    agent = PengujiAgent()

    hasil = agent.run(data)

    # 🔹 LOG HASIL AI
    logger.info("===== HASIL GENERATE PENGUJI =====")
    logger.info(json.dumps(hasil, indent=4))
    logger.info("===================================")

    return {
        "status": "success",
        "penguji": hasil
    }
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
import json
import logging
import asyncio
from sse_starlette.sse import EventSourceResponse

from scrapers import get_cricbuzz_commentary, get_fan_drama
from agents import run_multi_agent_pipeline
from db import save_generation_data
from pdf_generator import generate_script_pdf

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="The Scriptwriter's Revenge API")

# Allow CORS for Next.js frontend (which usually runs on localhost:3000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the actual origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class GenerateRequest(BaseModel):
    cricbuzz_url: str
    reddit_url: str = ""

class PdfRequest(BaseModel):
    script_content: str

import os
from dotenv import load_dotenv

load_dotenv()

@app.get("/api/health")
def health_check():
    return {"status": "ok"}

@app.post("/api/generate")
async def generate_script(req: GenerateRequest):
    """
    Endpoint to generate the leaked script.
    """
    # No need to initialize vertexai here anymore, agents.py handles the genai.Client

    try:
        raw_commentary = get_cricbuzz_commentary(req.cricbuzz_url)
        raw_drama = get_fan_drama(req.reddit_url)
        
        scout_out = ""
        analyst_out = ""
        scriptwriter_out = ""
        
        for agent, status, result in run_multi_agent_pipeline(raw_commentary, raw_drama):
            if agent == "scout" and result: scout_out = result
            if agent == "analyst" and result: analyst_out = result
            if agent == "scriptwriter" and result: scriptwriter_out = result
            
        save_id = save_generation_data(
            req.cricbuzz_url, raw_commentary, raw_drama, 
            scout_out, analyst_out, scriptwriter_out
        )
        
        return {
            "status": "success",
            "script": scriptwriter_out,
            "save_id": save_id
        }
        
    except Exception as e:
        logger.error(f"Generation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/download-pdf")
async def download_pdf(req: PdfRequest):
    """
    Generates and returns the PDF bytes.
    """
    try:
        pdf_bytes = generate_script_pdf(req.script_content)
        return Response(content=pdf_bytes, media_type="application/pdf")
    except Exception as e:
        logger.error(f"PDF generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

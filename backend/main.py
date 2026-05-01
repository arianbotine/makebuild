"""
MakeBuild API — FastAPI application entrypoint.
"""

from __future__ import annotations
import uuid

from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import io

from models.inputs import GenerationRequest
from models.outputs import GenerationResponse
from engine.floor_plan_engine import generate_plans, get_dxf_bytes

app = FastAPI(
    title="MakeBuild API",
    description="Gerador inteligente de plantas arquitetônicas residenciais",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "makebuild-api"}


@app.post("/plans/generate", response_model=GenerationResponse)
def generate(request: GenerationRequest) -> GenerationResponse:
    """
    Receive terrain + house requirements and return 3 floor plan variations
    (compact, standard, spacious) with PNG previews (base64) and metadata.
    """
    request_id = str(uuid.uuid4())
    try:
        return generate_plans(request, request_id)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/plans/{plan_id}/dxf")
def download_dxf(plan_id: str) -> StreamingResponse:
    """
    Download the DXF file for a previously generated floor plan.
    """
    dxf_bytes = get_dxf_bytes(plan_id)
    if dxf_bytes is None:
        raise HTTPException(
            status_code=404,
            detail=f"Plano '{plan_id}' não encontrado. Gere os planos novamente.",
        )
    return StreamingResponse(
        io.BytesIO(dxf_bytes),
        media_type="application/dxf",
        headers={"Content-Disposition": f"attachment; filename=planta_{plan_id[:8]}.dxf"},
    )

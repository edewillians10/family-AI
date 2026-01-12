import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.agents import OrchestratorAgent
from app.settings import Settings


settings = Settings()

if settings.log_path:
    logging.basicConfig(
        filename=settings.log_path,
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
else:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

app = FastAPI(title="Family AI RAG Backend")
orchestrator = OrchestratorAgent(settings)


class IngestRequest(BaseModel):
    paths: list[str] | None = Field(default=None, description="Absolute or relative paths under the documents root.")


class QueryRequest(BaseModel):
    question: str
    k: int = 4


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ingest")
def ingest(request: IngestRequest) -> dict:
    logging.info("Ingestion requested for %s", request.paths)
    result = orchestrator.ingest(request.paths)
    return result


@app.post("/query")
def query(request: QueryRequest) -> dict:
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    logging.info("Query received")
    return orchestrator.answer(request.question, request.k)

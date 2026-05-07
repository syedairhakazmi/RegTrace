import os, tempfile, json
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from pipeline.state import get_initial_state
from pipeline.graph import app as pipeline
from tools.pdf_parser import parse_pdf
from tools.rag_search import build_index

load_dotenv()

api = FastAPI(title="RegTrace API")
api.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# serve frontend static files
frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.isdir(frontend_dir):
    api.mount("/static", StaticFiles(directory=frontend_dir), name="static")

@api.get("/", response_class=HTMLResponse)
async def root():
    index = os.path.join(frontend_dir, "index.html")
    if os.path.isfile(index):
        return open(index, encoding="utf-8").read()
    return "<h1>RegTrace API running</h1><p>PUT your frontend in /frontend/index.html</p>"

@api.post("/analyze")
async def analyze(file: UploadFile = File(...), query: str = Form(default="Find all compliance obligations and check coverage gaps")):
    suffix = os.path.splitext(file.filename)[1] or ".pdf"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix, dir="./data") as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        chunks = parse_pdf(tmp_path)
        if chunks:
            build_index(chunks)
        state = get_initial_state(query)
        state["documents"] = chunks
        result = pipeline.invoke(state)
        gaps    = [r for r in result["coverage_results"] if r.get("coverage") == "Gap"]
        partial = [r for r in result["coverage_results"] if r.get("coverage") == "Partially Covered"]
        covered = [r for r in result["coverage_results"] if r.get("coverage") == "Fully Covered"]
        return {
            "success": True,
            "filename": file.filename,
            "stats": {
                "documents": len(result["documents"]),
                "obligations": len(result["obligations"]),
                "covered": len(covered),
                "partial": len(partial),
                "gaps": len(gaps),
            },
            "task_plan": result["task_plan"],
            "obligations": result["obligations"],
            "coverage_results": result["coverage_results"],
            "final_memo": result["final_memo"],
            "errors": result["errors"],
        }
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

@api.get("/health")
async def health():
    return {"status": "ok", "groq_key": bool(os.getenv("GROQ_API_KEY"))}

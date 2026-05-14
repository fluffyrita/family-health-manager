from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import CORS_ORIGINS, UPLOAD_DIR, FRONTEND_DIST
from app.database import Base, engine, SessionLocal
from app.routers.members import router as members_router
from app.routers.health_records import router as health_records_router, meta_router
from app.routers.ocr import router as ocr_router
from app.routers.lifestyle import router as lifestyle_router
from app.routers.chat import router as chat_router
from app.routers.medications import router as medications_router
from app.routers.medical_visits import router as visits_router
from app.routers.documents import router as documents_router
from app.routers.medical_plans import router as plans_router
from app.routers.member_metric_groups import router as metric_groups_router
from app.routers.export_pdf import router as export_pdf_router
from app.routers.imaging import router as imaging_router

# Ensure all models are imported so SQLAlchemy can resolve relationships
import app.models.imaging_report  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        from app.utils.seed_data import seed_database, seed_metric_groups
        seed_database(db)
        seed_metric_groups(db)
    finally:
        db.close()
    yield


app = FastAPI(title="Family Health Management", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(members_router)
app.include_router(health_records_router)
app.include_router(meta_router)
app.include_router(ocr_router)
app.include_router(lifestyle_router)
app.include_router(chat_router)
app.include_router(medications_router)
app.include_router(visits_router)
app.include_router(documents_router)
app.include_router(plans_router)
app.include_router(metric_groups_router)
app.include_router(export_pdf_router)
app.include_router(imaging_router)

app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


@app.get("/api/health")
def health_check():
    import socket
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    return {"status": "ok", "version": "1.0.0", "lan_ip": local_ip, "port": 8001}


if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="frontend-assets")

    @app.get("/{full_path:path}")
    async def serve_frontend(request: Request, full_path: str):
        file_path = FRONTEND_DIST / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(FRONTEND_DIST / "index.html")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import endpoints, admin_routes
from app.core.config import settings
from fastapi.staticfiles import StaticFiles
from app.utils.log_emitter import loguru_sink
from app.utils.logger import logger as loguru_logger
import os

app = FastAPI(title="zaiwenai-2api", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Loguru Sink
loguru_logger.add(loguru_sink, format="[{time:HH:mm:ss}] {level} - {message}", level="INFO")

app.include_router(endpoints.router)
app.include_router(admin_routes.router)

# Ensure static directory exists
os.makedirs("static", exist_ok=True)
app.mount("/dashboard", StaticFiles(directory="static", html=True), name="static")

@app.get("/")
async def root():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/dashboard")

@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.on_event("startup")
async def startup_event():
    from app.core.database import init_db
    from app.services.account_manager import account_manager
    await init_db()
    await account_manager.initialize()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=True)

from fastapi import FastAPI, Request, status, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
from pathlib import Path
from app.config import settings
from app.api.v1 import auth, sessions, dialogue, relationships, profile, mentors, world_state, regions, time, journal, insights, reasoning, synthesis, patterns, narrative, creations, legacy, lens, npcs, questlines, investigations, viewpoints, achievements, memories, time_of_day, npc_schedules, replayability

app = FastAPI(
    title="ARTH API",
    version="1.0.0",
    description="ARTH - A philosophical life simulation game API"
)

# CORS middleware - must be added before exception handlers
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Additional middleware to ensure CORS headers are always present on all responses
class CORSHeaderMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        origin = request.headers.get("origin")
        response = await call_next(request)
        
        # Always add CORS headers if origin is in allowed list
        if origin and origin in settings.cors_origins_list:
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Access-Control-Allow-Credentials"] = "true"
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH"
            response.headers["Access-Control-Allow-Headers"] = "*"
            response.headers["Access-Control-Expose-Headers"] = "*"
        
        return response

app.add_middleware(CORSHeaderMiddleware)

# Exception handlers to ensure CORS headers are always present
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions and ensure CORS headers are present"""
    response = JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )
    # Add CORS headers manually if needed
    origin = request.headers.get("origin")
    if origin and origin in settings.cors_origins_list:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH"
        response.headers["Access-Control-Allow-Headers"] = "*"
    return response

@app.exception_handler(StarletteHTTPException)
async def starlette_http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Handle Starlette HTTP exceptions and ensure CORS headers are present"""
    response = JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )
    # Add CORS headers manually if needed
    origin = request.headers.get("origin")
    if origin and origin in settings.cors_origins_list:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH"
        response.headers["Access-Control-Allow-Headers"] = "*"
    return response


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors and ensure CORS headers are present"""
    response = JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors()},
    )
    # Add CORS headers manually if needed
    origin = request.headers.get("origin")
    if origin and origin in settings.cors_origins_list:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
    return response


# Include routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(sessions.router, prefix="/api/v1")
app.include_router(dialogue.router, prefix="/api/v1")
app.include_router(relationships.router, prefix="/api/v1")
app.include_router(profile.router, prefix="/api/v1")
app.include_router(mentors.router, prefix="/api/v1")
app.include_router(world_state.router, prefix="/api/v1")
app.include_router(regions.router, prefix="/api/v1")
app.include_router(time.router, prefix="/api/v1")
app.include_router(journal.router, prefix="/api/v1")
app.include_router(insights.router, prefix="/api/v1")
app.include_router(reasoning.router, prefix="/api/v1")
app.include_router(synthesis.router, prefix="/api/v1")
app.include_router(patterns.router, prefix="/api/v1")
app.include_router(narrative.router, prefix="/api/v1")
app.include_router(creations.router, prefix="/api/v1")
app.include_router(legacy.router, prefix="/api/v1")
app.include_router(lens.router, prefix="/api/v1")
app.include_router(npcs.router, prefix="/api/v1")
app.include_router(questlines.router, prefix="/api/v1")
app.include_router(investigations.router, prefix="/api/v1")
app.include_router(viewpoints.router, prefix="/api/v1")
app.include_router(achievements.router, prefix="/api/v1")
app.include_router(memories.router, prefix="/api/v1")
app.include_router(time_of_day.router, prefix="/api/v1")
app.include_router(npc_schedules.router, prefix="/api/v1")
app.include_router(replayability.router, prefix="/api/v1")

# Mount static files for music storage
# Music files are organized by session_id: music_storage/{session_id}/{track_name}.wav
music_storage_path = Path("music_storage")
music_storage_path.mkdir(exist_ok=True)
app.mount("/api/v1/music", StaticFiles(directory=str(music_storage_path)), name="music")


@app.get("/")
async def root():
    return {"message": "ARTH API", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


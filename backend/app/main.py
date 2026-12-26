import os
import sys
from pathlib import Path
from app.db_init import initialize_database
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.upload import router as upload_router
from app.api.query import router as query_router
from app.api.documents import router as documents_router
from app.api.auth import router as auth_router


app = FastAPI(
    title="RAG System API",
    description="Multi-PDF Retrieval-Augmented Generation API",
    version="1.0.0",
)

@app.on_event("startup")
def startup_event():
    initialize_database()

FRONTEND_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "FRONTEND_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]
print("CORS DEBUG - Allowed origins:", repr(FRONTEND_ORIGINS))

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload_router)
app.include_router(auth_router)
app.include_router(query_router)
app.include_router(documents_router)


@app.get("/api/health", tags=["System"])
async def health_check():
    return {
        "status": "healthy",
        "service": "RAG System API",
        "version": "1.0.0",
    }



# Resolve frontend resources for development and PyInstaller.
if getattr(sys, "frozen", False):
    FRONTEND_DIST = Path(sys._MEIPASS) / "frontend"
else:
    BACKEND_DIR = Path(__file__).resolve().parents[2]
    candidates = [
        BACKEND_DIR / "packaged_assets" / "frontend",
        BACKEND_DIR / "frontend" / "dist",
    ]
    FRONTEND_DIST = next(
        (path for path in candidates if (path / "index.html").is_file()),
        candidates[0],
    )


if (FRONTEND_DIST / "index.html").is_file():

    assets_dir = FRONTEND_DIST / "assets"

    if assets_dir.is_dir():
        app.mount(
            "/assets",
            StaticFiles(directory=assets_dir),
            name="frontend-assets",
        )

    @app.get("/", include_in_schema=False)
    async def frontend_root():
        return FileResponse(FRONTEND_DIST / "index.html")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def frontend_routes(full_path: str):
        if full_path.startswith("api/"):
            from fastapi import HTTPException
            raise HTTPException(
                status_code=404,
                detail="API route not found",
            )

        requested_file = (FRONTEND_DIST / full_path).resolve()

        if (
            requested_file.is_relative_to(FRONTEND_DIST.resolve())
            and requested_file.is_file()
        ):
            return FileResponse(requested_file)

        return FileResponse(FRONTEND_DIST / "index.html")

else:

    @app.get("/", tags=["System"])
    async def root():
        return {
            "message": "RAG System API is running",
            "frontend": "Production build not found",
        }


def custom_openapi():

    if app.openapi_schema:
        return app.openapi_schema

    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    components = schema.get("components", {}).get("schemas", {})

    for schema_item in components.values():
        properties = schema_item.get("properties", {})

        for prop in properties.values():

            if (
                prop.get("type") == "string"
                and prop.get("contentMediaType")
                == "application/octet-stream"
            ):
                prop.pop("contentMediaType", None)
                prop["format"] = "binary"

            if prop.get("type") == "array":
                items = prop.get("items", {})

                if (
                    items.get("contentMediaType")
                    == "application/octet-stream"
                ):
                    items.pop("contentMediaType", None)
                    items["type"] = "string"
                    items["format"] = "binary"

    app.openapi_schema = schema
    return app.openapi_schema


app.openapi = custom_openapi

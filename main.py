from fastapi import FastAPI, File, UploadFile, Depends, Response
from fastapi.responses import Response
import uvicorn
from configs import settings
import requests
from utils import verify_api_key


def _kubo_api_base() -> str:
    """Kubo API base without the /api/v0 path, e.g. http://kubo:5001."""
    raw = (settings.kubo_api_url or "http://localhost:5001").strip()
    return raw.split("/api/v0")[0].rstrip("/")


def _kubo_gateway_base() -> str:
    """Kubo gateway base, e.g. http://kubo:8080."""
    return (settings.kubo_gateway_url or "http://localhost:8081").rstrip("/")


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug if settings.is_dev else False,
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
    openapi_url=None if settings.is_production else "/openapi.json",
)


@app.get("/")
async def read_root_endpoint():
    return {
        "message": "Welcome to the API!",
        "environment": settings.environment,
        "is_dev": settings.is_dev,
        "is_staging": settings.is_staging,
        "is_production": settings.is_production,
    }


@app.post("/api/ipfs")
async def upload_ipfs(
    response: Response,
    file: UploadFile = File(...),
    api_key: str = Depends(verify_api_key),
):

    file_content = await file.read()

    response_ = requests.post(
        f"{_kubo_api_base()}/api/v0/add",
        files={"file": (file.filename, file_content, file.content_type)},
        params={"cid-version": 1, "pin": "true"},
        timeout=60,
    )

    resp = response_.json()

    response.status_code = 201

    return resp


@app.get("/api/ipfs/{cid}")
async def get_ipfs(cid: str):

    response = requests.get(
        f"{_kubo_gateway_base()}/ipfs/{cid}",
        timeout=60,
    )
    content_type = response.headers.get("Content-Type", "application/octet-stream")

    return Response(content=response.content, media_type=content_type)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=settings.port, reload=True)

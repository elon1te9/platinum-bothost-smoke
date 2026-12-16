from contextlib import asynccontextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import UUID, uuid4

from fastapi import FastAPI
from fastapi.responses import JSONResponse

DATA_DIR = Path("/app/data")
HEADERS = {"Cache-Control": "no-store"}


def read_marker() -> str:
    return str(UUID((DATA_DIR / "smoke-id").read_text(encoding="ascii").strip()))


@asynccontextmanager
async def lifespan(app: FastAPI):
    marker = DATA_DIR / "smoke-id"
    # Check write access on each boot and publish a complete marker on first use.
    with NamedTemporaryFile(dir=DATA_DIR, mode="w", encoding="ascii") as probe:
        probe.write(f"{uuid4()}\n")
        probe.flush()
        try:
            marker.hardlink_to(probe.name)
        except FileExistsError:
            pass
    app.state.storage_id = read_marker()
    app.state.boot_id = str(uuid4())
    yield


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/health")
def health():
    try:
        healthy = read_marker() == app.state.storage_id
    except (OSError, ValueError):
        healthy = False
    if not healthy:
        return JSONResponse(
            {"service": "platinum-smoke", "status": "storage_error"},
            status_code=503,
            headers=HEADERS,
        )
    return JSONResponse(
        {
            "service": "platinum-smoke",
            "status": "ok",
            "storage_id": app.state.storage_id,
            "boot_id": app.state.boot_id,
        },
        headers=HEADERS,
    )

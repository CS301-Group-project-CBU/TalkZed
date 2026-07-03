from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import DATA_DIR
from app.data_loader import load_all
from app.routers import detect, search, suggestions, translate


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.bundle = load_all(DATA_DIR)
    yield


app = FastAPI(title="Talk-Zed NLP Service", lifespan=lifespan)

app.include_router(translate.router)
app.include_router(detect.router)
app.include_router(suggestions.router)
app.include_router(search.router)


@app.get("/health")
def health():
    return {"status": "ok"}

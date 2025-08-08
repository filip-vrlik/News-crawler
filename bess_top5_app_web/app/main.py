
from fastapi import FastAPI, BackgroundTasks, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import asyncio

from .db import init_db, top_n
from .crawler import collect_once

app = FastAPI(title="BESS Top 5 Europe")

templates = Jinja2Templates(directory="app/templates")

@app.on_event("startup")
async def startup_event():
    init_db()
    # Kick a background refresh on boot
    asyncio.create_task(collect_once())

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    articles = top_n(n=5, days=14)
    return templates.TemplateResponse("index.html", {"request": request, "articles": articles})

@app.post("/refresh")
async def refresh():
    await collect_once()
    return JSONResponse({"ok": True})

@app.get("/top5")
async def top5():
    return {"items": top_n(n=5, days=14)}

import sys
import asyncio

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from app.services.orchestrator import AutomationOrchestrator
from loguru import logger

app = FastAPI(title="Browser Return Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, event: str, data: any):
        for connection in self.active_connections:
            try:
                await connection.send_json({"event": event, "data": data})
            except:
                pass

manager = ConnectionManager()
orchestrator = AutomationOrchestrator()
orchestrator.set_emitter(manager.broadcast)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Send current state upon connection
        await websocket.send_json({"event": "stats_updated", "data": orchestrator.stats.model_dump()})
        await websocket.send_json({"event": "tasks_loaded", "data": [t.model_dump() for t in orchestrator.tasks]})
        while True:
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.post("/api/start")
async def start_automation():
    if not orchestrator.is_running:
        asyncio.create_task(orchestrator.start())
        return {"status": "started"}
    return {"status": "already running"}

@app.post("/api/pause")
async def pause_automation():
    await orchestrator.pause()
    return {"status": "paused"}

@app.post("/api/resume")
async def resume_automation():
    await orchestrator.resume()
    return {"status": "resumed"}

@app.post("/api/stop")
async def stop_automation():
    await orchestrator.stop()
    return {"status": "stopped"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)

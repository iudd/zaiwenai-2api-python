from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from app.services.account_manager import account_manager
from app.utils.log_emitter import log_emitter
import asyncio
import json

router = APIRouter(prefix="/api/admin")

@router.get("/stats")
async def get_stats():
    stats = await account_manager.get_stats()
    return stats

@router.get("/tokens")
async def list_tokens():
    from app.core.database import get_db_connection
    async with get_db_connection() as db:
        cursor = await db.execute("SELECT id, token, status, last_used_at, created_at FROM accounts")
        rows = await cursor.fetchall()
        tokens = [
            {
                "id": row[0],
                "token": row[1],
                "status": row[2],
                "last_used_at": row[3],
                "created_at": row[4]
            }
            for row in rows
        ]
        return tokens

@router.post("/tokens")
async def add_token(data: dict):
    token = data.get("token")
    if not token:
        raise HTTPException(status_code=400, detail="Token is required")
    
    from app.core.database import get_db_connection
    async with get_db_connection() as db:
        await db.execute("INSERT OR IGNORE INTO accounts (token) VALUES (?)", (token,))
        await db.commit()
    return {"status": "success"}

@router.delete("/tokens/{token_id}")
async def delete_token(token_id: int):
    from app.core.database import get_db_connection
    async with get_db_connection() as db:
        await db.execute("DELETE FROM accounts WHERE id = ?", (token_id,))
        await db.commit()
    return {"status": "success"}

@router.get("/logs")
async def stream_logs():
    queue = log_emitter.get_queue()
    
    async def log_generator():
        try:
            while True:
                log = await queue.get()
                # Remove ANSI colors for easier parsing if needed, but for now just send
                # strip loguru formatting if needed
                yield f"data: {json.dumps({'log': str(log)})}\n\n"
        except asyncio.CancelledError:
            log_emitter.remove_queue(queue)
            raise

    return StreamingResponse(log_generator(), media_type="text/event-stream")

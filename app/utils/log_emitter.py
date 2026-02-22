import asyncio
from typing import List
from loguru import logger

class LogEmitter:
    def __init__(self):
        self.queues: List[asyncio.Queue] = []

    def emit(self, message: str):
        # We use a helper function to put in all queues
        # This will be called by loguru sink
        for queue in self.queues:
            # We don't want to block, so we use a non-blocking put or task
            try:
                queue.put_nowait(message)
            except asyncio.QueueFull:
                pass

    def get_queue(self) -> asyncio.Queue:
        queue = asyncio.Queue(maxsize=100)
        self.queues.append(queue)
        return queue

    def remove_queue(self, queue: asyncio.Queue):
        if queue in self.queues:
            self.queues.remove(queue)

log_emitter = LogEmitter()

def loguru_sink(message):
    log_emitter.emit(message)

# To register this sink:
# logger.add(loguru_sink, format="[{time:HH:mm:ss}] {level} - {message}")

"""Точка входа — запускает VK Мониторинг-бот."""
import logging
import uvicorn
from contextlib import asynccontextmanager

import config
import scheduler
from webhook import app

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


@asynccontextmanager
async def lifespan(application):
    sched = scheduler.start()
    yield
    sched.shutdown(wait=False)


app.router.lifespan_context = lifespan

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=config.PORT,
        reload=False,
    )

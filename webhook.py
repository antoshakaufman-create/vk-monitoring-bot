"""
FastAPI-вебхук для VK Callback API.

ВКонтакте отправляет POST на этот эндпоинт при каждом включённом событии.
Поддерживаемые события:
  - wall_reply_new  (новый комментарий на стене)
  - wall_reply_edit (редактирование комментария на стене)
  - board_post_new  (новый комментарий в обсуждении)
  - message_new     (новое сообщение, требует доступа к сообщениям)
  - photo_comment_new
  - video_comment_new
  - market_comment_new
"""
import hashlib
import hmac
import logging
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, Request, Response, BackgroundTasks

import config
import sheets
import ai
import vk_resolver

logger = logging.getLogger("vk_webhook")

app = FastAPI(title="VK Мониторинг-бот")


def _extract_event(event_type: str, obj: dict[str, Any]) -> dict[str, Any]:
    """Нормализует объект события VK в плоский словарь для записи в таблицу."""
    from_id: int = obj.get("from_id") or obj.get("user_id") or 0
    text: str = obj.get("text") or obj.get("body") or ""

    post_id = obj.get("post_id") or obj.get("topic_id") or obj.get("id") or ""
    object_id = obj.get("id") or ""

    return {
        "дата_время": datetime.now(timezone.utc).isoformat(),
        "тип_события": event_type,
        "id_отправителя": from_id,
        "имя_отправителя": vk_resolver.resolve_name(from_id) if from_id else "",
        "id_объекта": object_id,
        "id_поста": post_id,
        "текст": text,
    }


def _handle_event(event_type: str, obj: dict[str, Any]) -> None:
    row = _extract_event(event_type, obj)
    analysis = ai.classify_item(row["текст"])
    row.update(analysis)
    sheets.append_event(row)
    logger.info("Записано %s | тональность=%s | от=%s", event_type, row["тональность"], row["имя_отправителя"])


_SUPPORTED_EVENTS = {
    "wall_reply_new",
    "wall_reply_edit",
    "board_post_new",
    "message_new",
    "photo_comment_new",
    "video_comment_new",
    "market_comment_new",
}


@app.post("/callback")
async def vk_callback(request: Request, background_tasks: BackgroundTasks):
    body = await request.json()

    event_type: str = body.get("type", "")
    secret: str = body.get("secret", "")

    if config.VK_SECRET_KEY and secret != config.VK_SECRET_KEY:
        logger.warning("Неверный секретный ключ — запрос отклонён")
        return Response(content="forbidden", status_code=403)

    if event_type == "confirmation":
        return Response(content=config.VK_CONFIRMATION_TOKEN)

    if event_type in _SUPPORTED_EVENTS:
        obj = body.get("object", {})
        if isinstance(obj, dict) and "message" in obj:
            obj = obj["message"]
        background_tasks.add_task(_handle_event, event_type, obj)

    return Response(content="ok")


@app.get("/health")
async def health():
    return {"status": "ok"}

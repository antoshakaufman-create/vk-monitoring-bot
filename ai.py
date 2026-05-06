"""Анализ через OpenRouter AI: классификация отдельных событий и пакетное резюмирование."""
import json
import httpx
from typing import Any

import config

_BASE_URL = "https://openrouter.ai/api/v1/chat/completions"
_HEADERS = {
    "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://github.com/vk-monitoring-bot",
    "X-Title": "VK Monitoring Bot",
}

_CLASSIFY_SYSTEM = (
    "Ты — опытный аналитик текстов. Получив комментарий или сообщение из ВКонтакте, "
    "ответь ТОЛЬКО JSON-объектом с тремя ключами:\n"
    "  sentiment: одно из [positive, negative, neutral]\n"
    "  topics: список коротких тематических меток (например: [\"жалоба\", \"цена\"])\n"
    "  ai_summary: одно краткое предложение, резюмирующее текст.\n"
    "Не добавляй ничего за пределами JSON-объекта. Отвечай на русском языке."
)

_BATCH_SYSTEM = (
    "Ты — аналитик, составляющий сводку по пакету комментариев и сообщений из ВКонтакте за определённый период. "
    "Напиши краткий содержательный абзац (3–5 предложений), охватывающий: общую динамику тональности, "
    "основные поднятые темы, заметные жалобы или похвалы, а также ключевые выводы. "
    "Отвечай только обычным текстом на русском языке."
)


def _chat(system: str, user: str, max_tokens: int = 300) -> str:
    payload = {
        "model": config.OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "max_tokens": max_tokens,
        "temperature": 0.2,
    }
    with httpx.Client(timeout=30) as client:
        response = client.post(_BASE_URL, headers=_HEADERS, json=payload)
        response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()


def classify_item(text: str) -> dict[str, Any]:
    """Возвращает {sentiment, topics, ai_summary} для одного комментария или сообщения ВКонтакте."""
    if not text or not text.strip():
        return {"тональность": "neutral", "темы": [], "резюме_ai": ""}
    try:
        raw = _chat(_CLASSIFY_SYSTEM, text[:2000])
        data = json.loads(raw)
        return {
            "тональность": data.get("sentiment", "neutral"),
            "темы": ", ".join(data.get("topics", [])),
            "резюме_ai": data.get("ai_summary", ""),
        }
    except Exception as exc:
        return {"тональность": "ошибка", "темы": "", "резюме_ai": f"Ошибка AI: {exc}"}


def summarise_batch(events: list[dict[str, Any]], period_start: str, period_end: str) -> str:
    """Формирует текстовую сводку по пакету событий."""
    if not events:
        return "За данный период событий не обнаружено."
    lines = [
        f"[{e.get('тип_события', '')}] {e.get('имя_отправителя', '')} | {e.get('текст', '')[:200]}"
        for e in events
    ]
    combined = "\n".join(lines)
    prompt = (
        f"Период: {period_start} — {period_end}. Количество событий: {len(events)}.\n\n"
        f"{combined[:6000]}"
    )
    try:
        return _chat(_BATCH_SYSTEM, prompt, max_tokens=500)
    except Exception as exc:
        return f"Ошибка резюмирования: {exc}"

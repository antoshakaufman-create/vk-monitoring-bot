"""Вспомогательные функции для получения имён пользователей и групп ВКонтакте через VK API."""
import httpx
import config

_VK_API = "https://api.vk.com/method"


def _call(method: str, params: dict) -> dict:
    params.update({"access_token": config.VK_API_TOKEN, "v": config.VK_API_VERSION})
    with httpx.Client(timeout=10) as client:
        r = client.get(f"{_VK_API}/{method}", params=params)
        r.raise_for_status()
    return r.json().get("response", {})


def get_user_name(user_id: int) -> str:
    try:
        items = _call("users.get", {"user_ids": user_id, "fields": "first_name,last_name"})
        if items:
            u = items[0]
            return f"{u.get('first_name', '')} {u.get('last_name', '')}".strip()
    except Exception:
        pass
    return str(user_id)


def get_group_name(group_id: int) -> str:
    try:
        items = _call("groups.getById", {"group_id": abs(group_id)})
        if items:
            return items[0].get("name", str(group_id))
    except Exception:
        pass
    return str(group_id)


def resolve_name(from_id: int) -> str:
    if from_id < 0:
        return get_group_name(from_id)
    return get_user_name(from_id)

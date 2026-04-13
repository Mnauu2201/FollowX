# ============================================================
# telegram.py — Gui tin nhan + tao/lay thread ID theo KOL
# ============================================================

import os
import json
import requests

TOKEN = None
CHAT_ID = None

# Luu thread_id cua tung KOL: {"levelsio": 12345, ...}
THREAD_MAP_FILE = "thread_map.json"
_thread_map: dict = {}


def _get_token():
    global TOKEN, CHAT_ID
    if not TOKEN:
        TOKEN = os.getenv("TELEGRAM_TOKEN")
        CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
    return TOKEN, CHAT_ID


def _load_thread_map():
    global _thread_map
    if os.path.exists(THREAD_MAP_FILE):
        with open(THREAD_MAP_FILE, "r") as f:
            _thread_map = json.load(f)


def _save_thread_map():
    with open(THREAD_MAP_FILE, "w") as f:
        json.dump(_thread_map, f, indent=2)


def get_thread_id(username: str) -> int | None:
    """Lay thread_id cua username, neu chua co thi tao moi."""
    _load_thread_map()
    if username in _thread_map:
        return _thread_map[username]

    # Tao topic moi trong group
    token, chat_id = _get_token()
    if not token or not chat_id:
        return None

    url = f"https://api.telegram.org/bot{token}/createForumTopic"
    payload = {
        "chat_id": chat_id,
        "name": f"@{username}",
    }
    try:
        resp = requests.post(url, json=payload, timeout=10)
        if resp.ok:
            data = resp.json()
            thread_id = data["result"]["message_thread_id"]
            _thread_map[username] = thread_id
            _save_thread_map()
            print(f"[telegram] Tao thread @{username} -> thread_id={thread_id}")
            return thread_id
        else:
            print(f"[telegram] Khong tao duoc thread @{username}: {resp.text[:200]}")
            return None
    except Exception as e:
        print(f"[telegram] Exception tao thread: {e}")
        return None


def send(msg: str, username: str = None) -> bool:
    """
    Gui tin nhan vao group.
    Neu username duoc truyen vao, gui vao thread cua user do.
    Neu khong co username, gui vao chat chinh.
    """
    token, chat_id = _get_token()
    if not token or not chat_id:
        print("[telegram] Chua set TELEGRAM_TOKEN hoac TELEGRAM_CHAT_ID")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": msg,
        "parse_mode": "Markdown",
        "disable_web_page_preview": False,
    }

    # Gui vao thread neu co
    if username:
        thread_id = get_thread_id(username)
        if thread_id:
            payload["message_thread_id"] = thread_id

    try:
        resp = requests.post(url, json=payload, timeout=10)
        if resp.ok:
            return True
        print(f"[telegram] Loi gui: {resp.status_code} {resp.text[:200]}")
        return False
    except Exception as e:
        print(f"[telegram] Exception: {e}")
        return False

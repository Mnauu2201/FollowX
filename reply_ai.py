# ============================================================
# reply_ai.py — Multi-AI: Groq + Gemini + OpenAI + Claude
# Thu tu fallback: Groq -> Gemini -> OpenAI -> Claude Haiku
# ============================================================

import os
import json
import requests

# ── API endpoints ────────────────────────────────────────────
GROQ_API_URL    = "https://api.groq.com/openai/v1/chat/completions"
OPENAI_API_URL  = "https://api.openai.com/v1/chat/completions"
GEMINI_API_URL  = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
CLAUDE_API_URL  = "https://api.anthropic.com/v1/messages"

TOPICS = "finance, Bitcoin, crypto, blockchain, AI, tech, markets, trading, economics, startups"

FILTER_PROMPT = (
    "You are a content filter. Read the tweet and reply with ONLY one word: "
    "YES if it is about finance, Bitcoin, crypto, blockchain, AI, technology, markets, "
    "trading, economics, or startups. NO for everything else (personal life, memes, "
    "unrelated opinions, food, sports, jokes, pillows, etc)."
)

REPLY_PROMPT = (
    "You help a crypto/finance Twitter user write thoughtful replies. "
    "Rules: same language as tweet, natural human tone, 1-2 sentences, "
    "no emojis, no hashtags, no generic praise, add real insight or perspective. "
    "Each reply must be distinct."
)


# ────────────────────────────────────────────────────────────
# 1. GROQ (llama-3.3-70b-versatile) — uu tien 1, mien phi, nhanh
# ────────────────────────────────────────────────────────────
def _call_groq(system: str, user: str, max_tokens: int = 10) -> str:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return ""

    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": system},
            {"role": "user",   "content": user},
        ],
        "max_tokens": max_tokens,
        "temperature": 0.3,
    }
    try:
        resp = requests.post(
            GROQ_API_URL,
            headers={
                "Authorization": "Bearer " + api_key,
                "Content-Type": "application/json",
            },
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            timeout=20,
        )
        if not resp.ok:
            print(f"[groq] {resp.status_code}: {resp.text[:200]}")
            return ""
        return resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"[groq] exception: {e}")
        return ""


# ────────────────────────────────────────────────────────────
# 2. GEMINI FLASH — uu tien 2, nhanh va re
# ────────────────────────────────────────────────────────────
def _call_gemini(system: str, user: str, max_tokens: int = 10) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return ""

    url = f"{GEMINI_API_URL}?key={api_key}"
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [{"text": f"{system}\n\n{user}"}],
            }
        ],
        "generationConfig": {
            "maxOutputTokens": max_tokens,
            "temperature": 0.3,
        },
    }
    try:
        resp = requests.post(url, json=payload, timeout=20)
        if not resp.ok:
            print(f"[gemini] {resp.status_code}: {resp.text[:200]}")
            return ""
        candidates = resp.json().get("candidates", [])
        if not candidates:
            return ""
        return candidates[0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        print(f"[gemini] exception: {e}")
        return ""


# ────────────────────────────────────────────────────────────
# 3. OPENAI GPT-4o-mini — uu tien 3, chat luong cao
# ────────────────────────────────────────────────────────────
def _call_openai(system: str, user: str, max_tokens: int = 10) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return ""

    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": system},
            {"role": "user",   "content": user},
        ],
        "max_tokens": max_tokens,
        "temperature": 0.3,
    }
    try:
        resp = requests.post(
            OPENAI_API_URL,
            headers={
                "Authorization": "Bearer " + api_key,
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=20,
        )
        if not resp.ok:
            print(f"[openai] {resp.status_code}: {resp.text[:200]}")
            return ""
        return resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"[openai] exception: {e}")
        return ""


# ────────────────────────────────────────────────────────────
# 4. CLAUDE HAIKU — uu tien 4, fallback cuoi cung
# ────────────────────────────────────────────────────────────
def _call_claude(system: str, user: str, max_tokens: int = 10) -> str:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return ""

    payload = {
        "model": "claude-haiku-4-5-20251001",
        "max_tokens": max_tokens,
        "system": system,
        "messages": [
            {"role": "user", "content": user},
        ],
    }
    try:
        resp = requests.post(
            CLAUDE_API_URL,
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=20,
        )
        if not resp.ok:
            print(f"[claude] {resp.status_code}: {resp.text[:200]}")
            return ""
        return resp.json()["content"][0]["text"].strip()
    except Exception as e:
        print(f"[claude] exception: {e}")
        return ""


# ────────────────────────────────────────────────────────────
# FALLBACK ROUTER — thu lan luot den khi co ket qua
# ────────────────────────────────────────────────────────────
def _call_ai(system: str, user: str, max_tokens: int = 10) -> tuple[str, str]:
    """
    Tra ve (result, provider_name).
    Thu Groq -> Gemini -> OpenAI -> Claude Haiku.
    """
    providers = [
        ("Groq",   _call_groq),
        ("Gemini", _call_gemini),
        ("OpenAI", _call_openai),
        ("Claude", _call_claude),
    ]
    for name, fn in providers:
        result = fn(system, user, max_tokens)
        if result:
            return result, name

    return "", "none"


# ────────────────────────────────────────────────────────────
# PUBLIC API
# ────────────────────────────────────────────────────────────
def is_relevant(tweet_text: str) -> bool:
    """Tra ve True neu tweet lien quan den finance/crypto/AI/tech."""
    clean = tweet_text[:600].replace("\x00", "").strip()
    result, provider = _call_ai(FILTER_PROMPT, f"Tweet: {clean}", max_tokens=5)
    if result:
        print(f"  [ai-filter] provider={provider} answer={result[:10]}")
    return result.upper().startswith("YES")


def generate_replies(tweet_text: str) -> str:
    """Sinh 3 goi y reply. Tra ve string hoac thong bao loi."""
    clean = tweet_text[:600].replace("\x00", "").strip()

    prompt = (
        f"Tweet:\n{clean}\n\n"
        "Write 3 reply options:\n"
        "1. Insightful agreement\n"
        "2. Smart pushback\n"
        "3. Practical takeaway\n"
        "Format:\n1. ...\n2. ...\n3. ..."
    )

    result, provider = _call_ai(REPLY_PROMPT, prompt, max_tokens=350)
    if not result:
        return "(Tat ca AI khong phan hoi — kiem tra API keys trong .env)"

    print(f"  [ai-reply] provider={provider}")
    return result
# ============================================================
# main.py — Real-time monitor + AI filter + Telegram threads
# ============================================================

import os
import asyncio
import logging
from datetime import datetime, timezone, timedelta

from dotenv import load_dotenv
import twikit

from config import KOLS, CHECK_INTERVAL, MAX_TWEETS_PER_USER, KEYWORDS, MIN_SCORE
from reply_ai import is_relevant, generate_replies
from telegram import send

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

load_dotenv()
COOKIE_FILE = "cookies.json"


def score(tweet) -> int:
    return (
        (tweet.favorite_count or 0)
        + (tweet.reply_count or 0) * 2
        + (tweet.retweet_count or 0) * 3
    )


def is_original_post(tweet) -> bool:
    """Chi giu bai viet goc: khong RT, khong reply, khong quote."""
    text = tweet.text or ""
    if text.startswith("RT @"):
        return False
    try:
        if tweet.in_reply_to_user_id:
            return False
    except AttributeError:
        pass
    try:
        if tweet.quoted_tweet:
            return False
    except AttributeError:
        pass
    return True


def is_new_enough(tweet, since: datetime) -> bool:
    try:
        created = tweet.created_at_datetime
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        return created > since
    except Exception:
        return True


def passes_filter(tweet) -> bool:
    if MIN_SCORE > 0 and score(tweet) < MIN_SCORE:
        return False
    if KEYWORDS:
        if not any(k in tweet.text.lower() for k in KEYWORDS):
            return False
    return True


def format_message(username: str, tweet, replies: str) -> str:
    link = f"https://x.com/{username}/status/{tweet.id}"
    try:
        created = tweet.created_at_datetime
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        vn = created + timedelta(hours=7)
        time_str = vn.strftime("%H:%M  %d/%m/%Y")
    except Exception:
        time_str = "?"

    s = score(tweet)
    score_str = f"{s} pts" if s > 0 else "vua dang"

    return (
        f"📌 *@{username}* — {time_str}\n"
        f"Score: {score_str}\n\n"
        f"{tweet.text}\n\n"
        f"🔗 {link}\n\n"
        f"💡 *Goi y reply:*\n{replies}"
    )


async def get_client() -> twikit.Client:
    if not os.path.exists(COOKIE_FILE):
        print("\nERROR: Khong co cookies.json — chay: python get_cookies.py\n")
        raise SystemExit(1)
    client = twikit.Client(language="en-US")
    client.load_cookies(COOKIE_FILE)
    log.info("Cookie loaded OK")
    return client


async def run():
    log.info("X Tweet Monitor — Real-time | AI filter | Threads")
    log.info(f"Theo doi {len(KOLS)} KOL")
    log.info(f"Interval: {CHECK_INTERVAL}s")

    client = await get_client()
    seen: set[str] = set()
    last_scan = datetime.now(timezone.utc)
    is_first_scan = True

    while True:
        scan_start = datetime.now(timezone.utc)
        log.info("Scanning..." + (" (init — bo qua bai cu)" if is_first_scan else ""))
        found = 0

        for username in KOLS:
            try:
                user = await client.get_user_by_screen_name(username)
                tweets = await user.get_tweets("Tweets", count=MAX_TWEETS_PER_USER)
            except twikit.errors.UserUnavailable:
                log.warning(f"@{username} unavailable")
                continue
            except twikit.errors.TwitterException as e:
                log.error(f"Twitter error @{username}: {e}")
                await asyncio.sleep(5)
                continue
            except Exception as e:
                log.error(f"Error @{username}: {e}")
                await asyncio.sleep(5)
                continue

            for tweet in tweets:
                if tweet.id in seen:
                    continue

                seen.add(tweet.id)

                if is_first_scan:
                    continue

                if not is_new_enough(tweet, last_scan):
                    continue

                if not is_original_post(tweet):
                    log.info(f"  [{username}] skip — khong phai bai goc")
                    continue

                if not passes_filter(tweet):
                    log.info(f"  [{username}] skip — khong qua config filter")
                    continue

                log.info(f"  [{username}] AI checking relevance...")
                if not is_relevant(tweet.text):
                    log.info(f"  [{username}] skip — AI: khong lien quan")
                    continue

                log.info(f"  [{username}] PASS — score={score(tweet)}")
                found += 1

                replies = generate_replies(tweet.text)
                msg = format_message(username, tweet, replies)

                ok = send(msg, username=username)
                log.info(f"  [{username}] Telegram: {'OK' if ok else 'FAIL'}")

            await asyncio.sleep(2)

        if is_first_scan:
            log.info(f"Init done — da mark {len(seen)} tweets. Bat dau monitor real-time...")
            is_first_scan = False
        else:
            log.info(f"Done. Found {found}. Sleep {CHECK_INTERVAL}s...")

        last_scan = scan_start
        await asyncio.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    asyncio.run(run())
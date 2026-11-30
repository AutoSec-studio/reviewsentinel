import json
import os
import re
import requests

TRUSTPILOT_DOMAIN = os.getenv("TRUSTPILOT_DOMAIN", "yourstore.com")
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

def check_trustpilot():
    url = f"https://www.trustpilot.com/review/{TRUSTPILOT_DOMAIN}"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code != 200:
            print(f"[ReviewSentinel Lite] Error fetching Trustpilot: HTTP {resp.status_code}")
            return
        
        # Extract reviews from JSON-LD
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', resp.text, re.DOTALL)
        for block in blocks:
            try:
                data = json.loads(block)
                items = data if isinstance(data, list) else [data]
                for item in items:
                    if item.get("@type") == "Review":
                        rating = int(item.get("reviewRating", {}).get("ratingValue", 5))
                        if rating <= 2 and BOT_TOKEN and CHAT_ID:
                            author = item.get("author", {}).get("name", "Customer")
                            body = item.get("reviewBody", "")[:200]
                            msg = f"⚠️ [ReviewSentinel Lite] Negative Review Detected!\nRating: {rating}/5\nAuthor: {author}\nReview: {body}"
                            requests.post(
                                f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                                data={"chat_id": CHAT_ID, "text": msg},
                                timeout=5
                            )
                            print("[ReviewSentinel Lite] Negative review alert dispatched!")
            except Exception:
                continue
    except Exception as e:
        print(f"[ReviewSentinel Lite] Exception: {e}")

if __name__ == "__main__":
    print(f"ReviewSentinel Lite checking {TRUSTPILOT_DOMAIN}...")
    check_trustpilot()

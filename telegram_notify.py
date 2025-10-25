import requests
from constants import BOT_TOKEN, CHAT_ID

def send_telegram_message(message: str):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    try:
        response = requests.post(url, data=payload, timeout=10)
        if response.status_code == 200:
            print("[Telegram] Message sent")
        else:
            print(f"[Telegram] Failed to send: {response.text}")
    except Exception as e:
        print(f"[Telegram] Exception: {e}")

import requests
import config

def send_telegram_message(text, bot_token=None, chat_id=None):
    """
    Hàm gửi tin nhắn qua Telegram API. 
    Ưu tiên lấy thông số truyền vào, nếu rỗng sẽ tự bốc từ config.py.
    """
    token = bot_token or config.TELEGRAM_BOT_TOKEN
    cid = chat_id or config.TELEGRAM_CHAT_ID

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": cid,
        "text": text,
        "parse_mode": "HTML",
    }

    try:
        resp = requests.post(url, json=payload, timeout=10)
        if resp.status_code == 200:
            return True, resp.json()
        return False, f"Mã lỗi {resp.status_code}: {resp.text}"
    except requests.RequestException as e:
        return False, str(e)
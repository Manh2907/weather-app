
import requests
import config


def _build_request(user_message, history=None):
    history = history or []

    messages = [{"role": "system", "content": config.CHATBOT_SYSTEM_PROMPT}]
    for turn in history:
        messages.append({"role": turn["role"], "content": turn["content"]})
    messages.append({"role": "user", "content": user_message})

    # Làm sạch key phòng trường hợp copy dính ký tự lạ
    api_key_clean = str(config.GROQ_API_KEY).strip()

    if "DÁN_MÃ_GSK" in api_key_clean or not api_key_clean.startswith("gsk_"):
        raise ValueError("Chưa điền Groq API Key hoặc định dạng Key không đúng (phải bắt đầu bằng gsk_...) tại file config.py")

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key_clean}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": config.GROQ_MODEL,
        "messages": messages,
        "temperature": 0.4
    }

    return url, headers, payload


def ask_chatbot(user_message, history=None):
    """
    Gửi câu hỏi của người dùng tới Groq và trả về văn bản trả lời.
    """
    try:
        url, headers, payload = _build_request(user_message, history)
    except ValueError as e:
        return f"Cấu hình lỗi: {str(e)}"

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)

        if resp.status_code != 200:
            return f"Lỗi từ Groq API (Mã {resp.status_code}): {resp.text}"

        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()

    except requests.RequestException as e:
        return f"Không thể kết nối mạng tới Groq Server. Chi tiết: {e}"
    except (KeyError, IndexError):
        return f"Phản hồi từ Groq sai cấu trúc JSON. Dữ liệu nhận được: {resp.text}"
# test_bot.py
import requests
from datetime import datetime

# Cấu hình cứng thông số của bạn để test
TOKEN = "8349885913:AAEv-_0dosY5sKEAZCYnYpQfiID9xK2mz5Y"
CHAT_ID = 8285339068  # Nếu gửi vào nhóm/kênh, nhớ thêm dấu trừ ở trước (ví dụ: -8285339068)

url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

# Nội dung tin nhắn cảnh báo test
noi_dung_canh_bao = (
    "🚨 <b>HỆ THỐNG CẢNH BÁO MỰC NƯỚC (TEST ĐỘC LẬP)</b>\n"
    "----------------------------------\n"
    "📍 <b>Trạng thái:</b> NGUY HIỂM\n"
    "🌊 <b>Mực nước giả lập:</b> 285.5\n"
    "⏱️ <b>Thời gian:</b> Vừa xong"
)

payload = {
    "chat_id": CHAT_ID,
    "text": noi_dung_canh_bao,
    "parse_mode": "HTML",
}

print("⏳ Đang chọc thẳng lên API Telegram để gửi tin nhắn...")

try:
    resp = requests.post(url, json=payload, timeout=10)

    # Nếu gửi thành công (Status code 200)
    if resp.status_code == 200:
        print("\n✅ Bot chạy ngon lành cành đào! Bạn hãy mở điện thoại check Telegram ngay nhé.")
    else:
        print(f"\n❌ Thất bại rồi! Telegram trả về lỗi: {resp.status_code} - {resp.text}")

except requests.RequestException as e:
    print(f"\n❌ Lỗi kết nối mạng: {e}")
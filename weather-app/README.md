# Ứng dụng Thời tiết – Chatbot AI – Dự đoán mực nước – Cảnh báo Telegram

Dự án gồm 4 phần **độc lập** với nhau, có thể chạy riêng từng phần:

| # | Module | Vị trí | Cách chạy |
|---|--------|--------|-----------|
| 1 | Bản đồ thời tiết tương tác | `app.py`, `templates/index.html` | `python app.py` → mở `/` |
| 2 | Chatbot AI | `app.py`, `templates/chat.html` | cùng `app.py` → mở `/chat` |
| 3 | Dự đoán mực nước (ML) | `ml_water_level/` | `python ml_water_level/train_model.py` |
| 4 | Cảnh báo Telegram | `telegram_alert/` | `python telegram_alert/monitor.py` |

Module 3 và 4 **không hiển thị gì lên bản đồ** — đúng theo yêu cầu, chúng chỉ in
kết quả ra console (module 3) hoặc gửi qua Telegram (module 4).

## Cấu trúc thư mục

```
water_weather_app/
├── app.py                          # Flask: bản đồ + chatbot
├── config.py                       # Cấu hình tập trung (API key, ngưỡng, DB...)
├── requirements.txt
├── services/
│   ├── weather_service.py          # Gọi Open-Meteo / OpenWeatherMap
│   └── chatbot_service.py          # Gọi OpenAI / OpenRouter
├── templates/                      # index.html (bản đồ), chat.html (chatbot)
├── static/css, static/js           # Giao diện + Leaflet map, fetch API
├── ml_water_level/
│   ├── generate_sample_data.py     # Sinh dữ liệu mẫu để test thử
│   ├── train_model.py              # Huấn luyện Random Forest / XGBoost
│   └── predict.py                  # Dự đoán mực nước bước kế tiếp
└── telegram_alert/
    ├── setup_database.sql          # Tạo bảng MySQL mẫu
    ├── telegram_bot.py             # Gửi tin nhắn Telegram
    └── monitor.py                  # Vòng lặp đọc MySQL + gửi cảnh báo
```

## 1. Cài đặt

```bash
cd water_weather_app
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Cấu hình (`config.py`)

Mở `config.py` và điền các giá trị thật, hoặc tạo file `.env` ở thư mục gốc (file này
sẽ tự được nạp nếu có `python-dotenv`):

```env
WEATHER_PROVIDER=open_meteo          # hoặc openweathermap
OPENWEATHERMAP_API_KEY=...

CHATBOT_PROVIDER=openrouter          # hoặc openai
OPENROUTER_API_KEY=...
OPENAI_API_KEY=...

MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=...
MYSQL_DATABASE=flood_monitoring

TELEGRAM_BOT_TOKEN=...
TELEGRAM_CHAT_ID=...

THRESHOLD_WARNING=2.0
THRESHOLD_DANGER=3.0
```

> Open-Meteo không cần API key, dùng được ngay. Nếu muốn dùng OpenWeatherMap,
> đổi `WEATHER_PROVIDER=openweathermap` và điền `OPENWEATHERMAP_API_KEY`.

## 3. Chạy bản đồ thời tiết + chatbot

```bash
python app.py
```

Mở `http://127.0.0.1:5000`:
- `/` : bản đồ tương tác (Leaflet + OpenStreetMap), tự lấy vị trí GPS của bạn
  (trình duyệt sẽ hỏi quyền truy cập vị trí), hiển thị thời tiết tại vị trí hiện
  tại và các điểm lân cận xung quanh (dạng vòng tròn bán kính cấu hình ở
  `NEARBY_RADIUS_KM`).
- `/chat` : giao diện hỏi-đáp với AI về thời tiết / ngập lụt.

## 4. Huấn luyện & dự đoán mực nước

File Excel lịch sử cần có các cột (tên cột có thể đổi trong `config.py`):
`thoi_gian`, `luong_mua`, `nhiet_do`, `do_am`, `muc_nuoc`.

Nếu chưa có dữ liệu thật, tạo dữ liệu mẫu để thử nghiệm:

```bash
python ml_water_level/generate_sample_data.py
```

Huấn luyện mô hình (mặc định Random Forest, đổi `ML_ALGORITHM=xgboost` trong
`config.py` nếu muốn dùng XGBoost):

```bash
python ml_water_level/train_model.py
```

Kết quả in ra console gồm MAE, RMSE, R2 và lưu mô hình vào
`ml_water_level/water_level_model.joblib`.

Dự đoán mực nước ở bước thời gian tiếp theo dựa trên dữ liệu gần nhất:

```bash
python ml_water_level/predict.py
```

## 5. Cảnh báo Telegram

1. Tạo bot Telegram qua `@BotFather`, lấy `TELEGRAM_BOT_TOKEN`.
2. Lấy `TELEGRAM_CHAT_ID` (gửi 1 tin nhắn cho bot rồi mở
   `https://api.telegram.org/bot<TOKEN>/getUpdates`).
3. Tạo bảng MySQL: chạy `telegram_alert/setup_database.sql` trong MySQL.
4. Điền thông tin MySQL + Telegram vào `config.py`/`.env`.
5. Chạy dịch vụ giám sát (độc lập, có thể chạy như service/cron riêng):

```bash
python telegram_alert/monitor.py
```

Dịch vụ sẽ định kỳ (mỗi `CHECK_INTERVAL_SECONDS`) đọc dòng dữ liệu mới nhất
trong bảng `water_level_readings`, phân loại trạng thái:

- `< THRESHOLD_WARNING` → **An toàn** (không gửi cảnh báo)
- `THRESHOLD_WARNING ≤ x < THRESHOLD_DANGER` → **Cảnh báo**
- `≥ THRESHOLD_DANGER` → **Nguy hiểm**

và gửi tin nhắn Telegram (thời gian đo, mực nước, trạng thái) khi vượt
ngưỡng. Có chống spam: không gửi lại liên tục cùng trạng thái trong vòng
`MIN_RESEND_INTERVAL_SECONDS`.

## Ghi chú quan trọng theo yêu cầu

- Bản đồ ở module 1 **chỉ** hiển thị thời tiết — không có bất kỳ trường mực nước nào.
- Kết quả huấn luyện/dự đoán mực nước ở module 3 chỉ in ra console/log, không
  được gắn vào bản đồ hay giao diện web.
- Module 4 chạy hoàn toàn độc lập (process riêng `monitor.py`), không gọi vào
  `app.py` và không hiển thị gì lên bản đồ — chỉ gửi qua Telegram.

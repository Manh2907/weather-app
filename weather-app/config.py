#
# import os
#
# try:
#     from dotenv import load_dotenv
#     load_dotenv()
# except ImportError:
#     pass
#
# WEATHER_PROVIDER = os.getenv("WEATHER_PROVIDER", "open_meteo")
# OPENWEATHERMAP_API_KEY = os.getenv("OPENWEATHERMAP_API_KEY", "")
#
# DEFAULT_LAT = float(os.getenv("DEFAULT_LAT", "21.0285"))
# DEFAULT_LON = float(os.getenv("DEFAULT_LON", "105.8542"))
#
# NEARBY_POINTS = int(os.getenv("NEARBY_POINTS", "8"))
# NEARBY_RADIUS_KM = float(os.getenv("NEARBY_RADIUS_KM", "10"))
#
#
# # =========================================================
# # 2. CẤU HÌNH AI CHATBOT (GROQ API - HOÀN TOÀN MIỄN PHÍ)
# # =========================================================
# CHATBOT_PROVIDER = "groq"
#
# # Lấy key tại console.groq.com (Key bắt đầu bằng: gsk_...)
# GROQ_API_KEY = os.getenv("GROQ_API_KEY", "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")
#
# # Model cực mạnh của Meta, hiểu và trả lời tiếng Việt cực tốt, chạy siêu nhanh
# GROQ_MODEL = "llama-3.3-70b-versatile"
#
# CHATBOT_SYSTEM_PROMPT = os.getenv("CHATBOT_SYSTEM_PROMPT", (
#     "Bạn là trợ lý AI chuyên về thời tiết và ngập lụt cho người dân Việt Nam. "
#     "Hãy trả lời ngắn gọn, dễ hiểu, chính xác bằng tiếng Việt. "
#     "Nếu câu hỏi liên quan tới mực nước, lũ lụt, hãy nhắc người dùng theo dõi "
#     "cảnh báo chính thức từ cơ quan chức năng địa phương khi cần thiết."
# ))
#
#
# # =========================================================
# # 3. CẤU HÌNH DỰ ĐOÁN MỰC NƯỚC (MACHINE LEARNING)
# # =========================================================
# HISTORICAL_DATA_PATH = os.getenv("HISTORICAL_DATA_PATH", "data/historical_water_level.xlsx")
# ML_ALGORITHM = os.getenv("ML_ALGORITHM", "random_forest")
#
# COLUMN_TIME = os.getenv("COLUMN_TIME", "thoi_gian")
# COLUMN_RAINFALL = os.getenv("COLUMN_RAINFALL", "luong_mua")
# COLUMN_TEMPERATURE = os.getenv("COLUMN_TEMPERATURE", "nhiet_do")
# COLUMN_HUMIDITY = os.getenv("COLUMN_HUMIDITY", "do_am")
# COLUMN_WATER_LEVEL = os.getenv("COLUMN_WATER_LEVEL", "muc_nuoc")
#
# LAG_STEPS = int(os.getenv("LAG_STEPS", "3"))
# TEST_SIZE_RATIO = float(os.getenv("TEST_SIZE_RATIO", "0.2"))
# MODEL_OUTPUT_PATH = os.getenv("MODEL_OUTPUT_PATH", "ml_water_level/water_level_model.joblib")
#
#
# # =========================================================
# # 4. CẤU HÌNH CẢNH BÁO TELEGRAM + MYSQL (ĐÃ SỬA THÔNG SỐ LOCAL)
# # 4. CẤU HÌNH CẢNH BÁO TELEGRAM + MYSQL (ĐÃ SỬA CHUẨN LOCAL)
# # =========================================================
# MYSQL_CONFIG = {
#     "host": "127.0.0.1",                # Kết nối trực tiếp tới localhost của máy
#     "port": 3306,                       # Cổng chạy MySQL thực tế của bạn
#     "user": "root",                     # Tài khoản mặc định là root
#     "password": "Mtv2907@",             # Mật khẩu MySQL của bạn
#     "database": "esp32_data",           # Đã sửa: Tên Database chuẩn trên máy của bạn
# }
#
# # Tên bảng thực tế trong MySQL Workbench của bạn
# WATER_LEVEL_TABLE = os.getenv("WATER_LEVEL_TABLE", "sensor_log")
#
# # Đã sửa: Khớp chính xác 100% với tên cột trên ảnh MySQL Workbench của bạn
# WL_COLUMN_TIME = os.getenv("WL_COLUMN_TIME", "recorded_at")
# WL_COLUMN_VALUE = os.getenv("WL_COLUMN_VALUE", "distance")
# WL_COLUMN_STATION = os.getenv("WL_COLUMN_STATION", "id")
#
# # Đã sửa: Ngưỡng kiểm tra theo giá trị cột distance thực tế trong ảnh
# THRESHOLD_WARNING = float(os.getenv("THRESHOLD_WARNING", "275.0"))
# THRESHOLD_DANGER = float(os.getenv("THRESHOLD_DANGER", "278.0"))
#
# TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
# TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
#
# CHECK_INTERVAL_SECONDS = int(os.getenv("CHECK_INTERVAL_SECONDS", "10")) # Quét nhanh mỗi 10s để kiểm tra thời gian thực
# MIN_RESEND_INTERVAL_SECONDS = int(os.getenv("MIN_RESEND_INTERVAL_SECONDS", "1800"))
"""
config.py
---------
Cấu hình tập trung cho toàn bộ ứng dụng.
"""

import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# =========================================================
# 1. CẤU HÌNH BẢN ĐỒ THỜI TIẾT
# =========================================================
WEATHER_PROVIDER = os.getenv("WEATHER_PROVIDER", "open_meteo")
OPENWEATHERMAP_API_KEY = os.getenv("OPENWEATHERMAP_API_KEY", "")

DEFAULT_LAT = float(os.getenv("DEFAULT_LAT", "21.0285"))
DEFAULT_LON = float(os.getenv("DEFAULT_LON", "105.8542"))

NEARBY_POINTS = int(os.getenv("NEARBY_POINTS", "8"))
NEARBY_RADIUS_KM = float(os.getenv("NEARBY_RADIUS_KM", "10"))


# =========================================================
# 2. CẤU HÌNH AI CHATBOT (GROQ API)
# =========================================================
CHATBOT_PROVIDER = "groq"
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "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")
GROQ_MODEL = "llama-3.3-70b-versatile"

CHATBOT_SYSTEM_PROMPT = os.getenv("CHATBOT_SYSTEM_PROMPT", (
    "Bạn là trợ lý AI chuyên về thời tiết và ngập lụt cho người dân Việt Nam. "
    "Hãy trả lời ngắn gọn, dễ hiểu, chính xác bằng tiếng Việt. "
    "Nếu câu hỏi liên quan tới mực nước, lũ lụt, hãy nhắc người dùng theo dõi "
    "cảnh báo chính thức từ cơ quan chức năng địa phương khi cần thiết."
))


# =========================================================
# 3. CẤU HÌNH DỰ ĐOÁN MỰC NƯỚC (MACHINE LEARNING)
# =========================================================
HISTORICAL_DATA_PATH = os.getenv("HISTORICAL_DATA_PATH", "data/historical_water_level.xlsx")
ML_ALGORITHM = os.getenv("ML_ALGORITHM", "random_forest")

COLUMN_TIME = os.getenv("COLUMN_TIME", "thoi_gian")
COLUMN_RAINFALL = os.getenv("COLUMN_RAINFALL", "luong_mua")
COLUMN_TEMPERATURE = os.getenv("COLUMN_TEMPERATURE", "nhiet_do")
COLUMN_HUMIDITY = os.getenv("COLUMN_HUMIDITY", "do_am")
COLUMN_WATER_LEVEL = os.getenv("COLUMN_WATER_LEVEL", "muc_nuoc")

LAG_STEPS = int(os.getenv("LAG_STEPS", "3"))
TEST_SIZE_RATIO = float(os.getenv("TEST_SIZE_RATIO", "0.2"))
MODEL_OUTPUT_PATH = os.getenv("MODEL_OUTPUT_PATH", "ml_water_level/water_level_model.joblib")


# =========================================================
# 4. CẤU HÌNH CẢNH BÁO TELEGRAM + MYSQL (ĐÃ CHUẨN LOCAL)
# =========================================================
MYSQL_CONFIG = {
    "host": "127.0.0.1",
    "port": 3307,
    "user": "root",
    "password": "",             # XÓA CHỮ Mtv2907@ ĐI, ĐỂ TRỐNG NHƯ NÀY
    "database": "esp32_data",
}

# Khớp chính xác 100% tên bảng và tên cột thực tế trong CSDL của bạn
WATER_LEVEL_TABLE = "sensor_log"
WL_COLUMN_TIME = "recorded_at"          # Cột lưu thời gian
WL_COLUMN_VALUE = "distance"            # Cột lưu giá trị mực nước/khoảng cách
WL_COLUMN_STATION = "id"

# Tìm mục 4 trong config.py và cập nhật 2 dòng này:
THRESHOLD_WARNING = 40.0   # Khoảng cách từ 40 trở xuống là Cảnh báo (Nước dâng cao)
THRESHOLD_DANGER = 20.0    # Khoảng cách từ 20 trở xuống là Nguy hiểm (Nước sắp tràn)

TELEGRAM_BOT_TOKEN = "8349885913:AAEv-_0dosY5sKEAZCYnYpQfiID9xK2mz5Y"
TELEGRAM_CHAT_ID = "8285339068"         # Nếu gửi vào nhóm, nhớ thêm dấu trừ, ví dụ: -8285339068

CHECK_INTERVAL_SECONDS = 5              # Quét nhanh mỗi 5 giây để test realtime cho dễ
MIN_RESEND_INTERVAL_SECONDS = 60        # Khoảng cách gửi lại tin nhắn trùng trạng thái (1 phút để dễ test)
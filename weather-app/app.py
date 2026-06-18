from flask import Flask, jsonify, render_template, request
import mysql.connector
from datetime import datetime

import config
from services.weather_service import get_weather_at_point, get_nearby_weather
from services.chatbot_service import ask_chatbot

app = Flask(__name__)


# ---------------------------------------------------------
# Trang giao diện
# ---------------------------------------------------------
@app.route("/")
def index():
    return render_template(
        "index.html",
        default_lat=config.DEFAULT_LAT,
        default_lon=config.DEFAULT_LON,
    )


@app.route("/chat")
def chat_page():
    return render_template("chat.html")


# ---------------------------------------------------------
# API MỚI BỔ SUNG: Lấy dữ liệu mực nước mới nhất từ MySQL Local
# Giao diện frontend (Javascript) có thể gọi API này để cập nhật bản đồ
# ---------------------------------------------------------
@app.route("/api/water-level")
def api_water_level():
    # Tạo kết nối trực tiếp tới MySQL Server Local theo config
    conn = mysql.connector.connect(**config.MYSQL_CONFIG)
    try:
        cursor = conn.cursor(dictionary=True)
        # Câu lệnh truy vấn bốc dòng dữ liệu khoảng cách mới nhất
        query = (
            f"SELECT {config.WL_COLUMN_TIME} AS measured_at, "
            f"{config.WL_COLUMN_VALUE} AS water_level "
            f"FROM {config.WATER_LEVEL_TABLE} "
            f"ORDER BY {config.WL_COLUMN_TIME} DESC LIMIT 1"
        )
        cursor.execute(query)
        row = cursor.fetchone()
        cursor.close()

        if row:
            # Ép kiểu datetime sang chuỗi để tránh lỗi JSON Object of type datetime is not JSON serializable
            if isinstance(row["measured_at"], datetime):
                row["measured_at"] = row["measured_at"].strftime("%H:%M:%S %d/%m/%Y")
            else:
                row["measured_at"] = str(row["measured_at"])

            return jsonify({"success": True, "data": row})
        else:
            return jsonify({"success": False, "error": "Không có dữ liệu trong bảng sensor_log"}), 404

    except mysql.connector.Error as e:
        return jsonify({"success": False, "error": f"Lỗi kết nối MySQL: {e}"}), 500
    finally:
        conn.close()


# ---------------------------------------------------------
# API: dữ liệu thời tiết (chỉ thời tiết, KHÔNG có dữ liệu mực nước)
# ---------------------------------------------------------
@app.route("/api/weather")
def api_weather():
    try:
        lat = float(request.args.get("lat", config.DEFAULT_LAT))
        lon = float(request.args.get("lon", config.DEFAULT_LON))
    except ValueError:
        return jsonify({"error": "lat/lon không hợp lệ"}), 400

    try:
        data = get_nearby_weather(lat, lon)
        return jsonify({"center": {"lat": lat, "lon": lon}, "points": data})
    except Exception as e:
        return jsonify({"error": f"Không lấy được dữ liệu thời tiết: {e}"}), 502


@app.route("/api/weather/point")
def api_weather_point():
    """Lấy thời tiết tại một điểm bất kỳ (ví dụ khi người dùng click trên bản đồ)."""
    try:
        lat = float(request.args.get("lat"))
        lon = float(request.args.get("lon"))
    except (TypeError, ValueError):
        return jsonify({"error": "Thiếu hoặc sai lat/lon"}), 400

    try:
        data = get_weather_at_point(lat, lon)
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": f"Không lấy được dữ liệu thời tiết: {e}"}), 502


# ---------------------------------------------------------
# API: chatbot AI
# ---------------------------------------------------------
@app.route("/api/chat", methods=["POST"])
def api_chat():
    body = request.get_json(silent=True) or {}
    user_message = (body.get("message") or "").strip()
    history = body.get("history") or []

    if not user_message:
        return jsonify({"error": "Vui lòng nhập câu hỏi"}), 400

    answer = ask_chatbot(user_message, history)
    return jsonify({"answer": answer})


if __name__ == "__main__":
    # Chạy Flask Web Server tại port 5000
    app.run(debug=True, host="0.0.0.0", port=5000)
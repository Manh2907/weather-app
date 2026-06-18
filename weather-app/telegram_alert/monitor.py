import sys
import os
import time
from datetime import datetime
import mysql.connector

# Thêm thư mục cha vào hệ thống để import config và telegram_bot
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import config
from telegram_bot import send_telegram_message


def get_latest_water_level():
    """Đọc dòng dữ liệu mực nước mới nhất từ MySQL Local."""
    conn = mysql.connector.connect(**config.MYSQL_CONFIG)
    try:
        cursor = conn.cursor(dictionary=True)
        query = (
            f"SELECT {config.WL_COLUMN_TIME} AS measured_at, "
            f"{config.WL_COLUMN_VALUE} AS water_level "
            f"FROM {config.WATER_LEVEL_TABLE} "
            f"ORDER BY {config.WL_COLUMN_TIME} DESC LIMIT 1"
        )
        cursor.execute(query)
        row = cursor.fetchone()
        cursor.close()
        return row
    finally:
        conn.close()


def classify_status(water_level):
    # Logic khoảng cách cảm biến: nhỏ hơn hoặc bằng ngưỡng mới nguy hiểm
    if water_level <= config.THRESHOLD_DANGER:
        return "Nguy hiểm"
    if water_level <= config.THRESHOLD_WARNING:
        return "Cảnh báo"
    return "An toàn"


def build_alert_message(measured_at, water_level, status):
    icon = {"An toàn": "✅", "Cảnh báo": "⚠️", "Nguy hiểm": "🚨"}.get(status, "ℹ️")

    if isinstance(measured_at, datetime):
        time_str = measured_at.strftime("%H:%M:%S %d/%m/%Y")
    else:
        time_str = str(measured_at)

    return (
        f"{icon} <b>HỆ THỐNG CẢNH BÁO MỰC NƯỚC</b>\n"
        f"----------------------------------\n"
        f"📍 <b>Trạng thái:</b> {status.upper()}\n"
        f"🌊 <b>Khoảng cách hiện tại:</b> {water_level:.1f} cm\n"
        f"⏱️ <b>Thời gian ghi nhận:</b> {time_str}"
    )


def run_once(last_checked_time):
    """Quét dữ liệu và chỉ gửi cảnh báo nếu mốc thời gian thực sự mới."""
    row = get_latest_water_level()

    if not row:
        return last_checked_time

    current_measured_at = row["measured_at"]
    water_level = float(row["water_level"])
    status = classify_status(water_level)

    # ĐIỀU KIỆN REALTIME: Chỉ xử lý nếu mốc thời gian (measured_at) khác với mốc cũ
    if current_measured_at != last_checked_time:
        print(f"\n[REALTIME] >>> PHÁT HIỆN BẢN GHI MỚI TRONG DATABASE <<<")
        print(f"⏱️ Thời gian: {current_measured_at} | 📏 Giá trị: {water_level} cm -> {status}")

        # Nếu bản ghi mới này vượt ngưỡng (Cảnh báo / Nguy hiểm) -> Bắn Telegram ngay
        if status != "An toàn":
            message = build_alert_message(current_measured_at, water_level, status)
            ok, info = send_telegram_message(message)
            if ok:
                print(f"      => 🎉 [THÀNH CÔNG] Đã gửi tin nhắn cho bản ghi mới này!")
            else:
                print(f"      => ❌ [THẤT BẠI] Telegram từ chối gửi: {info}")
        else:
            print(f"      => Dữ liệu mới an toàn. Không gửi Telegram.")

        # Trả về mốc thời gian mới để lưu vết
        return current_measured_at

    # Nếu trùng mốc thời gian cũ (mạch chưa chèn dòng mới), im lặng bỏ qua
    return last_checked_time


def main():
    print("=== BẮT ĐẦU DỊCH VỤ GIÁM SÁT MỰC NƯỚC REALTIME ===")
    print(
        f"Chu kỳ quét DB: {config.CHECK_INTERVAL_SECONDS}s | Ngưỡng Warning: <= {config.THRESHOLD_WARNING} | Danger: <= {config.THRESHOLD_DANGER}")
    print("----------------------------------------------------------------")

    # Lưu mốc thời gian cuối cùng đã xử lý
    last_checked_time = None

    while True:
        try:
            last_checked_time = run_once(last_checked_time)
        except mysql.connector.Error as e:
            print(f"Lỗi kết nối MySQL Server: {e}")
        except Exception as e:
            print(f"Lỗi hệ thống không xác định: {e}")

        time.sleep(config.CHECK_INTERVAL_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nĐã dừng dịch vụ.")
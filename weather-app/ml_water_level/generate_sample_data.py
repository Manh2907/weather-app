"""
ml_water_level/generate_sample_data.py
-----------------------------------------
Sinh dữ liệu mẫu (giả lập) dạng Excel để bạn có thể chạy thử ngay
train_model.py / predict.py trước khi có dữ liệu thực tế.

Chạy:
    python ml_water_level/generate_sample_data.py
Kết quả: tạo file data/historical_water_level.xlsx (theo đường dẫn trong config.py)
"""

import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import numpy as np
import pandas as pd

import config


def generate(num_rows=720, freq_hours=1, seed=42):
    rng = np.random.default_rng(seed)
    start = pd.Timestamp("2025-06-01 00:00:00")
    times = pd.date_range(start, periods=num_rows, freq=f"{freq_hours}h")

    # Lượng mưa: phần lớn là 0, có các cơn mưa ngẫu nhiên
    rainfall = np.clip(rng.normal(loc=1.5, scale=4.0, size=num_rows), 0, None)
    rainfall[rng.random(num_rows) > 0.7] = 0  # ~70% giờ không mưa

    # Nhiệt độ dao động theo chu kỳ ngày (24h) + nhiễu
    hour_of_day = np.array([t.hour for t in times])
    temperature = 27 + 4 * np.sin((hour_of_day - 9) / 24 * 2 * np.pi) + rng.normal(0, 0.8, num_rows)

    # Độ ẩm: nghịch biến nhẹ với nhiệt độ + nhiễu
    humidity = np.clip(85 - (temperature - 27) * 2 + rng.normal(0, 5, num_rows), 40, 100)

    # Mực nước: mô phỏng tích lũy mưa rồi tiêu giảm dần (mô hình bể chứa đơn giản)
    water_level = np.zeros(num_rows)
    base_level = 1.0
    level = base_level
    for i in range(num_rows):
        inflow = rainfall[i] * 0.03      # mưa làm tăng mực nước
        outflow = (level - base_level) * 0.05  # tiêu giảm tự nhiên (rút nước)
        level = max(base_level, level + inflow - outflow) + rng.normal(0, 0.01)
        water_level[i] = level

    df = pd.DataFrame({
        config.COLUMN_TIME: times,
        config.COLUMN_RAINFALL: np.round(rainfall, 2),
        config.COLUMN_TEMPERATURE: np.round(temperature, 2),
        config.COLUMN_HUMIDITY: np.round(humidity, 1),
        config.COLUMN_WATER_LEVEL: np.round(water_level, 3),
    })
    return df


def main():
    df = generate()
    out_path = config.HISTORICAL_DATA_PATH
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    df.to_excel(out_path, index=False)
    print(f"Đã tạo dữ liệu mẫu: {out_path} ({len(df)} dòng)")
    print(df.head())


if __name__ == "__main__":
    main()

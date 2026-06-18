"""
ml_water_level/predict.py
----------------------------
Dùng mô hình đã huấn luyện (water_level_model.joblib) để dự đoán mực nước ở
bước thời gian tiếp theo, dựa trên các dòng dữ liệu gần nhất trong file Excel.

LƯU Ý: Kết quả dự đoán ở đây CHỈ in ra console / trả về cho nơi gọi (ví dụ
script cảnh báo), KHÔNG được hiển thị lên bản đồ thời tiết.

Chạy:
    python ml_water_level/predict.py
"""

import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import joblib
import pandas as pd

import config
from train_model import build_features  # tái sử dụng logic tạo đặc trưng giống lúc huấn luyện


def load_model(path=None):
    path = path or config.MODEL_OUTPUT_PATH
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Không tìm thấy mô hình tại {path}. Hãy chạy train_model.py trước."
        )
    return joblib.load(path)


def predict_next_water_level(excel_path=None, model_bundle=None):
    """
    Lấy các dòng gần nhất trong file Excel lịch sử để tạo đặc trưng,
    rồi dự đoán mực nước ở bước thời gian kế tiếp.
    """
    excel_path = excel_path or config.HISTORICAL_DATA_PATH
    model_bundle = model_bundle or load_model()

    model = model_bundle["model"]
    feature_columns = model_bundle["feature_columns"]
    lag_steps = model_bundle["lag_steps"]

    df = pd.read_excel(excel_path)
    df[config.COLUMN_TIME] = pd.to_datetime(df[config.COLUMN_TIME])
    df = df.sort_values(config.COLUMN_TIME).reset_index(drop=True)

    # Cần ít nhất lag_steps + 1 dòng gần nhất để tạo đủ đặc trưng
    recent = df.tail(lag_steps + 1).reset_index(drop=True)
    if len(recent) < lag_steps + 1:
        raise ValueError(
            f"Không đủ dữ liệu: cần tối thiểu {lag_steps + 1} dòng gần nhất, chỉ có {len(recent)}."
        )

    data, _ = build_features(recent, lag_steps, require_target=False)
    if data.empty:
        raise ValueError("Không tạo được đặc trưng từ dữ liệu gần nhất (có thể thiếu dữ liệu).")

    # Lấy dòng đặc trưng cuối cùng hiện có (ứng với thời điểm gần nhất có đủ lag)
    X_latest = data[feature_columns].tail(1)
    prediction = model.predict(X_latest)[0]

    last_time = df[config.COLUMN_TIME].iloc[-1]
    last_actual_level = df[config.COLUMN_WATER_LEVEL].iloc[-1]

    return {
        "last_observed_time": last_time,
        "last_actual_water_level": last_actual_level,
        "predicted_next_water_level": float(prediction),
        "model_metrics": model_bundle.get("metrics", {}),
    }


def main():
    result = predict_next_water_level()

    print("========== DỰ ĐOÁN MỰC NƯỚC (chỉ in ra console, KHÔNG hiển thị trên bản đồ) ==========")
    print(f"  Thời điểm dữ liệu gần nhất : {result['last_observed_time']}")
    print(f"  Mực nước thực tế gần nhất  : {result['last_actual_water_level']:.2f} m")
    print(f"  Mực nước dự đoán kế tiếp   : {result['predicted_next_water_level']:.2f} m")
    metrics = result["model_metrics"]
    if metrics:
        print(f"  (Độ chính xác mô hình - MAE: {metrics.get('mae', 0):.3f} | "
              f"RMSE: {metrics.get('rmse', 0):.3f} | R2: {metrics.get('r2', 0):.3f})")
    print("=" * 90)


if __name__ == "__main__":
    main()

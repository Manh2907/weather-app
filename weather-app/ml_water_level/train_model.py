"""
ml_water_level/train_model.py
-------------------------------
Đọc dữ liệu lịch sử (thời gian, lượng mưa, nhiệt độ, độ ẩm, mực nước thực tế...)
từ file Excel, sau đó huấn luyện mô hình Machine Learning (Random Forest hoặc
XGBoost) để dự đoán mực nước ở bước thời gian tiếp theo.

LƯU Ý: Kết quả huấn luyện (độ chính xác MAE/RMSE/R2) và mô hình dự đoán
KHÔNG được hiển thị lên bản đồ thời tiết. Script này hoàn toàn độc lập với
ứng dụng Flask ở app.py — chỉ in kết quả ra console/log và lưu model ra file.

Chạy:
    python ml_water_level/train_model.py
"""

import sys
import os

# Cho phép import config.py ở thư mục gốc khi chạy script này trực tiếp
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

import config


def load_data(path):
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Không tìm thấy file dữ liệu: {path}\n"
            f"-> Hãy đặt file Excel lịch sử vào đường dẫn này, hoặc chạy "
            f"generate_sample_data.py để tạo dữ liệu mẫu thử nghiệm."
        )
    df = pd.read_excel(path)
    df[config.COLUMN_TIME] = pd.to_datetime(df[config.COLUMN_TIME])
    df = df.sort_values(config.COLUMN_TIME).reset_index(drop=True)
    return df


def build_features(df, lag_steps, require_target=True):
    """
    Tạo các đặc trưng (feature) dạng lag (trễ thời gian) từ lượng mưa, nhiệt độ,
    độ ẩm, mực nước, và nhãn (target) là mực nước ở BƯỚC THỜI GIAN TIẾP THEO.

    require_target=True  (dùng khi HUẤN LUYỆN): bỏ các dòng không có nhãn
        (vì dòng cuối cùng của chuỗi thời gian không có "tương lai" để biết
        trước, nên không thể dùng để huấn luyện).
    require_target=False (dùng khi DỰ ĐOÁN): giữ lại dòng cuối cùng dù chưa
        biết nhãn thật, vì đó chính là dòng ta cần dự đoán mực nước kế tiếp.
    """
    feature_cols_base = [
        config.COLUMN_RAINFALL,
        config.COLUMN_TEMPERATURE,
        config.COLUMN_HUMIDITY,
        config.COLUMN_WATER_LEVEL,
    ]

    data = df.copy()
    feature_columns = list(feature_cols_base)  # giá trị hiện tại tại thời điểm t

    for lag in range(1, lag_steps + 1):
        for col in feature_cols_base:
            lag_col_name = f"{col}_lag{lag}"
            data[lag_col_name] = data[col].shift(lag)
            feature_columns.append(lag_col_name)

    # Nhãn: mực nước ở bước thời gian kế tiếp (t+1)
    data["target_next_water_level"] = data[config.COLUMN_WATER_LEVEL].shift(-1)

    required_cols = feature_columns + (["target_next_water_level"] if require_target else [])
    data = data.dropna(subset=required_cols).reset_index(drop=True)
    return data, feature_columns


def time_based_split(data, test_ratio):
    """Chia train/test theo thứ tự thời gian (không xáo trộn), để tránh rò rỉ dữ liệu tương lai."""
    n = len(data)
    split_idx = int(n * (1 - test_ratio))
    train = data.iloc[:split_idx]
    test = data.iloc[split_idx:]
    return train, test


def build_model(algorithm):
    if algorithm == "xgboost":
        try:
            from xgboost import XGBRegressor
        except ImportError as e:
            raise ImportError(
                "Chưa cài xgboost. Chạy: pip install xgboost"
            ) from e
        return XGBRegressor(
            n_estimators=300,
            max_depth=6,
            learning_rate=0.05,
            subsample=0.9,
            colsample_bytree=0.9,
            random_state=42,
        )

    # Mặc định: Random Forest
    return RandomForestRegressor(
        n_estimators=300,
        max_depth=None,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    )


def evaluate(model, X_test, y_test):
    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2 = r2_score(y_test, y_pred)
    return mae, rmse, r2, y_pred


def main():
    print(f"[1/5] Đọc dữ liệu lịch sử từ: {config.HISTORICAL_DATA_PATH}")
    df = load_data(config.HISTORICAL_DATA_PATH)
    print(f"      -> {len(df)} dòng dữ liệu.")

    print(f"[2/5] Tạo đặc trưng (lag = {config.LAG_STEPS} bước)…")
    data, feature_columns = build_features(df, config.LAG_STEPS)
    print(f"      -> {len(data)} dòng sau khi tạo đặc trưng, {len(feature_columns)} đặc trưng.")

    print(f"[3/5] Chia train/test theo thời gian (test = {config.TEST_SIZE_RATIO * 100:.0f}%)…")
    train, test = time_based_split(data, config.TEST_SIZE_RATIO)
    X_train, y_train = train[feature_columns], train["target_next_water_level"]
    X_test, y_test = test[feature_columns], test["target_next_water_level"]
    print(f"      -> Train: {len(train)} dòng | Test: {len(test)} dòng")

    print(f"[4/5] Huấn luyện mô hình ({config.ML_ALGORITHM})…")
    model = build_model(config.ML_ALGORITHM)
    model.fit(X_train, y_train)

    print("[5/5] Đánh giá độ chính xác trên tập test…")
    mae, rmse, r2, _ = evaluate(model, X_test, y_test)

    print("\n========== KẾT QUẢ ĐÁNH GIÁ MÔ HÌNH (chỉ in ra console, KHÔNG hiển thị trên bản đồ) ==========")
    print(f"  MAE  (Sai số tuyệt đối trung bình) : {mae:.4f} m")
    print(f"  RMSE (Sai số bình phương trung bình): {rmse:.4f} m")
    print(f"  R2   (Hệ số xác định)               : {r2:.4f}")
    print("=" * 90)

    os.makedirs(os.path.dirname(config.MODEL_OUTPUT_PATH), exist_ok=True)
    joblib.dump(
        {
            "model": model,
            "feature_columns": feature_columns,
            "lag_steps": config.LAG_STEPS,
            "algorithm": config.ML_ALGORITHM,
            "metrics": {"mae": mae, "rmse": rmse, "r2": r2},
        },
        config.MODEL_OUTPUT_PATH,
    )
    print(f"\nĐã lưu mô hình vào: {config.MODEL_OUTPUT_PATH}")


if __name__ == "__main__":
    main()

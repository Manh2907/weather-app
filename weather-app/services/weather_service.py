"""
services/weather_service.py
----------------------------
Lấy dữ liệu thời tiết cho 1 điểm hoặc 1 lưới điểm lân cận.

LƯU Ý QUAN TRỌNG:
- Module này CHỈ trả về dữ liệu thời tiết (nhiệt độ, độ ẩm, gió, mưa, mô tả thời tiết).
- KHÔNG trả về và KHÔNG xử lý dữ liệu mực nước, theo đúng yêu cầu:
  "Trên bản đồ chỉ hiển thị thông tin thời tiết, không hiển thị dữ liệu mực nước."
"""

import math
import requests

import config


# Bảng tra mã thời tiết của Open-Meteo (weathercode) sang mô tả tiếng Việt
_OPEN_METEO_CODE_MAP = {
    0: "Trời quang",
    1: "Quang đãng phần lớn", 2: "Có mây rải rác", 3: "Nhiều mây",
    45: "Sương mù", 48: "Sương mù đóng băng",
    51: "Mưa phùn nhẹ", 53: "Mưa phùn", 55: "Mưa phùn dày",
    56: "Mưa phùn đóng băng nhẹ", 57: "Mưa phùn đóng băng",
    61: "Mưa nhẹ", 63: "Mưa vừa", 65: "Mưa to",
    66: "Mưa đóng băng nhẹ", 67: "Mưa đóng băng nặng",
    71: "Tuyết nhẹ", 73: "Tuyết vừa", 75: "Tuyết dày",
    77: "Hạt tuyết",
    80: "Mưa rào nhẹ", 81: "Mưa rào vừa", 82: "Mưa rào to",
    85: "Tuyết rào nhẹ", 86: "Tuyết rào nặng",
    95: "Dông", 96: "Dông kèm mưa đá nhẹ", 99: "Dông kèm mưa đá to",
}


def _describe_weather_code(code):
    return _OPEN_METEO_CODE_MAP.get(code, "Không xác định")


def _fetch_open_meteo(lat, lon):
    """Gọi API Open-Meteo (miễn phí, không cần API key)."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m,precipitation",
        "timezone": "auto",
    }
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    current = data.get("current", {})
    weather_code = current.get("weather_code")

    return {
        "lat": lat,
        "lon": lon,
        "temperature_c": current.get("temperature_2m"),
        "windspeed_kmh": current.get("wind_speed_10m"),
        "humidity_percent": current.get("relative_humidity_2m"),
        "precipitation_mm": current.get("precipitation"),
        "description": _describe_weather_code(weather_code),
        "observed_at": current.get("time"),
        "source": "open-meteo",
    }


def _fetch_openweathermap(lat, lon):
    """Gọi API OpenWeatherMap (cần API key trong config.py)."""
    if not config.OPENWEATHERMAP_API_KEY:
        raise ValueError(
            "Chưa cấu hình OPENWEATHERMAP_API_KEY. "
            "Vui lòng điền API key trong config.py hoặc .env, "
            "hoặc đổi WEATHER_PROVIDER=open_meteo để dùng miễn phí."
        )

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "lat": lat,
        "lon": lon,
        "appid": config.OPENWEATHERMAP_API_KEY,
        "units": "metric",
        "lang": "vi",
    }
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    weather_list = data.get("weather", [{}])
    description = weather_list[0].get("description", "Không xác định") if weather_list else "Không xác định"

    return {
        "lat": lat,
        "lon": lon,
        "temperature_c": data.get("main", {}).get("temp"),
        "windspeed_kmh": round((data.get("wind", {}).get("speed") or 0) * 3.6, 1),  # m/s -> km/h
        "humidity_percent": data.get("main", {}).get("humidity"),
        "precipitation_mm": data.get("rain", {}).get("1h", 0) if "rain" in data else 0,
        "description": description,
        "observed_at": data.get("dt"),
        "source": "openweathermap",
    }


def get_weather_at_point(lat, lon):
    """Lấy thời tiết hiện tại tại 1 điểm, theo nhà cung cấp đã cấu hình."""
    if config.WEATHER_PROVIDER == "openweathermap":
        return _fetch_openweathermap(lat, lon)
    return _fetch_open_meteo(lat, lon)


def _offset_point(lat, lon, distance_km, bearing_deg):
    """Tính tọa độ 1 điểm cách (lat, lon) một khoảng distance_km theo hướng bearing_deg."""
    R = 6371.0  # bán kính Trái Đất (km)
    bearing = math.radians(bearing_deg)
    lat1 = math.radians(lat)
    lon1 = math.radians(lon)

    lat2 = math.asin(
        math.sin(lat1) * math.cos(distance_km / R)
        + math.cos(lat1) * math.sin(distance_km / R) * math.cos(bearing)
    )
    lon2 = lon1 + math.atan2(
        math.sin(bearing) * math.sin(distance_km / R) * math.cos(lat1),
        math.cos(distance_km / R) - math.sin(lat1) * math.sin(lat2),
    )
    return math.degrees(lat2), math.degrees(lon2)


def get_nearby_weather(lat, lon, num_points=None, radius_km=None):
    """
    Lấy thời tiết tại vị trí hiện tại + một số điểm lân cận phân bố đều
    quanh vị trí đó (dạng vòng tròn), để hiển thị nhiều điểm trên bản đồ.
    """
    num_points = num_points or config.NEARBY_POINTS
    radius_km = radius_km or config.NEARBY_RADIUS_KM

    results = [get_weather_at_point(lat, lon)]
    results[0]["label"] = "Vị trí hiện tại"

    for i in range(num_points):
        bearing = (360.0 / num_points) * i
        plat, plon = _offset_point(lat, lon, radius_km, bearing)
        try:
            point_weather = get_weather_at_point(plat, plon)
            point_weather["label"] = f"Điểm lân cận {i + 1}"
            results.append(point_weather)
        except requests.RequestException:
            # Bỏ qua điểm lỗi, không làm crash cả danh sách
            continue

    return results

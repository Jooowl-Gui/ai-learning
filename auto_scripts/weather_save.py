import requests
from datetime import datetime

def get_weather(city):
    # 1. 城市名 -> 经纬度
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    geo_params = {"name": city, "count": 1, "language": "zh", "format": "json"}

    geo_resp = requests.get(geo_url, params=geo_params, timeout=10)
    geo_data = geo_resp.json()

    if "results" not in geo_data or len(geo_data["results"]) == 0:
        print(f"❌ 没找到城市：{city}")
        return

    place = geo_data["results"][0]
    lat = place["latitude"]
    lon = place["longitude"]
    city_name = place.get("name", city)

    # 2. 经纬度 -> 天气
    weather_url = "https://api.open-meteo.com/v1/forecast"
    weather_params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,wind_speed_10m",
        "timezone": "auto"
    }

    weather_resp = requests.get(weather_url, params=weather_params, timeout=10)
    weather_data = weather_resp.json()

    current = weather_data["current"]
    temp = current["temperature_2m"]
    wind = current["wind_speed_10m"]

    # 3. 打印到屏幕
    print(f"📍 {city_name} 当前气温：{temp}°C，风速：{wind} km/h")

    # 4. 追加保存到本地文件
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("weather_log.txt", "a", encoding="utf-8") as f:
        f.write(f"[{now}] {city_name} | 气温 {temp}°C | 风速 {wind} km/h\n")

    print("✅ 已追加记录到 weather_log.txt")


# 启动
city = input("请输入城市名（如 北京 / 上海 / Tokyo）：")
get_weather(city)
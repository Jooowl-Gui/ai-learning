import os
import requests
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# 1. 安全读取 ai-lab/.env 里的密钥
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not API_KEY:
    raise ValueError("❌ 没读到 DEEPSEEK_API_KEY，请检查 ai-lab/.env 文件")

client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.deepseek.com",
)


def get_weather(city):
    # 城市名 -> 经纬度
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    geo_params = {"name": city, "count": 1, "language": "zh", "format": "json"}
    geo_resp = requests.get(geo_url, params=geo_params, timeout=10)
    geo_data = geo_resp.json()

    if "results" not in geo_data or len(geo_data["results"]) == 0:
        print(f"❌ 没找到城市：{city}")
        return None

    place = geo_data["results"][0]
    lat = place["latitude"]
    lon = place["longitude"]
    city_name = place.get("name", city)

    # 经纬度 -> 当前天气
    weather_url = "https://api.open-meteo.com/v1/forecast"
    weather_params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,wind_speed_10m",
        "timezone": "auto",
    }
    weather_resp = requests.get(weather_url, params=weather_params, timeout=10)
    weather_data = weather_resp.json()

    current = weather_data["current"]
    return {
        "city": city_name,
        "temp": current["temperature_2m"],
        "wind": current["wind_speed_10m"],
    }


def ask_ai_for_advice(weather):
    prompt = (
        f"城市：{weather['city']}\n"
        f"当前气温：{weather['temp']}°C\n"
        f"风速：{weather['wind']} km/h\n"
        "请根据以上天气，用 2 到 3 句简短中文给出今天的穿衣和出行建议。"
    )

    response = client.chat.completions.create(
        model="deepseek-flash",
        messages=[
            {"role": "system", "content": "你是一个简洁实用的天气生活助手。"},
            {"role": "user", "content": prompt},
        ],
        stream=False,
    )
    return response.choices[0].message.content


# 启动
city = input("请输入城市名（如 北京 / 上海 / Tokyo）：")
weather = get_weather(city)

if weather:
    print(f"\n📍 {weather['city']}：{weather['temp']}°C，风速 {weather['wind']} km/h")
    print("\n🤖 DeepSeek 建议：")
    advice = ask_ai_for_advice(weather)
    print(advice)
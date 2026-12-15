import requests

def get_weather(city):
    # 1.免费公开天气 API：Open-Meteo
    # 先用地理编码接口把“城市名”转成经纬度
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    geo_params = {"name": city, "count": 1, "language" : "zh","format" : "json"}

    geo_resp = requests.get(geo_url, params=geo_params, timeout=10)
    geo_data = geo_resp.json()

    # 2.检查有没有找到城市
    if "results" not in geo_data or len(geo_data["results"]) == 0 :
        print(f"没找到城市：{city}")
        return

    place = geo_data["results"][0]
    lat = place["latitude"]
    lon = place["longitude"]
    city_name = place.get("name",city)

    # 3. 用经纬度查天气
    weather_url = "https://api.open-meteo.com/v1/forecast"
    weather_params ={
        "latitude" : lat,
        "longitude" : lon,
        "current": "temperature_2m,wind_speed_10m",
        "timezone" : "auto"
    }
    

    weather_resp = requests.get(weather_url,params=weather_params,timeout=10)
    weather_data = weather_resp.json()

    # 4. 从返回的 json (其实就是字典) 里取数据
    current = weather_data["current"]
    temp = current["temperature_2m"]
    wind = current["wind_speed_10m"]

    print(f"{city_name} 当前气温：{temp}°C,风速：{wind} km/h")

# 启动

city = input ("请输入城市名（如 北京 / 上海 / Tokyo):")
get_weather(city)


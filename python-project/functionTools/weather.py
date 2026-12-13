import re
import httpx

# Open-Meteo WMO weather_code → 中文描述
WEATHER_CODE_ZH = {
    0: "晴", 1: "大致晴朗", 2: "局部多云", 3: "阴",
    45: "雾", 48: "雾凇",
    51: "小毛毛雨", 53: "中毛毛雨", 55: "大毛毛雨",
    56: "冻毛毛雨", 57: "强冻毛毛雨",
    61: "小雨", 63: "中雨", 65: "大雨",
    66: "冻雨", 67: "强冻雨",
    71: "小雪", 73: "中雪", 75: "大雪", 77: "雪粒",
    80: "小阵雨", 81: "中阵雨", 82: "强阵雨",
    85: "小阵雪", 86: "大阵雪",
    95: "雷暴", 96: "雷暴伴小冰雹", 99: "雷暴伴大冰雹",
}


def clean_location(raw: str) -> str:
    """对模型抽出的地区名做轻量清洗。"""
    loc = raw.strip()
    loc = re.sub(r"(天气|气温|温度|怎么样|如何|情况|查询|查一下|的)$", "", loc)
    loc = loc.replace("市", "").replace("省", "")
    return loc.strip() or raw.strip()


def weather_desc(code: int) -> str:
    return WEATHER_CODE_ZH.get(code, f"未知天气({code})")


async def geocode_city(city: str) -> dict | None:
    """把城市名解析成坐标。失败返回 None。"""
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1, "language": "zh", "format": "json"},
        )
        resp.raise_for_status()
        data = resp.json()

    results = data.get("results")
    if not results:
        return None

    r = results[0]
    return {
        "lat": r["latitude"],
        "lon": r["longitude"],
        "name": r.get("name", city),
        "country": r.get("country", ""),
        "admin1": r.get("admin1", ""),
    }

async def fetch_raw_weather(city: str, day: str = "today") -> dict:
    """
    两步流程：地理编码 → 坐标查天气。
    支持今天（today）和未来（tomorrow / day_after_tomorrow）。
    """
    cleaned = clean_location(city)
    geo = await geocode_city(cleaned)
    if geo is None:
        return {"error": f"未找到地区：{city}"}

    async with httpx.AsyncClient(timeout=10.0) as client:
        if day == "today":
            resp = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": geo["lat"],
                    "longitude": geo["lon"],
                    "current": (
                        "temperature_2m,relative_humidity_2m,apparent_temperature,"
                        "weather_code,wind_speed_10m"
                    ),
                    "timezone": "auto",
                },
            )
            resp.raise_for_status()
            weather = resp.json()
            cur = weather["current"]
            
            return {
                "location": {
                    "query": city,
                    "name": geo["name"],
                    "country": geo["country"],
                    "admin1": geo["admin1"],
                    "latitude": geo["lat"],
                    "longitude": geo["lon"],
                },
                "day": "today",
                "current": {
                    "time": cur["time"],
                    "temperature_c": cur["temperature_2m"],
                    "apparent_temperature_c": cur["apparent_temperature"],
                    "humidity_percent": cur["relative_humidity_2m"],
                    "wind_speed_kmh": cur["wind_speed_10m"],
                    "weather_code": cur["weather_code"],
                    "description": weather_desc(cur["weather_code"]),
                },
            }
        else:
            # tomorrow 或 day_after_tomorrow
            idx = 1 if day == "tomorrow" else 2
            resp = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": geo["lat"],
                    "longitude": geo["lon"],
                    "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                    "forecast_days": 3,
                    "timezone": "auto",
                },
            )
            resp.raise_for_status()
            weather = resp.json()
            d = weather["daily"]
            
            return {
                "location": {
                    "query": city,
                    "name": geo["name"],
                    "country": geo["country"],
                    "admin1": geo["admin1"],
                    "latitude": geo["lat"],
                    "longitude": geo["lon"],
                },
                "day": day,
                "daily": {
                    "date": d["time"][idx],
                    "weather_code": d["weather_code"][idx],
                    "description": weather_desc(d["weather_code"][idx]),
                    "temperature_max_c": d["temperature_2m_max"][idx],
                    "temperature_min_c": d["temperature_2m_min"][idx],
                    "precipitation_probability_max": d["precipitation_probability_max"][idx],
                },
            }
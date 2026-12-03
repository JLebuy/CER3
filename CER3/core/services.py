from datetime import date, timedelta
from django.core.cache import cache
import requests

WEATHER_CODES = {
    0: "Despejado",
    1: "Mayormente despejado",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Niebla",
    48: "Niebla escarchada",
    51: "Llovizna ligera",
    53: "Llovizna moderada",
    55: "Llovizna intensa",
    61: "Lluvia débil",
    63: "Lluvia moderada",
    65: "Lluvia fuerte",
    71: "Nieve débil",
    80: "Chubascos",
    95: "Tormenta eléctrica",
}


def obtener_clima_actividad(actividad):
    fecha_act = actividad.fechaActividad
    if hasattr(fecha_act, "date"):
        fecha_act = fecha_act.date()

    hoy = date.today()
    limite = hoy + timedelta(days=14)

    if not (hoy <= fecha_act <= limite):
        return None

    lat = actividad.latitud
    lon = actividad.longitud
    if lat is None or lon is None:
        return None

    fecha_str = fecha_act.isoformat()
    cache_key = f"clima:{round(float(lat), 4)}:{round(float(lon), 4)}:{fecha_str}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": float(lat),
        "longitude": float(lon),
        "daily": "temperature_2m_max,temperature_2m_min,weather_code",
        "timezone": "auto",
        "start_date": fecha_str,
        "end_date": fecha_str,
    }

    try:
        resp = requests.get(url, params=params, timeout=5)
        resp.raise_for_status()
        daily = resp.json().get("daily", {})

        fechas = daily.get("time", [])
        if fecha_str not in fechas:
            return None

        idx = fechas.index(fecha_str)
        mins = daily.get("temperature_2m_min", [])
        maxs = daily.get("temperature_2m_max", [])
        codes = daily.get("weather_code", [])

        if idx >= len(mins) or idx >= len(maxs) or mins[idx] is None or maxs[idx] is None:
            return None

        codigo = codes[idx] if idx < len(codes) else None
        resultado = {
            "temp_min": mins[idx],
            "temp_max": maxs[idx],
            "condicion": WEATHER_CODES.get(codigo, "Condición no disponible"),
        }

        cache.set(cache_key, resultado, timeout=1800)
        return resultado

    except (requests.RequestException, ValueError, KeyError, TypeError):
        return None
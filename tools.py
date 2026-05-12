"""Tools (Function Calling) untuk PetaniBot: cuaca dan harga komoditas."""
from __future__ import annotations

import requests
from langchain_core.tools import tool

# --- Harga komoditas (data sample) ----------------------------------------
# Catatan: ini data sample untuk demo. Untuk produksi, integrasi ke API
# Panel Harga Pangan / SP2KP / scraping data resmi.
HARGA_SAMPLE_IDR_PER_KG = {
    "padi": 6500,
    "gabah": 6500,
    "beras": 13000,
    "jagung": 5200,
    "kedelai": 11000,
    "cabai merah": 45000,
    "cabai rawit": 60000,
    "bawang merah": 32000,
    "bawang putih": 35000,
    "kentang": 12000,
    "tomat": 8000,
    "kopi": 65000,
    "kakao": 55000,
    "kelapa sawit": 2800,
    "karet": 12000,
}


@tool
def cek_harga_pasar(komoditas: str) -> str:
    """Cek harga pasar komoditas pertanian per kilogram dalam Rupiah.

    Gunakan tool ini ketika user bertanya tentang harga jual padi, gabah, beras,
    jagung, cabai, bawang, kopi, atau komoditas pertanian lain.

    Args:
        komoditas: nama komoditas dalam bahasa Indonesia, contoh: "padi", "cabai merah".
    """
    q = komoditas.lower().strip()
    for key, price in HARGA_SAMPLE_IDR_PER_KG.items():
        if key in q or q in key:
            return (
                f"Harga sample {key.title()}: Rp{price:,}/kg. "
                "(Data demo - harga riil bisa cek di Panel Harga Pangan Nasional)"
            )
    daftar = ", ".join(HARGA_SAMPLE_IDR_PER_KG.keys())
    return f"Komoditas '{komoditas}' belum tersedia. Daftar tersedia: {daftar}."


# --- Cuaca via Open-Meteo (gratis, tanpa API key) -------------------------
WEATHER_CODES = {
    0: "cerah",
    1: "sebagian besar cerah",
    2: "berawan sebagian",
    3: "berawan",
    45: "berkabut",
    48: "berkabut beku",
    51: "gerimis ringan",
    53: "gerimis sedang",
    55: "gerimis lebat",
    61: "hujan ringan",
    63: "hujan sedang",
    65: "hujan lebat",
    80: "hujan rintik-rintik",
    81: "hujan deras",
    82: "hujan sangat deras",
    95: "badai petir",
    96: "badai petir + hujan es ringan",
    99: "badai petir + hujan es lebat",
}


@tool
def cek_cuaca(kota: str) -> str:
    """Cek prakiraan cuaca 3 hari ke depan untuk sebuah kota di Indonesia.

    Gunakan tool ini ketika user bertanya tentang cuaca, hujan, suhu, atau
    apakah aman untuk menyemprot pestisida / memanen / menanam.

    Args:
        kota: nama kota/kabupaten di Indonesia, contoh: "Bandung", "Sleman".
    """
    try:
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": kota, "count": 1, "language": "id", "country": "ID"},
            timeout=10,
        ).json()
    except Exception as e:
        return f"Gagal cek cuaca: {e}"

    if not geo.get("results"):
        return f"Lokasi '{kota}' tidak ditemukan. Coba nama yang lebih spesifik."

    loc = geo["results"][0]
    lat, lon = loc["latitude"], loc["longitude"]
    nama = loc.get("name", kota)

    try:
        forecast = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,weather_code",
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code",
                "timezone": "auto",
                "forecast_days": 3,
            },
            timeout=10,
        ).json()
    except Exception as e:
        return f"Gagal ambil prakiraan: {e}"

    current = forecast.get("current", {})
    daily = forecast.get("daily", {})

    lines = [f"Cuaca {nama}:"]
    if current:
        code = current.get("weather_code")
        kondisi = WEATHER_CODES.get(code, f"kode {code}")
        lines.append(f"- Saat ini: {current.get('temperature_2m')}°C, {kondisi}")

    dates = daily.get("time", [])
    for i, date in enumerate(dates):
        code = daily["weather_code"][i]
        kondisi = WEATHER_CODES.get(code, f"kode {code}")
        tmin = daily["temperature_2m_min"][i]
        tmax = daily["temperature_2m_max"][i]
        rain = daily["precipitation_sum"][i]
        lines.append(
            f"- {date}: {tmin}–{tmax}°C, {kondisi}, curah hujan {rain} mm"
        )
    return "\n".join(lines)


def get_all_tools():
    return [cek_harga_pasar, cek_cuaca]

import requests
import streamlit as st
from datetime import datetime
from collections import defaultdict
import folium
from streamlit_folium import st_folium

st.set_page_config(
    page_title="Rawalpindi Weather Broadcast",
    page_icon="🌦️",
    layout="wide"
)

# ---------------------------------------------------------
# ⚠️ APNI OpenWeather API KEY YAHAN PASTE KARO (chat mein nahi!)
# ---------------------------------------------------------
API_KEY = "125a5b6d13c092a8b6616631f27c81ce"

LATITUDE = 33.5651
LONGITUDE = 73.0169
CITY = "Rawalpindi, Pakistan"

PAKISTAN_CENTER = [30.3753, 69.3451]
PAKISTAN_ZOOM = 5

# Major Pakistani cities: (name, latitude, longitude)
PAKISTAN_CITIES = [
    ("Rawalpindi", 33.5651, 73.0169),
    ("Islamabad", 33.6844, 73.0479),
    ("Lahore", 31.5497, 74.3436),
    ("Karachi", 24.8607, 67.0011),
    ("Peshawar", 34.0151, 71.5249),
    ("Quetta", 30.1798, 66.9750),
    ("Multan", 30.1575, 71.5249),
    ("Faisalabad", 31.4504, 73.1350),
]

# Weather condition -> (emoji, gradient colors) mapping
CONDITION_STYLE = {
    "clear": ("☀️", "#FFB347", "#FFCC33"),
    "clouds": ("☁️", "#757F9A", "#D7DDE8"),
    "rain": ("🌧️", "#4B79A1", "#283E51"),
    "drizzle": ("🌦️", "#6DD5FA", "#2980B9"),
    "thunderstorm": ("⛈️", "#232526", "#414345"),
    "snow": ("❄️", "#E6DADA", "#274046"),
    "mist": ("🌫️", "#3E5151", "#DECBA4"),
    "fog": ("🌫️", "#3E5151", "#DECBA4"),
    "haze": ("🌫️", "#3E5151", "#DECBA4"),
}


def get_condition_style(main_condition):
    key = main_condition.lower()
    for k, v in CONDITION_STYLE.items():
        if k in key:
            return v
    return ("🌤️", "#56CCF2", "#2F80ED")


# ---------------------------------------------------------
# CUSTOM CSS — attractive styling
# ---------------------------------------------------------
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    .stApp {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 50%, #74b9ff 100%);
    }

    .hero-card {
        background: rgba(255, 255, 255, 0.12);
        backdrop-filter: blur(12px);
        border-radius: 24px;
        padding: 2.2rem;
        text-align: center;
        box-shadow: 0 8px 32px rgba(0,0,0,0.25);
        border: 1px solid rgba(255,255,255,0.2);
        margin-bottom: 1.5rem;
        color: white;
    }

    .hero-temp {
        font-size: 4.5rem;
        font-weight: 800;
        margin: 0;
        line-height: 1;
        text-shadow: 0 4px 12px rgba(0,0,0,0.3);
    }

    .hero-condition {
        font-size: 1.5rem;
        font-weight: 500;
        margin-top: 0.3rem;
        opacity: 0.95;
    }

    .hero-place {
        font-size: 1.1rem;
        font-weight: 600;
        letter-spacing: 1px;
        text-transform: uppercase;
        opacity: 0.85;
        margin-bottom: 0.5rem;
    }

    .metric-card {
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        border-radius: 16px;
        padding: 1.2rem;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.25);
        transition: transform 0.2s ease;
        color: white;
        height: 100%;
    }

    .metric-card:hover {
        transform: translateY(-4px);
    }

    .metric-icon {
        font-size: 1.8rem;
        margin-bottom: 0.3rem;
    }

    .metric-value {
        font-size: 1.6rem;
        font-weight: 700;
        margin: 0;
    }

    .metric-label {
        font-size: 0.85rem;
        opacity: 0.8;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .forecast-card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(8px);
        border-radius: 16px;
        padding: 1rem;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.2);
        color: white;
        margin-bottom: 0.8rem;
        transition: transform 0.2s ease;
    }

    .forecast-card:hover {
        transform: scale(1.03);
        background: rgba(255, 255, 255, 0.18);
    }

    .forecast-date {
        font-weight: 700;
        font-size: 1rem;
        margin-bottom: 0.2rem;
    }

    .forecast-icon {
        font-size: 2.2rem;
        margin: 0.3rem 0;
    }

    .forecast-condition {
        font-size: 0.85rem;
        opacity: 0.85;
        margin-bottom: 0.4rem;
        min-height: 2.2em;
    }

    .forecast-temp {
        font-size: 1.1rem;
        font-weight: 600;
    }

    .forecast-rain {
        font-size: 0.8rem;
        opacity: 0.8;
        margin-top: 0.2rem;
    }

    h1, h2, h3 {
        color: white !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }

    .stTabs [data-baseweb="tab"] {
        background: rgba(255,255,255,0.1);
        border-radius: 12px;
        color: white;
        padding: 10px 20px;
    }

    .stTabs [aria-selected="true"] {
        background: rgba(255,255,255,0.25) !important;
    }

    .stButton button {
        background: rgba(255,255,255,0.2);
        color: white;
        border: 1px solid rgba(255,255,255,0.3);
        border-radius: 12px;
        font-weight: 600;
    }

    .stButton button:hover {
        background: rgba(255,255,255,0.35);
        border: 1px solid rgba(255,255,255,0.5);
        color: white;
    }

    .caption-text {
        color: rgba(255,255,255,0.7);
        text-align: center;
        font-size: 0.85rem;
        margin-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data(ttl=600)
def get_current_weather(lat, lon):
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"lat": lat, "lon": lon, "appid": API_KEY, "units": "metric"}
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=600)
def get_forecast(lat, lon):
    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {"lat": lat, "lon": lon, "appid": API_KEY, "units": "metric"}
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=600)
def get_place_name(lat, lon):
    try:
        url = "https://api.openweathermap.org/geo/1.0/reverse"
        params = {"lat": lat, "lon": lon, "limit": 1, "appid": API_KEY}
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        if data:
            name = data[0].get("name", "")
            state = data[0].get("state", "")
            country = data[0].get("country", "")
            parts = [p for p in [name, state, country] if p]
            if parts:
                return ", ".join(parts)
    except Exception:
        pass
    return f"Location ({lat:.4f}, {lon:.4f})"


def build_daily_summary(forecast_data):
    days = defaultdict(lambda: {"temps": [], "conditions": [], "pop": []})
    for entry in forecast_data["list"]:
        date = entry["dt_txt"].split(" ")[0]
        days[date]["temps"].append(entry["main"]["temp"])
        days[date]["conditions"].append(entry["weather"][0]["main"])
        days[date]["pop"].append(entry.get("pop", 0) * 100)

    summary = []
    for date, values in days.items():
        summary.append({
            "date": date,
            "max": round(max(values["temps"]), 1),
            "min": round(min(values["temps"]), 1),
            "condition": max(set(values["conditions"]), key=values["conditions"].count),
            "rain_chance": round(max(values["pop"]), 0),
        })
    return summary


def show_weather_section(lat, lon, place_label):
    try:
        current = get_current_weather(lat, lon)
        forecast = get_forecast(lat, lon)

        main_condition = current["weather"][0]["main"]
        description = current["weather"][0]["description"].title()
        emoji, color1, color2 = get_condition_style(main_condition)

        # Hero card
        st.markdown(f"""
        <div class="hero-card" style="background: linear-gradient(135deg, {color1}66, {color2}66), rgba(255,255,255,0.12);">
            <div class="hero-place">📍 {place_label}</div>
            <div style="font-size: 4rem;">{emoji}</div>
            <div class="hero-temp">{current["main"]["temp"]:.1f}°C</div>
            <div class="hero-condition">{description}</div>
        </div>
        """, unsafe_allow_html=True)

        # Metric cards
        c1, c2, c3, c4 = st.columns(4)
        metrics = [
            (c1, "🌡️", f'{current["main"]["feels_like"]:.1f}°C', "Feels Like"),
            (c2, "💧", f'{current["main"]["humidity"]}%', "Humidity"),
            (c3, "💨", f'{current["wind"]["speed"]} m/s', "Wind Speed"),
            (c4, "☁️", f'{current["main"]["pressure"]} hPa', "Pressure"),
        ]
        for col, icon, value, label in metrics:
            with col:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-icon">{icon}</div>
                    <p class="metric-value">{value}</p>
                    <div class="metric-label">{label}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 📅 5-Day Forecast")

        daily_summary = build_daily_summary(forecast)
        cols = st.columns(len(daily_summary))

        for col, day in zip(cols, daily_summary):
            day_emoji, _, _ = get_condition_style(day["condition"])
            date_obj = datetime.strptime(day["date"], "%Y-%m-%d")
            date_display = date_obj.strftime("%a, %b %d")

            with col:
                st.markdown(f"""
                <div class="forecast-card">
                    <div class="forecast-date">{date_display}</div>
                    <div class="forecast-icon">{day_emoji}</div>
                    <div class="forecast-condition">{day["condition"]}</div>
                    <div class="forecast-temp">{day["max"]}° / {day["min"]}°</div>
                    <div class="forecast-rain">🌧️ {day["rain_chance"]}%</div>
                </div>
                """, unsafe_allow_html=True)

        update_time = datetime.fromtimestamp(current["dt"]).strftime("%Y-%m-%d %H:%M:%S")
        st.markdown(f'<div class="caption-text">Last updated: {update_time} | Source: OpenWeatherMap</div>', unsafe_allow_html=True)

    except requests.RequestException as e:
        st.error("Could not fetch weather data. Please check your internet connection or API key.")
        st.caption(f"Technical error: {e}")
    except Exception as e:
        st.error("Something went wrong while displaying the weather data.")
        st.caption(f"Technical error: {e}")


# ---------------------------------------------------------
# MAIN LAYOUT
# ---------------------------------------------------------
st.markdown("<h1 style='text-align:center;'>🌦️ Rawalpindi Weather Broadcast</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:rgba(255,255,255,0.8);'>Live weather, styled with love ✨</p>", unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

if API_KEY == "YOUR_API_KEY_HERE":
    st.warning("⚠️ Please paste your OpenWeather API key into the API_KEY variable in app.py first.")
else:
    tab1, tab2 = st.tabs(["📍 Rawalpindi (Default)", "🗺️ Click on Map"])

    with tab1:
        col_a, col_b, col_c = st.columns([4, 1, 4])
        with col_b:
            if st.button("🔄 Refresh"):
                st.cache_data.clear()
                st.rerun()
        show_weather_section(LATITUDE, LONGITUDE, CITY)

    with tab2:
        st.markdown("<p style='color:white; text-align:center;'>🗺️ Weather for major cities across Pakistan — click a marker for details.</p>", unsafe_allow_html=True)

        m = folium.Map(location=PAKISTAN_CENTER, zoom_start=PAKISTAN_ZOOM, tiles="OpenStreetMap")

        city_cards = []
        for city_name, city_lat, city_lon in PAKISTAN_CITIES:
            try:
                weather = get_current_weather(city_lat, city_lon)
                temp = weather["main"]["temp"]
                condition_main = weather["weather"][0]["main"]
                description = weather["weather"][0]["description"].title()
                emoji, _, _ = get_condition_style(condition_main)

                popup_html = f"""
                <div style="text-align:center; font-family:sans-serif;">
                    <b>{city_name}</b><br>
                    <span style="font-size:1.4rem;">{emoji}</span><br>
                    <b>{temp:.1f}°C</b><br>
                    {description}
                </div>
                """

                # Color marker by temperature
                if temp >= 35:
                    marker_color = "red"
                elif temp >= 25:
                    marker_color = "orange"
                elif temp >= 15:
                    marker_color = "green"
                else:
                    marker_color = "blue"

                folium.Marker(
                    [city_lat, city_lon],
                    popup=folium.Popup(popup_html, max_width=180),
                    tooltip=f"{city_name}: {temp:.1f}°C {emoji}",
                    icon=folium.Icon(color=marker_color, icon="cloud"),
                ).add_to(m)

                city_cards.append({
                    "name": city_name, "temp": temp, "emoji": emoji, "condition": description
                })
            except Exception:
                continue

        st_folium(m, height=450, key="pakistan_cities_map")

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 🏙️ Cities at a Glance")

        if city_cards:
            cols = st.columns(len(city_cards))
            for col, city in zip(cols, city_cards):
                with col:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-icon">{city['emoji']}</div>
                        <p class="metric-value">{city['temp']:.1f}°C</p>
                        <div class="metric-label">{city['name']}</div>
                    </div>
                    """, unsafe_allow_html=True)
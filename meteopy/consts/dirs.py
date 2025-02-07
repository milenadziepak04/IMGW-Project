from __future__ import annotations

from pathlib import Path

ROOT_URL = "https://danepubliczne.imgw.pl/data/dane_pomiarowo_obserwacyjne/dane_meteorologiczne/dobowe/klimat"

# Ścieżki lokalne w projekcie
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
DOWNLOADED_DIR = DATA_DIR / "downloaded"
SEPARATED_DIR = DATA_DIR / "separated"
ALL_STATIONS_DIR = DATA_DIR / "all_stations"
CHARTS_DIR = BASE_DIR / "charts"
STATISTICS_DIR = BASE_DIR / "statistics"


# Tworzenie katalogów, jeśli nie istnieją
DATA_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)
DOWNLOADED_DIR.mkdir(parents=True, exist_ok=True)
SEPARATED_DIR.mkdir(parents=True, exist_ok=True)
CHARTS_DIR.mkdir(parents=True, exist_ok=True)
ALL_STATIONS_DIR.mkdir(parents=True, exist_ok=True)
STATISTICS_DIR.mkdir(parents=True, exist_ok=True)

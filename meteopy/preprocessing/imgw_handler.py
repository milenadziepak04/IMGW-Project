from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
import pandas as pd

from meteopy.consts.dirs import ALL_STATIONS_DIR, DOWNLOADED_DIR, SEPARATED_DIR
from meteopy.consts.lists import *
from meteopy.utils.logging import get_logger

# Konfiguracja logowania
_logger = get_logger(__name__)


class IMGWDataHandler:
    """Klasa obsługująca przetwarzanie i podział danych meteorologicznych IMGW."""

    def __init__(self) -> None:
        self.logger = _logger
        self.station_list: list[str] = []
        self.current_period: str = None
        self.main_folder: str | None = None

    def process_data(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Przetwarza dane meteorologiczne, uzupełniając brakujące wartości.

        Args:
            dataframe (pd.DataFrame): DataFrame zawierający dane meteorologiczne.

        Returns:
            pd.DataFrame: Przetworzone dane.

        """
        self.logger.info("Rozpoczynam przetwarzanie danych.")
        for number_of_data_column in range(len(DATA_COLUMNS)):
            try:
                mean_d = dataframe[dataframe[STATUS_COLUMNS[number_of_data_column]] != 8.0][
                    DATA_COLUMNS[number_of_data_column]
                ].mean()
                dataframe[DATA_COLUMNS[number_of_data_column]] = dataframe.apply(
                    lambda row: row[DATA_COLUMNS[number_of_data_column]]
                    if row[STATUS_COLUMNS[number_of_data_column]] != 8
                    else mean_d,
                    axis=1,
                )
            except Exception as e:
                self.logger.error(f"Błąd podczas przetwarzania kolumny {DATA_COLUMNS[number_of_data_column]}: {e}")

        dataframe["Rodzaj opadu [S/W]"] = dataframe["Rodzaj opadu [S/W]"].replace({
            "0": "Brak rodzaju opadu",
            0: "Brak rodzaju opadu",
        })
        self.logger.info("Przetwarzanie danych zakończone.")
        return dataframe

    def divide_downloaded(self, file1: str, file2: str) -> None:
        """Łączy i dzieli pliki CSV zawierające dane meteorologiczne.

        Args:
            file1 (str): Nazwa pierwszego pliku CSV.
            file2 (str): Nazwa drugiego pliku CSV.

        """
        try:
            data1 = pd.read_csv(
                os.path.join(DOWNLOADED_DIR, f"{file1}.csv"), encoding="latin1", header=None, names=COLUMNS_FILE1
            )
            data2 = pd.read_csv(
                os.path.join(DOWNLOADED_DIR, f"{file2}.csv"), encoding="latin1", header=None, names=COLUMNS_FILE2
            )
            self.logger.info("Pliki CSV zostały wczytane poprawnie.")
        except FileNotFoundError as e:
            self.logger.error(f"Nie znaleziono pliku: {e}")
            return
        except Exception as e:
            self.logger.error(f"Błąd podczas wczytywania plików CSV: {e}")
            return

        merged_data = pd.merge(data1, data2, on=["Kod stacji", "Nazwa stacji", "Rok", "Miesiąc", "Dzień"])
        merged_data.fillna(0, inplace=True)
        merged_data = self.process_data(merged_data)

        try:
            merged_data["Data"] = pd.to_datetime(
                merged_data[["Rok", "Miesiąc", "Dzień"]].rename(
                    columns={"Rok": "year", "Miesiąc": "month", "Dzień": "day"}
                )
            )
        except Exception as e:
            self.logger.error(f"Błąd podczas konwersji dat: {e}")
            return

        merged_folder = os.path.join(ALL_STATIONS_DIR, file2[4:])
        os.makedirs(merged_folder, exist_ok=True)
        merged_data_filename = os.path.join(merged_folder, "all_stations.csv")
        merged_data.to_csv(merged_data_filename, index=False)
        self.logger.info(f"Połączone dane zapisano w {merged_data_filename}")

        main_folder = os.path.join(SEPARATED_DIR, file2[4:])
        os.makedirs(main_folder, exist_ok=True)
        self.current_period = file2[4:]
        self.main_folder = main_folder

        replace_dict = {"£": "Ł", "¥": "Ą", "Ñ": "Ń", "Ê": "Ę", "¯": "Ż", "": "Ś", "Æ": "Ć", "": "Ź"}

        def replace_special_chars(s: str) -> str:
            for old, new in replace_dict.items():
                s = s.replace(old, new)
            return s

        for station_name, station_data in merged_data.groupby("Nazwa stacji"):
            station_name = replace_special_chars(station_name)
            station_filename = os.path.join(main_folder, f"{station_name}.csv")
            try:
                station_data.to_csv(station_filename, index=False)
                self.logger.info(f"Zapisano dane stacji: {station_filename}")
                self.station_list.append(station_name.lower())
            except Exception as e:
                self.logger.error(f"Błąd zapisu pliku {station_filename}: {e}")
                continue

        self.logger.info("Podział danych zakończony.")

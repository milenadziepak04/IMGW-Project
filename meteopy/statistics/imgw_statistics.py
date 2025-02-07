from __future__ import annotations

import os

import pandas as pd

from meteopy.consts.dirs import SEPARATED_DIR, STATISTICS_DIR
from meteopy.consts.lists import DATA_COLUMNS
from meteopy.utils.logging import get_logger

_logger = get_logger(__name__)


class IMGWStatistics:
    def __init__(self, station_list: list[str], output_dir: str):
        """Klasa do obliczania statystyk meteorologicznych.

        :param station_list: Lista nazw stacji meteorologicznych
        :param output_dir: Ścieżka do katalogu, gdzie zapisywane będą pliki z wynikami

        """
        self.logger = _logger
        self.station_list = station_list
        self.output_dir = output_dir
        self.filepath = [f"{SEPARATED_DIR}/{self.output_dir}/{station.upper()}.csv" for station in self.station_list]
        os.makedirs(os.path.join(STATISTICS_DIR, self.output_dir), exist_ok=True)
        self.logger.info(f"Utworzono katalog statystyk: {STATISTICS_DIR}/{self.output_dir}")

    def calculate_correlation(self, station: str, data: pd.DataFrame) -> None:
        """Oblicza współczynniki korelacji między parametrami meteorologicznymi.

        :param station: Nazwa stacji meteorologicznej (string)
        :param data: DataFrame zawierający dane meteorologiczne

        """
        try:
            df = pd.DataFrame(data)
            selected_columns = df[DATA_COLUMNS]
            correlation_matrix = selected_columns.corr().fillna(0)

            correlation_filepath = f"{STATISTICS_DIR}/{self.output_dir}/matrix_korelacji_{station}.csv"
            correlation_matrix.to_csv(correlation_filepath)
            self.logger.info(f"Zapisano macierz korelacji dla stacji {station} do pliku: {correlation_filepath}")
        except Exception as e:
            self.logger.error(f"Błąd podczas obliczania korelacji dla stacji {station}: {e}")

    def calculate_basic_stats(self, parameter: str) -> None:
        """Oblicza podstawowe statystyki dla wybranego parametru.

        :param parameter: Nazwa kolumny zawierającej dane do analizy

        """
        for file_path, station in zip(self.filepath, self.station_list, strict=False):
            try:
                df = pd.read_csv(file_path)
                self.logger.info(f"Wczytano dane dla stacji: {station} z pliku {file_path}")

                if parameter not in df.columns:
                    self.logger.warning(f"Kolumna {parameter} nie istnieje w danych dla stacji {station}. Pomijanie.")
                    continue

                stats = {
                    "mean": df[parameter].mean(),
                    "median": df[parameter].median(),
                    "std": df[parameter].std(),
                    "q1": df[parameter].quantile(0.25),
                    "q3": df[parameter].quantile(0.75),
                    "min": df[parameter].min(),
                    "max": df[parameter].max(),
                }

                stats_df = pd.DataFrame([stats])
                output_path = (
                    f"{STATISTICS_DIR}/{self.output_dir}/proste_dane_{parameter.replace('[m/s]', '')}_{station}.csv"
                )
                stats_df.to_csv(output_path, index=False)
                self.logger.info(f"Zapisano podstawowe statystyki do pliku: {output_path}")

                self.calculate_correlation(station, df)
            except Exception as e:
                self.logger.error(f"Błąd podczas obliczania statystyk dla {station}: {e}")

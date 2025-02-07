from __future__ import annotations

import os

import matplotlib.pyplot as plt
import pandas as pd
from meteopy.consts.dirs import ALL_STATIONS_DIR, CHARTS_DIR
from meteopy.consts.lists import DATA_COLUMNS
from sklearn.linear_model import LinearRegression

from meteopy.utils.logging import get_logger

_logger = get_logger(__name__)


class IMGWSimpleForecaster:
    def __init__(self) -> None:
        """Klasa do przewidywania wartości meteorologicznych za pomocą regresji liniowej."""
        self.model = LinearRegression()
        self.logger = _logger

    def linear_regression_forecast(self, output_folder: str) -> None:
        """Tworzy model regresji liniowej do prognozowania wartości meteorologicznych na podstawie danych historycznych
        i zapisuje wykresy prognoz.

        Args:
            output_folder (str): Nazwa folderu zawierającego dane historyczne.

        Returns:
            None

        """
        self.logger.info(f"Rozpoczynam prognozowanie dla folderu: {output_folder}")
        os.makedirs(os.path.join(CHARTS_DIR, output_folder, "prognoses"), exist_ok=True)

        try:
            # Wczytanie danych historycznych
            data_path = os.path.join(ALL_STATIONS_DIR, output_folder, "all_stations.csv")
            historical_data = pd.read_csv(data_path)
            self.logger.info(f"Wczytano dane historyczne z: {data_path}")
        except FileNotFoundError:
            self.logger.error(f"Nie znaleziono pliku: {data_path}")
            return
        except Exception as e:
            self.logger.error(f"Błąd podczas wczytywania danych: {e}")
            return

        # Konwersja kolumny 'Data' na typ datetime
        try:
            historical_data["Data"] = pd.to_datetime(historical_data["Data"])
        except Exception as e:
            self.logger.error(f"Błąd konwersji kolumny 'Data': {e}")
            return

        # Tworzenie przedziału dat dla 2025 roku
        start_date_2025 = pd.to_datetime("2025-01-01")
        dates_2025 = pd.date_range(start=start_date_2025, periods=365, freq="D")

        # Obliczanie liczby dni od najmniejszej daty w danych historycznych
        historical_data["Days"] = (historical_data["Data"] - historical_data["Data"].min()).dt.days
        days_2025 = (dates_2025 - historical_data["Data"].min()).days

        # Tworzenie DataFrame dla prognozy na 2025 rok
        forecast_data = pd.DataFrame({"Days": days_2025, "Data": dates_2025})

        for column in DATA_COLUMNS:
            self.logger.info(f"Przetwarzanie kolumny: {column}")
            try:
                # Dane wejściowe (X) i wyjściowe (y) dla modelu
                X = historical_data[["Days"]]
                y = historical_data[column]

                # Sprawdzenie, czy kolumna zawiera wartości numeryczne
                if not pd.api.types.is_numeric_dtype(y):
                    self.logger.warning(f"Pominięto kolumnę {column} - zawiera nienumeryczne wartości.")
                    continue

                # Trenowanie modelu regresji liniowej
                self.model.fit(X, y)

                # Predykcja dla danych historycznych
                forecast_historical = self.model.predict(X)

                # Tworzenie wykresu dopasowania modelu dla danych historycznych
                plt.figure(figsize=(10, 6))
                plt.scatter(historical_data["Days"], y, color="blue", label="Dane historyczne")
                plt.plot(historical_data["Days"], forecast_historical, color="red", label="Model regresji")
                plt.title(f"Dopasowanie modelu regresji dla {column}")
                plt.xlabel("Dni od początku danych")
                plt.ylabel(column)
                plt.legend()
                historical_plot_path = os.path.join(
                    CHARTS_DIR, output_folder, "prognoses", f"{column.replace('[m/s]', '')}_historical_fit_plot.png"
                )
                plt.savefig(historical_plot_path)
                plt.close()
                self.logger.info(f"Wykres dopasowania zapisano: {historical_plot_path}")

                # Predykcja dla 2025 roku
                forecast_2025 = self.model.predict(forecast_data[["Days"]])
                forecast_data[column] = forecast_2025

                # Tworzenie wykresu prognozy na 2025 rok
                plt.figure(figsize=(10, 6))
                plt.plot(forecast_data["Data"], forecast_2025, color="green", label="Prognoza 2025")
                plt.title(f"Prognoza na 2025 rok dla {column}")
                plt.xlabel("Data")
                plt.ylabel(column)
                plt.legend()
                forecast_plot_path = os.path.join(
                    CHARTS_DIR, output_folder, "prognoses", f"{column.replace('[m/s]', '')}_forecast_2025_plot.png"
                )
                plt.savefig(forecast_plot_path)
                plt.close()
                self.logger.info(f"Wykres prognozy zapisano: {forecast_plot_path}")
            except Exception as e:
                self.logger.error(f"Błąd przetwarzania kolumny {column}: {e}")
                continue

        self.logger.info(f"Prognozowanie zakończone dla folderu: {output_folder}")

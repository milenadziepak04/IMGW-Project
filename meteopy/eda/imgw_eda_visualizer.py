from __future__ import annotations

import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from meteopy.consts.dirs import CHARTS_DIR
from meteopy.consts.lists import DATA_COLUMNS
from meteopy.utils.logging import get_logger

_logger = get_logger(__name__)


class IMGWDataVisualizer:
    """Klasa do wizualizacji danych meteorologicznych.

    Pozwala na wybór stacji, parametrów pomiarowych oraz generowanie wykresów szeregów czasowych i rozkładów danych.

    """

    def __init__(self, output_dir: str, station_list: list[str]):
        """Inicjalizuje klasę, ustawiając katalog wyjściowy oraz listę dostępnych stacji.

        :param output_dir: Folder, do którego będą zapisywane wykresy.
        :param station_list: Lista dostępnych stacji meteorologicznych.

        """
        self.station_list = station_list
        self.period = output_dir
        self.output_dir = os.path.join(CHARTS_DIR, output_dir)
        self.userlist: list[str] = []
        self.number_of_measurement: int | None = None
        self.measurement: str | None = None
        self.logger = _logger

        os.makedirs(self.output_dir, exist_ok=True)
        self.logger.info(f"Katalog wynikowy utworzony: {self.output_dir}")

    def select_stations(self) -> None:
        """Pozwala użytkownikowi wybrać stacje meteorologiczne do analizy.

        Jeśli użytkownik nie wybierze żadnej stacji, automatycznie zostaną wybrane wszystkie.

        """
        self.logger.info("Rozpoczęcie wyboru stacji meteorologicznych.")

        print("Dostępne stacje meteorologiczne:")
        for i, station in enumerate(self.station_list, 1):
            print(f"{i}. {station}")

        while True:
            user_input = input("Podaj nazwę stacji (lub 'koniec', aby zakończyć): ")

            if user_input.lower() == "koniec":
                if not self.userlist:
                    self.logger.warning("Nie wybrano żadnej stacji, załadowane zostaną wszystkie.")
                    self.userlist = self.station_list
                break
            if user_input in self.station_list:
                if user_input not in self.userlist:
                    self.userlist.append(user_input)
                    self.logger.info(f"Dodano stację: {user_input}")
                else:
                    self.logger.warning(f"Stacja {user_input} jest już na liście.")
            else:
                self.logger.error("Niepoprawna nazwa stacji.")

        self.logger.info(f"Wybrane stacje: {self.userlist}")

    def select_measurement(self) -> None:
        """Pozwala użytkownikowi wybrać parameter pomiarowy do analizy."""
        print("Dostępne pomiary:")
        for i, measurement in enumerate(DATA_COLUMNS, 1):
            print(f"{i}. {measurement}")

        while True:
            user_input = input("Wybierz number pomiaru: ")
            try:
                selected_measurement = DATA_COLUMNS[int(user_input) - 1]
                self.number_of_measurement = int(user_input)
                self.measurement = selected_measurement
                self.logger.info(f"Wybrano pomiar: {selected_measurement}")
                break
            except (ValueError, IndexError):
                self.logger.error("Nieprawidłowy wybór. Spróbuj ponownie.")

    def plot_time_series(self, data_folder: str) -> None:
        """Tworzy wykres szeregów czasowych dla wybranego parametru dla wybranych stacji.

        :param data_folder: Folder zawierający pliki CSV z danymi pomiarowymi.

        """
        plot_folder = os.path.join(self.output_dir, "timeseries")
        os.makedirs(plot_folder, exist_ok=True)

        for station in self.userlist:
            file_path = os.path.join(data_folder, f"{station.upper()}.csv")
            station_data = pd.read_csv(file_path)

            if station_data.shape[0] > 100:
                station_data = station_data.iloc[::10]

            plt.figure(figsize=(10, 6))
            plt.plot(station_data["Data"], station_data[self.measurement], label=f"Stacja {station.upper()}")
            plt.title(f"Szereg czasowy - {self.measurement} {station.upper()}")
            plt.xlabel("Data")
            plt.ylabel(self.get_y_label())
            plt.xticks(rotation=45)
            plt.legend()

            output_file = os.path.join(plot_folder, f"{self.measurement.replace('[m/s]', '')}_{station}.png")
            plt.savefig(output_file)
            plt.close()
            self.logger.info(f"Zapisano wykres: {output_file}")

            self.plot_distribution(station_data, self.measurement, station)

    def plot_distribution(self, dataframe: pd.DataFrame, column: str, station: str) -> None:
        """Tworzy histogram i wykres pudełkowy dla wybranego parametru."""
        for plot_type in ["histogram", "boxplot"]:
            plot_folder = os.path.join(self.output_dir, plot_type)
            os.makedirs(plot_folder, exist_ok=True)

            plt.figure(figsize=(10, 6))
            if plot_type == "histogram":
                sns.histplot(dataframe[column], kde=True)
            else:
                sns.boxplot(x=dataframe[column])

            plt.title(f"{plot_type.capitalize()} - {column}")
            plt.xlabel(column)
            plt.ylabel("Liczność" if plot_type == "histogram" else "")

            output_file = os.path.join(plot_folder, f"{column.replace('[m/s]', '')}_{station}_{plot_type}.png")
            plt.savefig(output_file)
            plt.close()
            self.logger.info(f"Zapisano {plot_type}: {output_file}")

    def get_y_label(self) -> str:
        """Zwraca odpowiednią jednostkę dla danego pomiaru."""
        if self.number_of_measurement is None:
            return ""
        y_labels = {
            1: "Temperatura [°C]",
            5: "Temperatura [°C]",
            6: "Temperatura [°C]",
            7: "Temperatura [°C]",
            2: "Wilgotność względna [%]",
            3: "Prędkość wiatru [m/s]",
            4: "Dobowe zachmurzenie [oktanty]",
            8: "Suma opadów [mm]",
            9: "Wysokość pokrywy śnieżnej [cm]",
        }
        return y_labels.get(self.number_of_measurement, "")

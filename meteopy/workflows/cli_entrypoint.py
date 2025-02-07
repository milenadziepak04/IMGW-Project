from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))


import typer

from meteopy.consts.dirs import ROOT_URL, SEPARATED_DIR
from meteopy.data_fetchers.imgw_fetcher import IMGWDataFetcher
from meteopy.eda.imgw_eda_visualizer import IMGWDataVisualizer
from meteopy.forecasting.imgw_simple_forecaster import IMGWSimpleForecaster
from meteopy.preprocessing.imgw_handler import IMGWDataHandler
from meteopy.statistics.imgw_statistics import IMGWStatistics

app = typer.Typer()


def download_data() -> tuple[str, str]:
    DataFetcher = IMGWDataFetcher()

    DataFetcher.fetch()
    if "_" in DataFetcher.przedzial:
        DataFetcher.download_file(f"{ROOT_URL}//{DataFetcher.przedzial}//{DataFetcher.rok_lub_miesiac}_k.zip")
        # k_d_1951
        Filename1 = f"k_d_t_{DataFetcher.rok_lub_miesiac}"
        Filename2 = f"k_d_{DataFetcher.rok_lub_miesiac}"
    else:
        DataFetcher.download_file(
            f"{ROOT_URL}//{DataFetcher.przedzial}//{DataFetcher.przedzial}_{DataFetcher.rok_lub_miesiac}_k.zip"
        )
        Filename1 = f"k_d_t_{DataFetcher.rok_lub_miesiac}_{DataFetcher.przedzial}"
        Filename2 = f"k_d_{DataFetcher.rok_lub_miesiac}_{DataFetcher.przedzial}"
    return Filename1, Filename2


def generate_basic_summary() -> tuple[IMGWDataVisualizer, str]:
    Filename1, Filename2 = download_data()
    Output_folder = Filename2[4:]
    Separated_data_path = f"{SEPARATED_DIR}\\{Output_folder}"

    ProcessingIMGW = IMGWDataHandler()
    ProcessingIMGW.divide_downloaded(Filename1, Filename2)

    EdaVisualizer = IMGWDataVisualizer(Output_folder, ProcessingIMGW.station_list)
    EdaVisualizer.select_stations()
    EdaVisualizer.select_measurement()
    EdaVisualizer.plot_time_series(Separated_data_path)
    return EdaVisualizer, Output_folder


def run_full_analysis() -> None:
    EdaVisualizer, Output_folder = generate_basic_summary()
    StatisticsObject = IMGWStatistics(EdaVisualizer.userlist, Output_folder)
    StatisticsObject.calculate_basic_stats(EdaVisualizer.measurement)

    Forecaster = IMGWSimpleForecaster()
    Forecaster.linear_regression_forecast(Output_folder)


@app.command()
def full():
    """Wykonaj pełną analizę danych."""
    run_full_analysis()


@app.command()
def download():
    """Pobierz dane z podanego URL."""
    download_data()


@app.command()
def basic():
    """Wygeneruj podstawowe statystyki dla danych."""
    generate_basic_summary()


if __name__ == "__main__":
    app()

from __future__ import annotations

from unittest.mock import patch

import pandas as pd
import pytest

from meteopy.preprocessing.imgw_handler import IMGWDataHandler


@pytest.fixture
def handler():
    return IMGWDataHandler()


@pytest.fixture
def test_dataframes():
    data1 = pd.DataFrame({
        "Kod stacji": ["249180010", "249180010"],
        "Nazwa stacji": ["PSZCZYNA", "PSZCZYNA"],
        "Rok": [2003, 2003],
        "Miesiąc": [1, 1],
        "Dzień": [1, 2],
        "Średnia dobowa temperatura [°C]": [-6.4, 4.2],
        "Status pomiaru TEMP": ["", ""],
        "Średnia dobowa wilgotność względna [%]": [-16.2, -15.7],
        "Status pomiaru WLGS": ["", ""],
        "Średnia dobowa prędkość wiatru [m/s]": [-13.6, -1.2],
        "Status pomiaru FWS": ["", ""],
        "Średnie dobowe zachmurzenie ogólne [oktanty]": [-24.2, -21.2],
        "Status pomiaru NOS": ["", ""],
    })

    data2 = pd.DataFrame({
        "Kod stacji": ["249180010", "249180010"],
        "Nazwa stacji": ["PSZCZYNA", "PSZCZYNA"],
        "Rok": [2003, 2003],
        "Miesiąc": [1, 1],
        "Dzień": [1, 2],
        "Maksymalna temperatura dobowa [°C]": [-13.6, -1.2],
        "Status pomiaru TMAX": ["", ""],
        "Minimalna temperatura dobowa [°C]": [0.0, 0.0],
        "Status pomiaru TMIN": ["8", "8"],
        "Średnia temperatura dobowa [°C]": [1.7, 2.7],
        "Status pomiaru STD": ["", ""],
        "Temperatura minimalna przy gruncie [°C]": [1.0, 7.7],
        "Status pomiaru TMIN_G": ["", ""],
        "Suma dobowa opadów [mm]": [0.0, 10.7],
        "Status pomiaru SMDB": ["9", ""],
        "Rodzaj opadu [S/W]": ["W", ""],
        "Wysokość pokrywy śnieżnej [cm]": [4, ""],
        "Status pomiaru PKSN": ["", ""],
    })

    return data1, data2


@patch("pandas.read_csv")
@patch("pandas.DataFrame.to_csv")
@patch("os.makedirs")
def test_divide_downloaded(mock_makedirs, mock_to_csv, mock_read_csv, handler, test_dataframes):
    data1, data2 = test_dataframes
    mock_read_csv.side_effect = [data1, data2]

    handler.divide_downloaded("file1", "file2")

    mock_makedirs.assert_called()
    assert mock_to_csv.call_count > 1

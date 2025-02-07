from __future__ import annotations

import sys
from pathlib import Path

# Dodanie folderu projektu do sys.path
sys.path.append(str(Path(__file__).resolve().parent.parent))

import zipfile

import requests

from meteopy.consts.dirs import DOWNLOADED_DIR
from meteopy.utils.logging import get_logger

_logger = get_logger(__name__)


class IMGWDataFetcher:
    def __init__(self) -> None:
        self.logger = _logger

    MOZLIWE_PRZEDZIALY = [
        "1951_1955",
        "1956_1960",
        "1961_1965",
        "1966_1970",
        "1971_1975",
        "1976_1980",
        "1981_1985",
        "1986_1990",
        "1991_1995",
        "1996_2000",
        "2001",
        "2002",
        "2003",
        "2004",
        "2005",
        "2006",
        "2007",
        "2008",
        "2009",
        "2010",
        "2011",
        "2012",
        "2013",
        "2014",
        "2015",
        "2016",
        "2017",
        "2018",
        "2019",
        "2020",
        "2021",
        "2022",
        "2023",
        "2024",
    ]

    MOZLIWE_MIESIACE = [f"{i:02d}" for i in range(1, 13)]

    def fetch(self) -> None:
        """Pozwala użytkownikowi wybrać rok lub przedział lat, dla których zostaną pobrane dane.

        Funkcja obsługuje zarówno pojedyncze lata (2001-2024), jak i przedziały pięcioletnie (1951-2000).
        Dla przedziałów lat użytkownik wybiera konkretny rok, a dla pojedynczych lat wybiera miesiąc.

        **Brak argumentów wejściowych.**

        **Działanie funkcji:**
        1. Użytkownik podaje rok lub przedział czasowy.
        2. Jeśli wybrany został przedział lat, użytkownik musi podać konkretny rok z tego przedziału.
        3. Jeśli wybrany został pojedynczy rok (2001-2024), użytkownik musi podać miesiąc (01-12).
        4. Wybrane wartości są zapisywane do `self.przedzial` i `self.rok_lub_miesiac`.
        5. Funkcja obsługuje błędne dane wejściowe, prosząc o ponowną próbę.

        **Zmienna instancji:**
        - `self.przedzial` — wybrany przedział lat lub pojedynczy rok.
        - `self.rok_lub_miesiac` — wybrany rok (jeśli wybrano przedział) lub miesiąc (jeśli wybrano rok).

        **Obsługa błędów:**
        - Jeśli użytkownik poda niepoprawny rok/przedział lub miesiąc, funkcja poprosi o ponowny wybór.
        - Obsługuje błędy `requests.RequestException`, logując problem.

        **Przykłady użycia:**
        ```
        fetch()  # użytkownik wybiera rok/przedział i następnie miesiąc/rok
        ```

        """
        try:
            self.przedzial = self._wybierz_przedzial()

            if "_" in self.przedzial:
                self.rok_lub_miesiac = self._wybierz_rok_z_przedzialu(self.przedzial)
            else:
                self.rok_lub_miesiac = self._wybierz_miesiac()

            self.logger.info(f"Pobieranie danych dla: {self.przedzial}, {self.rok_lub_miesiac}")

        except Exception as e:
            self.logger.error(f"Błąd podczas fetchowania danych: {e}")

    def _wybierz_przedzial(self) -> str:
        """Pozwala użytkownikowi wybrać przedział lat lub rok."""
        while True:
            rok = input(f"Podaj rok/przedział.\n Możliwe lata: {', '.join(self.MOZLIWE_PRZEDZIALY)}\n")
            if rok in self.MOZLIWE_PRZEDZIALY:
                self.logger.info(f"Wybrano poprawny rok/przedział: {rok}")
                return rok
            self.logger.warning("Podany rok jest nieprawidłowy. Spróbuj ponownie.")

    def _wybierz_rok_z_przedzialu(self, przedzial: str) -> str:
        """Dla wybranego przedziału pozwala użytkownikowi wybrać konkretny rok."""
        start, end = map(int, przedzial.split("_"))
        mozliwe_lata = [str(r) for r in range(start, end + 1)]

        while True:
            rok = input(f"Podaj rok.\n Możliwe opcje: {', '.join(mozliwe_lata)}\n")
            if rok in mozliwe_lata:
                self.logger.info(f"Wybrano poprawny rok: {rok}")
                return rok
            self.logger.warning("Podany rok jest nieprawidłowy. Spróbuj ponownie.")

    def _wybierz_miesiac(self) -> str:
        """Pozwala użytkownikowi wybrać miesiąc dla danego roku."""
        while True:
            miesiac = input("Podaj miesiąc (np. 01 dla stycznia): ")
            if miesiac in self.MOZLIWE_MIESIACE:
                self.logger.info(f"Wybrano poprawny miesiąc: {miesiac}")
                return miesiac
            self.logger.warning("Podany miesiąc jest nieprawidłowy. Spróbuj ponownie.")

    def download_file(self, url: str, unzip: bool = True) -> None:
        """Pobiera plik z podanego adresu URL i zapisuje go w odpowiednim katalogu. Jeśli plik jest archiwum ZIP i
        parameter `unzip` jest ustawiony na `True`, plik zostanie wypakowany.

        Args:
            url (str): Address URL pliku do pobrania.
            unzip (bool, opcjonalnie): Czy plik ma być automatycznie wypakowany po pobraniu. Domyślnie `True`.

        Działanie:
        1. Sprawdza, czy plik już istnieje. Jeśli tak, pomija pobieranie.
        2. Pobiera plik z podanego URL.
        3. Zapisuje plik w katalogu `DOWNLOADED_DIR`, w podkatalogu odpowiadającym przedostatniemu elementowi ścieżki URL.
        4. Jeśli plik jest archiwum ZIP i parameter `unzip` jest `True`, zostaje on wypakowany do `DOWNLOADED_DIR`.

        Obsługa błędów:
        - Jeśli pobieranie nie powiedzie się, zgłaszany jest wyjątek `requests.RequestException`.
        - Jeśli plik nie jest poprawnym archiwum ZIP, funkcja nie próbuje go rozpakować.

        Przykład użycia:
        ```
        downloader = Downloader()
        file_path = downloader.download_file("ROOTURL", unzip=True)
        print(f"Pobrano plik do: {file_path}")
        ```

        """
        lastfolder, filename = url.split("/")[-2], url.split("/")[-1]
        file_path = DOWNLOADED_DIR / lastfolder / filename

        if file_path.exists():
            self.logger.info("Plik już istnieje, pomijam pobieranie.")
            unzip = False
            return file_path

        # Pobieranie pliku
        self.logger.info("Pobieranie pliku z URL: %s", url)
        response = requests.get(url)
        response.raise_for_status()

        # Zapis pliku na dysku
        with open(file_path, "wb") as f:
            f.write(response.content)

        self.logger.info("Pobrano plik: %s", file_path)

        # Wypakowanie pliku, jeśli wymagane
        if unzip and zipfile.is_zipfile(file_path):
            with zipfile.ZipFile(file_path, "r") as zip_ref:
                zip_ref.extractall(DOWNLOADED_DIR)
            self.logger.info("Plik %s zostal wypakowany.", file_path)

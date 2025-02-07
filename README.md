### DOKUMENTACJA PROJEKTU

Projekt ten umożliwia automatyczne pobieranie, przetwarzanie, 
analizowanie oraz wizualizowanie danych meteorologicznych dostępnych na stronie Instytutu Meteorologii i Gospodarki Wodnej.

Podczas wykonywania projektu wykonałam następujące kroki:
- Pobranie danych ze strony "https://danepubliczne.imgw.pl/data/dane_pomiarowo_obserwacyjne/dane_meteorologiczne/dobowe/klimat" ( ROOT_URL).
- W zależności od wybranego miesiąca i przedziału czasu, ścieżka zmienia się i wybiera interesujące nas dane.
- nastepnie dane są rozpakowywane i z dwóch plików pomiarowych jest robione zestawienie dla każdej stacji w pliku csv.
- mając posegregowane dane jesteśmy w stanie przeprowadzić analizę statystyczną, proste serie czasowe oraz prognozy na 2025 rok.
- użytkownik może też wybrać jakie konkretnie analizy chce przeprowadzić: średnia dobowa temperatura, średnia dobowa wilgotność względna, średnia dobowa prędkość wiatru, 
średnie dobowe zachmurzenie ogólne, maksymalna temperatura dobowa, minimalna temperatura dobowa, temperatura minimalna przy gruncie, suma dobowa opadów, 
wysokość pokrywy śnieżnej.
- Dodatkową funkcjonalnością są wykrsy pudełkowe i histogramy. W celu porównania jakości dopasowania danych, stworzony został model regresji liniowej widoczny na wykresach
(z linią regresji i punktami dopasowania).
- W wykresach dla danych sprzed 2001 roku, gdzie dane są reprezentowane w ujeciu rocznym dokonuje się próbkowania (decymacji) danych.

Aby uruchomić projekt należy wykonać następujące kroki:
- Wykonanie w terminalu komendy 'git init',
- Wykonanie komendy 'make env',
- Uruchomienie programu np. za pomocą komendy 'mycli full',
![image](https://github.com/user-attachments/assets/1ba34af7-5c3c-4db0-aab4-a7c0a4035ef8)

- Wybranie przedziału lub roku, dla którego chcemy wykonać analizę,
- Wybranie miesiąca, dla którego chcemy wykonać analizę,
- Wybranie stacji (1 lub wiele).
Wynikiem są wykresy i analizy danych dla wybranych przez użytkownika stacji.

Projekt został podzielony na moduły:
- utils – narzędzia pomocnicze
- consts – przechowywanie stałych 
- data_fetchers – pobieranie danych z IMGW
- preprocessing – przetwarzanie pobranych danych
- eda – eksploracyjna analiza danych np. wykresy
- statistics – analizy statystyczne
- forecasting – prognozowanie za pomocą regresji liniowej
- workflows – interfejs do obsługi funkcjonalności


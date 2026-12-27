# cook: dopracowanie wizualizacji wnętrz

Skill dla Claude Code. Bierze widok ściany zaakceptowany w skillu `rzuty` i w kilku krótkich rundach poprawia światło, kolory, materiały i detale mebli.

## Jak używać

Po zamknięciu etapu 2 w `rzuty` wpisz `/cook` (jako wtyczka: `/cook:cook`) i odpowiedz na krótkie pytania: która ściana, jaki wzór, ile czasu.

- **Uruchamia się tylko komendą.** Nie włącza się sam.
- **Ma limit.** Domyślnie 60 minut pracy i 3 rundy, najwyżej 180 minut i 8 rund. Limit zwiększa się tylko za Twoją zgodą. Trwająca runda zostanie dokończona, więc czas może się nieco wydłużyć.
- **Pyta po każdej rundzie:** akceptuję, popraw albo cofnij. Render końcowy powstaje po akceptacji.
- **Pilnuje układu.** Skrypt odmawia renderowania, gdy zmieni się kamera, wymiar lub położenie mebla o więcej niż 3 cm.

Wizualizacja pokazuje nastrój. Wymiary obowiązują z rzutu.

## Wymagania

Skill `rzuty` (skrypt `widoki3d.py`), Python z `bpy`, Pillow, NumPy, shapely i ezdxf, Node 18+ i ffmpeg.

## Pochodzenie

Przerobiona i skrócona wersja [Cook](https://github.com/Leonxlnx/cook) autorstwa Leona Lina, licencja MIT. Z oryginału pochodzą pomysł pętli z krytykiem i skrypt `side-by-side.mjs`. Oryginał, do długich projektów 3D, gier i filmów, jest pod powyższym adresem.

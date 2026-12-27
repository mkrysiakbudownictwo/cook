---
name: cook
description: Dopracowuje wizualizację wnętrza rundami (render, porównanie ze wzorem, krytyka, poprawka) z twardym limitem czasu i zgodą użytkownika po każdej rundzie. Uruchamiany tylko komendą /cook, po zaakceptowanych widokach ścian ze skilla rzuty.
disable-model-invocation: true
---

# Cook: dopracowanie wizualizacji

Bierzesz jeden zaakceptowany widok ściany i w kilku krótkich rundach poprawiasz światło, kolory, materiały i detale mebli. Układ i wymiary są zamknięte: pochodzą ze skilla `rzuty`. Z użytkownikiem rozmawiasz po polsku, prosto, o pokoju i kolorach, a nie o plikach i kodzie.

Skrypty są w `${CLAUDE_SKILL_DIR}/scripts`, dalej `SKRYPTY`. Wymagają bibliotek skilla `rzuty` (w tym `bpy`), NumPy, Node 18+ i ffmpeg. Stan pracy leży w folderze `cook/` w projekcie.

## Kiedy zacząć
- Jest `projekt.json` ze skilla `rzuty`, a w nim zaakceptowany rzut, styl, wariant i wszystkie widoki ścian (etap 2 zamknięty). Brak czegoś z tej listy: powiedz, czego brakuje, i wróć do właściwego etapu `rzuty`.
- Jest `cook/stan.json` z niedokończoną pracą: przeczytaj `cook/RUNDY.md` i kontynuuj, bez ponownego pytania o start.
- Użytkownik chce animację, grę albo świat 3D: ta wersja tego nie robi. Powiedz to; oryginał jest na https://github.com/Leonxlnx/cook.

## 1. Start: jedna karta pytań
Zapytaj narzędziem wyboru, tylko o to, czego nie wiesz:
1. **Która ściana?** Jedna na przebieg.
2. **Wzór?** Zdjęcie wnętrza od użytkownika (nastrój, światło, materiały) albo sam opis wybranego stylu.
3. **Zakres?** Szybki: 30 min, 2 rundy. Standard (polecany): 60 min, 3 rundy. Dokładny: 120 min, 5 rund.
4. **Kolory?** Jak w widoku, wyraźniejsze albo spokojniejsze.

Uprzedź, że praca zużywa limit planu, i uruchom licznik wybranym zakresem:
`python3 SKRYPTY/licznik.py start --minuty 60 --rundy 3`

## 2. Scena bazowa
`python3 SKRYPTY/scena.py --widoki3d <folder skilla rzuty>/scripts/widoki3d.py projekt.json --pomieszczenie 2 --sciana N --out cook`

Powstają `cook/baza.blend` (ta sama geometria, kamera i światło co w zaakceptowanym widoku) i `cook/baza.png`. Obejrzyj obraz: ma pokazywać to samo co widok zaakceptowany. Wzór zapisz jako `cook/wzor.png`; bez zdjęcia wzorem jest `cook/baza.png` razem z opisem stylu z `rzuty`.

## 3. Runda
1. `python3 SKRYPTY/licznik.py runda`. Kod wyjścia 2 oznacza wyczerpany limit: przejdź do kroku 4.
2. Wybierz **jedną** rzecz: najpierw uwaga użytkownika, potem najsłabszy punkt krytyka. Zwykła kolejność: światło, kolor, materiały, detale mebli.
3. Dopisz zmianę do `cook/poprawki.py` (sposób i przykłady: `references/poprawki.md`), a poprzednią wersję zachowaj jako `cook/poprawki_rNN.py`.
4. Podgląd: `python3 SKRYPTY/render.py cook/baza.blend cook/poprawki.py cook/r01.png`. Skrypt sam sprawdza, czy kamera i wymiary się nie zmieniły; jeśli odmówi, popraw scenę, nie kontrolę.
5. Porównanie: `node SKRYPTY/side-by-side.mjs --aspect 50:33 --out cook/porownanie_r01.jpg cook/wzor.png cook/r01.png` oraz kolor: `python3 SKRYPTY/kolor.py cook/wzor.png cook/r01.png`. Obejrzyj oba obrazy.
6. Krytyk: jeden pomocniczy agent bez historii rozmowy, z obrazem porównania i poleceniem z `references/krytyk.md`. Gdy sesja nie ma takich agentów, oceń sam i nazwij to samooceną.
7. Dopisz rundę do `cook/RUNDY.md`: co zmienione, oceny, wynik koloru, co dalej, dokładne słowa użytkownika.
8. `python3 SKRYPTY/licznik.py koniec-rundy`.
9. Wyślij obraz i porównanie, napisz w 2–3 zdaniach, co się zmieniło i ile zostało limitu, i zapytaj kartą: **Akceptuję** / **Popraw** (co?) / **Cofnij do poprzedniej**. Zakończ turę i czekaj. Czas oczekiwania nie zużywa limitu.

Runda gorsza od poprzedniej: wróć do lepszej wersji `poprawki_rNN.py` i powiedz to. Oceny krytyka to opinie, nie pomiary; pomiarem jest tylko wynik skryptu.

## 4. Koniec
- **Limit wyczerpany:** pokaż najlepszą rundę, powiedz, co nadal odstaje, i zapytaj, czy ją przyjąć, czy dołożyć czas. Limit zwiększasz (`licznik.py dodaj --minuty 30 --rundy 1`) wyłącznie po wyraźnej zgodzie.
- **Akceptacja:** dopiero teraz render końcowy: `python3 SKRYPTY/render.py cook/baza.blend cook/poprawki.py cook/final.png --szer 1800 --probki 128`. Uruchom go w tle, bo trwa ok. 8 min na 4 rdzeniach (szacunek; podgląd ok. pół minuty). Obejrzyj go, wyślij i zapytaj, czy kolory i styl odpowiadają.
- Każda ściana to osobny obraz. Kolejną zaczynasz nowym przebiegiem w osobnym folderze, przenosząc zaakceptowane materiały i światło.
- Dopisz przy obrazie: wizualizacja pokazuje nastrój, wymiary obowiązują z rzutu.

## Granice
- Zmiana mebla, ustawienia, okna lub ściany to powrót do `rzuty`, a nie poprawka tutaj.
- Pracujesz tylko w folderze `cook/`. Skilla `rzuty` i `projekt.json` nie zmieniasz.
- Pobieranie tekstur i modeli, wysyłanie na GitHub i publikowanie: tylko po osobnej zgodzie. Domyślnie materiały powstają w Blenderze.
- Jeden pomocniczy agent na rundę.

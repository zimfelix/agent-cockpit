# Claude-Code-Statusline mit Kontextwarnung

- **State:** Modified
- **Ziel und Nutzer:** Eine Person, die Claude Code im Terminal (PyCharm, Terminal.app, Warp) nutzt, soll Durchsatz und Kontextnutzung auf einen Blick sehen und rechtzeitig erinnert werden, eine zu volle Session neu zu starten.
- **Beschreibung:** Die Statusline zeigt Pfad (mit Branch), tok/s der letzten Antwort, belegte Kontext-Tokens / nutzbares Fenster (z. B. `130k/400k`), gewichteten Chat-Durchschnitt sowie Modell · Effort. Ab 50 % des Fensters (höchstens 200.000 Tokens) erscheint die Kontextangabe orange, ab 62,5 % (höchstens 250.000) rot; Rot ist die Grenze des Guards in `zimfelix/context-handoff` (`guard.json`), Orange nur ein Farbhinweis der Statusline ohne Guard-Meldung (seit 2026-12-19).
- **Nicht im Umfang:** Pi-Footer (`~/.pi/agent/local/pi-tps-live-minimal`, separates lokales Paket), Live-Streaming-Rate, automatisches Neustarten oder Kompaktieren.

## Akzeptanzkriterien

- **AK1:** Unter der Orange-Grenze ist die Kontextangabe ungefärbt.
- **AK2:** Orange ab min(200.000, 50 % des Fensters), rot ab min(250.000, 62,5 %); Fenster = das, auf das sich der Prozentwert bezieht (`usable_window`), sonst die gemeldete Größe; maßgeblich sind die echten Tokens aus `context_window.current_usage`. Prozent × Fenstergröße gilt nur ersatzweise, wenn sie fehlen: Claude Code bezieht den Prozentwert auf das Auto-Compact-Fenster (400k), meldet als Größe aber das Modellfenster (1M).
- **AK5:** Hinter den Tokens steht das Fenster, auf das sich der Prozentwert bezieht (Standard 400k, nach `/autocompact 1M` 1M), abgeleitet aus Tokens und Prozentwert.
- **AK3:** Die Farbcodes verschieben die Rechtsbündigkeit von Modell · Effort nicht.
- **AK4:** Bestehendes Verhalten (Layout, Durchschnitt, Teilzeilen, fehlende Daten, Kürzung, Branch) bleibt unverändert.

## Nachweise

- **AK1–AK3:** `test_context_turns_orange_and_red_at_absolute_token_counts` — PASS (2026-10-21).
- **AK2 (echte Tokens):** `test_real_tokens_count_when_percent_and_window_size_do_not_match` — PASS (2026-12-19).
- **AK5:** `test_window_is_the_one_the_percentage_refers_to` — PASS (2026-12-19).
- **AK4:** Sechs bestehende Tests — PASS (2026-10-21).
- **Gate:** `cd statusline && /usr/bin/python3 -m unittest -v test_statusline.py` — 9 Tests PASS. Sichtprüfung der Farbe im laufenden Terminal durch den Betreiber offen.

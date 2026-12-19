# Kontext-Wächter: Handoff rechtzeitig empfehlen

- **State:** Moved (2026-12-19) → `zimfelix/context-handoff`, Spec S001 dort. Hier bleiben nur Platzhalter `hooks/context_guard.py` (Exit 0 statt blockierendem Exit 2) und die Aufräumung des alten Hooks in `install.py` (`tests/test_install.py`).
- **Ziel und Nutzer:** Wer Claude Code in langen Chats nutzt, wechselt rechtzeitig per Handoff in einen frischen Chat, statt bis 400k Tokens weiterzuarbeiten und Qualität zu verlieren. Die Statusline (S002) warnt nur den Menschen; der Wächter bringt Claude selbst dazu, den Handoff anzubieten bzw. zu schreiben.
- **Beschreibung:** `hooks/context_guard.py` läuft synchron als `UserPromptSubmit`-Hook, liest die Kontextgröße aus `usage` der letzten Hauptketten-Antwort im Transcript (`compact_boundary` setzt auf 0) und gibt Claude per `additionalContext` eine Anweisung samt Transcript-Pfad. Ab 200.000 Tokens einmalig: Antwort normal geben, am Ende den Handoff anbieten. Ab 250.000 Tokens bei jedem Prompt: keine neue größere Arbeit, zuerst Handoff (Skill `handoff`) schreiben, außer der Nutzer hat im Chat entschieden weiterzumachen oder es ist eine kurze Frage. Beim Stufenwechsel eine sichtbare Zeile (`systemMessage`). Installer-Feature `--context`.
- **Nicht im Umfang:** automatischer Chatwechsel oder Kompaktieren, Pi, Gesprächsinhalte lesen (nur `usage`-Zahlen), zusätzliche Modellaufrufe. Der Handoff-Skill selbst liegt im v6-Repo.

## Akzeptanzkriterien

- **AK1:** Unter 200k keine Ausgabe; ab 200k Warnung genau einmal pro Session, ab 250k Anweisung bei jedem Prompt, sichtbare Zeile nur beim Stufenwechsel; Schwellen gleich S002.
- **AK2:** Nach Kompaktierung setzt der Zähler zurück; Subagenten-Antworten zählen nicht; eine Antwort vor dem gelesenen Dateiende-Ausschnitt wird trotzdem gefunden.
- **AK3:** Fehlende/ungültige Eingaben oder Transcripts erzeugen keine Ausgabe und Exit-Code 0; Laufzeit auf 50-MB-Transcripts unter 0,5 s.
- **AK4:** `install.py --context` setzt genau einen synchronen Hook (Timeout 5 s) neben den Sound-Hooks, idempotent; `--uninstall` entfernt nur ihn.
- **AK5:** Im echten Chat bietet Claude ab 200k den Handoff an bzw. schreibt ihn ab 250k.

## Nachweise

- **AK1–AK3:** `/usr/bin/python3 -m unittest -v tests/test_context_guard.py` — 9 Tests PASS (2026-12-03); Laufzeit gegen drei echte 44–53-MB-Transcripts 0,15–0,39 s.
- **AK4:** `tests/test_install.py` — 7 Tests PASS (2026-12-03).
- **AK5:** bestanden: vom Betreiber im echten Chat beobachtet (2026-12-19, Handoff ab 250k automatisch).
- **Gate:** alle AK belegt; Weiterentwicklung in `zimfelix/context-handoff`.

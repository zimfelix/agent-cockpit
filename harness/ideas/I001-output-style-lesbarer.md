# I001 — Output Style lesbarer machen
Status: Open (Idee vom 2026-12-23, kein Umsetzungsauftrag). Betrifft `output-style/strukturiert.md`.

## Ziel
Felix liest die Antworten wirklich und versteht, was passiert, statt nur „ja, ja, ja“ zu sagen. Weniger Text, keine Info-Flut. Ein Style für alles, ohne Umschalten zwischen Learning und Shipping.

## Probleme heute
- Der Style regelt fast nur die Form, nicht, wann genug Wissen für eine Empfehlung da ist. Lösungen kommen oft zu früh, bevor der Hintergrund klar ist.
- Es gibt keine Länge je Art der Frage, nur „kurz bleiben“.
- Er unterscheidet noch Learning- und Shipping-Modus.

## Wichtigste Falle
Eine Regel wie „nur das Wertvolle“ kann nach hinten losgehen: Der Agent lässt dann auch Dinge weg, deren Wert er nicht erkennt. Deshalb trennen:
- **Arbeit und Befunde** werden nicht begrenzt.
- **Darstellung** wird gekürzt. Risiken, offene Punkte, Annahmen und nötige Entscheidungen bleiben immer drin; anderes Weggelassenes wird in einer Zeile genannt und auf Nachfrage gezeigt.

## Vorschläge, noch nicht entschieden
1. Art der Nachricht erkennen (kurze Frage, Stand, Auftrag, Warum-Frage, große Entscheidung) und Länge danach richten.
2. „Reicht das Wissen?“ vor großen Empfehlungen: Was ist belegt, was angenommen, welche fehlenden Daten würden das Ergebnis kippen? Fehlt Entscheidendes, erst sammeln. Nicht bei Kleinigkeiten.
3. 🔺 🎯 🔀 und Diagramme behalten, Modus-Unterscheidung prüfen.
4. Denselben Stil auch in Pi (`~/.pi/agent/APPEND_SYSTEM.md`).

Vergleich: [Katharsis](https://github.com/OpenScribbler/Katharsis) (MIT) ordnet jede Nachricht einem von 11 Typen mit Wort-Obergrenze zu. Die Idee ist brauchbar; gegen eine Übernahme sprechen eigene Kürzel (`F1`, `A1`), Skripte und Hooks sowie meist ausgeschlossene Erklärungen.

Grenze: Ein Output Style ist eine Anweisung, keine Garantie. Wie gründlich gedacht wird, hängt auch an Effort und Auftrag.

## Nächster Schritt
Mit Felix in kleinen Runden testen, kein großer Umbau auf einmal:
1. Fünf feste Fragen (je eine pro Art oben) mit heutigem Style und Katharsis wirklich laufen lassen, Originalantworten nebeneinander zeigen. Katharsis nur temporär, ohne Felix' Einstellungen zu ändern. Bisher gibt es nur nachgestellte Beispiele.
2. Felix markiert, was er gelesen und was er übersprungen hat.
3. Eine Regel ändern, dieselben Fragen wiederholen. Prüfen: kürzer, verständlich, und fehlt etwas Wichtiges?

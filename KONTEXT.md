# KONTEXT.md - Projektgedaechtnis (Raster-Plugin)

> Diese Datei sichert den Stand und die offenen Punkte ueber Sitzungsgrenzen hinweg.
> Falls eine Sitzung abbricht ("Session expired"): Diese Datei lesen und weitermachen.

## Nutzer-Einstellungen (wichtig fuer jede neue Sitzung!)

- Der Nutzer möchte **geduzt** werden.
- Nutzer ist **Archaecologe, keine Programmiererfahrung** (seit ~1 Woche dabei, kannte Python/GitHub vorher nicht). Erklaerungen konkret und ohne Jargon, Grabungs-Metaphern kommen gut.
- Lernt extrem schnell: merged PRs selbst, laedt Testdaten/Screenshots hoch, liefert praekzise Fehlerreports mit Tracebacks.
- Prueft Vorschlaege kritisch, vertraut seiner Beobachtung vor dem Bugfix-Report - seine Screenshots/Instinkte waren mehrfach der entscheidende Hinweis ("war das nicht BMP?", "Achsen duerfen nie tiefer reichen").
- Testet gruendlich und meldet ehrlich zurueck, auch wenn es 'nur ein Darstellungsfehler' war.
- Workflow: Ich pushe Branches + oeffne Draft-PRs, Nutzer merged selbst, installiert per ZIP (Plugin-Ordner ersetzen, QGIS-Neustart) und prueft die Version im Plugin-Manager.

## Stand (26.09.2026 abends)

- v2.3.3 gemergt (PR #28): Achsenkreuz geschlossen - Y-Achse endet am Achsfuss (xmin/ymin), keine Achsenverlaengerung mehr.
- **Screenshots im Repo** (Testdaten/Screenshots/): "Ticks haengen in der Luft.png" (nach v2.3.3: Achsenkreux zu, aber Ticks/Kreuze unterm Achsfuss ohne Achse) und "y_Achse reicht ueber 0_0 hinaus.png" (nach v2.3: Y-Achse ragte unterm Achsfuss hinaus). Beide vom Nutzer bestätigt als Fehlerkette: v2.3-Fix (Achse verlaengern) erzeugte Bild 2, v2.3.3-Fix (Achse kuerzen) erzeugte Bild 1.

## Nutzer-Anforderung an das Koordinatensystem (definitiv, 26.09.)

1. X- und Y-Achse haben IMMER einen gemeinsamen Ursprung (geschlossenes Achsenkreuz bei xmin/ymin). Keine Achse ragt darueber hinaus.
2. Ticks/Sub-Ticks werden immer nach den voreingestellten Intervallen angezeigt - aber NIE frei schwebend ohne Achse ("in der Luft").
3. Beschriftung wie bisher.

## Stand (v2.3.4 umgesetzt)

- v2.3.4 ist umgesetzt: startwert_x/startwert_y runden mit **ceil** auf den ersten Gridwert >= Achsfuss (xmin bzw. ymin direkt, nicht mehr Profilgrund + OFFSET_UNTEN). Kein Tick/Kreuz haengt mehr unterm Achsenkreuz, das Achsenkreuz bleibt geschlossen. Version in metadata.txt auf 2.3.4 gebumpt, README-Changelog ergaenzt.
- Offen: Nutzer testet den Grenzfall (Achsfuss exakt auf Gridwert - via 1e-6-Toleranz abgefangen) und das alte v2.3-Szenario (Profilgrund in unterer Haelfte eines Rasterschritts).
- Nachjustage-Test: Grenzfall ausprobieren, wo der Achsfuss exakt auf einem Gridwert liegt.

## Gelernte Lektionen (Raster-Plugin)

1. **QGIS 3.44 kennt QgsLabelingEngineSettings.DrawAllLabels NICHT** (weder Klassenattribut noch Flag.DrawAllLabels) - Engine-Flags komplett vermeiden; Label-Konflikte ueber Positionierung loesen (Meter-Titel sitzt 2,5x label_abstand rechts der X-Achse).
2. Screenshots des Nutzers landen in Testdaten/Screenshots/ (Upload im Browser, "Commit changes" nicht vergessen - sonst ist alles weg).
3. Nutzer merged schnell: PR-Beschreibung so schreiben, dass sie auch als alleinige Doku taugt; Versionsnummer immer im Titel.
4. QPixmap/Screenshots kann ich nicht direkt "ansehen" - Pixelstruktur programmatisch vermessen + Dateiname + Nutzer-Beschreibung ist der Weg.

# profil-koordinatenraster-qgis

**ProfilKoordinatensystem** – zeichnet automatisch ein Koordinatenraster (Achsen, Ticks, Sub-Ticks, Kreuzraster, Beschriftungen) über alle Rasterlayer im QGIS-Projekt. Entwickelt für Längsprofile aus PhoToPlan/AutoCAD-Importen, aber für jedes Profil mit Rastergrundlage nutzbar.

## Inhalt

| Pfad | Beschreibung |
|------|--------------|
| `v3/` | Aktuelle Entwicklung: `ProfilKoordinatensystem_V3_18_DEV.py` (Konsolen-Skript, Klassenstruktur) |
| `plugin/` | QGIS-Plugin „ProfilKoordinatensystem“ (v1.1, mit Fenster-Modus Koord_Raster_Fenster) |

## Voraussetzungen

- QGIS 3.x (Desktop)
- Mindestens ein Rasterlayer im Projekt (das Skript nutzt die Gesamtausdehnung aller Rasterlayer)
- Gültiges Projekt-CRS (wird für alle erzeugten Layer übernommen)

## Bedienung (QGIS)

1. Orthobild/Profilraster laden (z. B. mit dem PhoToPlan Ortho-Import) – das Projekt-CRS muss gesetzt sein
2. QGIS-Python-Konsole öffnen (**Erweiterungen → Python-Konsole**), Editor öffnen, Skript laden und ausführen
3. Abfragen nacheinander ausfüllen:
   - **Raster-Abstände** (ein gemeinsamer Dialog mit Spin-Feldern, 0,1-m-Schritte):
     - X-Achse: Standard **1,0 m** Hauptabstand, **0,5 m** Zwischenticks
     - Y-Achse: Standard **0,5 m** Hauptabstand, **0,1 m** Zwischenticks
   - **Kreuzraster** – 0,5 × 0,5 m oder 1 × 1 m (Kreuzgröße skaliert mit Profilgröße)
4. Ergebnis: Layergruppe **„Koordinatenraster Profil"** mit 7 Layern:
   - Achsen (X/Y, schwarz, 0,1 mm)
   - Ticks und Sub-Ticks (schwarz, 0,1 mm)
   - Kreuze (grau, Raster 0,5/1 m wählbar)
   - X-Beschriftung (12 pt)
   - Y-Beschriftung (12 pt)
   - X-Achsenbeschriftung „Meter" (14 pt, fett)
   - Y-Achsenbeschriftung „Höhe [mNHN]" (14 pt, fett, zweizeilig)

## Feste Styling-Werte

| Element | Wert |
|---|---|
| Achsen, Ticks, Sub-Ticks | Schwarz, 0,1 mm Linienbreite |
| Koordinatenbeschriftung | Arial 2,5 mm bei 1:20 (DIN 6776/ISO 3098) – in Karteneinheit gesetzt, skaliert mit dem Maßstab mit |
| Achsenbeschriftung | Arial 3,5 mm bei 1:20, fett – skaliert mit |
| Kreuzgröße | 0,015 m × Skalierungsfaktor (wächst bei großen Profilen mit) |
| Rand-Offsets | 0,35 m × Skalierungsfaktor links/unten (Platz für Achsen) |
| Label-Abstände | 0,08 m × Skalierungsfaktor |

**Skalierungsfaktor:** Ab Profilgrößen über 10 m wachsen Offsets, Ticks und Kreuze proportional mit, damit das Raster auch bei großen Profilen sichtbar bleibt. Bei typischen Profilgrößen (≤ 10 m) bleibt alles beim gewohnten Aussehen.

## Entwicklung

- Änderungswünsche/Fehler hier im Chat beschreiben → als Branch + Pull Request umsetzen → mergen → ZIP herunterladen
- Später geplant: Umbau in ein QGIS-Plugin mit Menüeintrag (analog zum PhoToPlan Profil-Ortho-Import)

## Versionshistorie

- **V3.11 (DEV)** – Ausgangsversion in diesem Repo: feste Styling-Werte, Kreuzraster-Wahl 0,5/1 m, OverPoint-Labeling aller Beschriftungen
- **V3.12 (DEV)** – Robuste Sub-Tick-Logik (Modulo-Berechnung ersetzt, keine Kollisionen mit Haupt-Ticks mehr), skalierbare Offsets/Ticks/Kreuze für große Profile, Umlaute in Beschriftungen korrigiert („Höhe [mNHN]"), Versionsbezeichnung vereinheitlicht
- **V3.13 (DEV)** – Eingabedialog „Raster-Abstände“: alle vier Werte in einem Dialog mit Spin-Feldern (0,1-m-Schritte, Pfeiltasten), neue Standardwerte (X: 1,0/0,5 m, Y: 0,5/0,1 m), Plausibilitätsprüfung Sub-Tick < Hauptabstand
- **V3.18 (DEV)** – Struktur-Umbau in vier Klassen (`RasterParameterDialog`, `ProfilAusdehnung`, `RasterZeichner`, `ProfilKoordinatensystem`) – Verhalten identisch zu V3.17, Codebasis für künftiges QGIS-Plugin; Y-Startwert-Logik gegen Original verifiziert
- **V3.16 (DEV)** – Label-Versätze korrigiert (X: x=0/y=+2 mm, Y: x=-2/y=0 mm, Y-Achsentitel y=-3,5 mm bei 1:20) und auf Karteneinheit umgestellt: Schriftgröße und Versatz skalieren jetzt beim Maßstabswechsel proportional mit (Referenz 1:20; bei 1:10 wirkt alles halb so groß, bei 1:50 doppelt so groß auf dem Papier – verhältnistreu wie eine Zeichnung)
- **V3.14 (DEV)** – Schriftgrößen auf Millimeter-Papier umgestellt (2,5 mm Koordinaten / 3,5 mm fett Achsentitel nach DIN 6776/ISO 3098-Konvention, skalierungsunabhängig für 1:20-Layout); X-Beschriftung „Abstand vom Punkt“ zentriert unter dem Tick (Quadrant unten, 0,5 mm Abstand); Y-Beschriftung Quadrant links der Achse (nicht mehr auf der Skala liegend)


## Versionshistorie (Plugin)

- **Plugin v2.4.1** – **Rahmenlinie oben (optional):** Checkbox "Rahmenlinie oben" im Raster-Dialog (Standard: aus) schliesst den Profilrahmen oben mit einer gespiegelten X-Achsen-Linie zum Rechteck – reine Linie ohne Ticks/Beschriftung, Stil identisch zu den Achsen. Geschmackssache-Feature nach Nutzer-Vorbild (LAD-Beispielplaene).
- **Plugin v2.4.0** – **LAD-Konformitaet nach Richtlinie 5.4.5:** (1) **Zweite Hoehenleiste rechts** (Checkbox, Standard an): rechte Y-Achse inkl. Haupt-/Sub-Ticks und Beschriftung, spiegelsymmetrisch zur linken – die Grabungsrichtlinie Ba-Wue fordert Profilrahmen mit Hoehenangaben (m NHN) auf BOTH sides. (2) **LAD-Maßstabs-Voreinstellung** im Raster-Dialog: Dropdown 1:10 / 1:20 / 1:50 / frei setzt Rahmen- und Tick-Intervalle automatisch nach Kap. 5.4.4/5.4.5 (1:10 → Rahmen 1 m, Hoehen 0,10 m; 1:20 → Rahmen 1 m, Hoehen 0,20 m; 1:50 → Rahmen 2 m, Hoehen 0,50 m).
- **Plugin v2.3.7** – **Toolbar-Button + eigenes Icon:** "Profil-Koordinatenraster zeichnen" liegt jetzt als Button mit eigenem SVG-Icon in der QGIS-Werkzeugleiste (neben Erweiterungen) – ein Klick startet wie der Menueeintrag. Icon: weisses Plan-Blatt mit Achsenkreuz, Haupt-/Sub-Ticks und brauner Profil-Linie (icon.svg, gilt auch als Plugin-Symbol im Erweiterungs-Dialog via metadata.txt). Entfernen beim Plugin-Reload sauber in unload(). Menueeintrag bleibt zusaetzlich bestehen.
- **Plugin v2.3.6** – **Dialog-Kosmetik (Achsfuss-Hinweise):** Der Anpassen-Dialog zeigt unter den Ausdehnungsfeldern zwei graue Hinweiszeilen mit dem live mitgerechneten Achsfuss (X und Y) – der Punkt, an dem Achse und Ticks tatsächlich beginnen (Profilgrund minus 0,35 × Skalierung). Behebt die Verwirrung, dass das Feld "Y-Minimum" z. B. 109,80 mNHN zeigt, die Y-Ticks aber tiefer stehen – kein Bug, sondern der kartografische Versatz der Achse unter den Profilgrund. Live-Aktualisierung bei Pfeil-Buttons und Spin-Feldern; Zeichen-Logik unveraendert.
- **Plugin v2.3.5** – **Sub-Tick-Luecken-Fix:** Fuellt die leere Achse zwischen Achsfuss und erstem Haupt-Tick (z. B. Achsfuss 109,70 m, erster Haupt-Tick 110,00 m): Sub-Ticks X/Y laufen jetzt in einer eigenen Schleife ab dem Achsfuss los (auf ihr Sub-Tick-Intervall aufgerundet), statt erst zusammen mit dem ersten Haupt-Tick zu starten. Positionen, auf denen bereits ein Haupt-Tick sitzt, werden uebersprungen – keine Doppel-Striche. Haupt-Ticks und Beschriftung bleiben unveraendert am Meter-Raster (109,70 → Sub-Ticks bei 109,70/109,80, Haupt-Tick bei 110,00). X- und Y-Achse symmetrisch, geschlossenes Achsenkreuz bleibt erhalten.- **Plugin v2.3.4** – **Tick-Start-Fix (keine schwebenden Ticks):** Erster Haupt-Tick/Sub-Tick liegt jetzt auf dem ersten Gridwert **oberhalb des Achsfusses** – `startwert_x()`/`startwert_y()` runden mit `math.ceil` auf (statt `floor`), `startwert_y()` bezieht sich direkt auf den Achsfuss (ymin) statt auf den Profilgrund. Damit hängt kein Tick und kein Kreuz mehr unterhalb des Achsenkreuzes „in der Luft“ (Bild 1 aus Testdaten/Screenshots ist behoben), und das geschlossene Achsenkreuz aus v2.3.3 bleibt erhalten. Am Profilgrund entsteht keine sichtbare Lücke, weil der Achsfuss (OFFSET_UNTEN = 0,35 × Skalierung) ohnehin unter dem Profilgrund liegt – fällt ein Gridwert auf den Achsfuss, sitzt der Tick exakt darauf (Grenzfall mit 1e-6-Toleranz abgefangen).- **Plugin v2.3.3** – **Achsenkreuz-Fix (Nutzerwunsch):** X- und Y-Achse treffen sich wieder IMMER im Punkt (X-Min, Y-Min) – die v2.3-Achsenverlängerung nach unten/links wurde entfernt, weil die Y-Achse dadurch tiefer reichen konnte als die X-Achse (kartographischer Unsinn, das Achsenkreuz muss geschlossen bleiben). Ticks und Kreuze unterhalb des Achsfusses bleiben erlaubt (markieren Grid-Positionen), aber die Achse selbst endet am Achsenkreuz.

- **Plugin v2.3** – **Beschriftungs- und Tick-Fixes am Achsenrand**: (1) **Y-Ticks starten garantiert auf/unter dem Profilgrund** – vorher rundete `startwert_y()` auf den *nächsten* Gridwert, lag der Profilgrund in der unteren Hälfte eines Rasterschritts (z. B. 109,55 bei 1-m-Raster), sprang die Skala zum nächsten Wert (110) und ließ bis zu 50 cm ohne Tick/ Zahl leer. Jetzt wird abwärts gerundet (`math.floor`), die Lücke füllen Sub-Ticks auf. (2) **Achsen verlängern sich bis zum ersten Tick** – liegt der erste Gridwert unterhalb des Achsfusses, wird die Achse bis dorthin verlängert, damit nie ein Tick oder Sub-Tick ohne Achse „in der Luft" hängt (X- und Y-Achse symmetrisch). (3) **„Meter"-Titel verschwindet nicht mehr** – die QGIS-Beschriftungs-Engine warf bei Überlappung mit der letzten Meterzahl (an runden Endwerten wie 1,5/2 m) den Titel weg; jetzt zeichnet die Engine alle Labels (`DrawAllLabels`, unser Plugin positioniert selbst deterministisch) und der Titel sitzt weiter rechts. (4) Einmal-Zoom berücksichtigt die Achsen-Ausdehnung (inkl. Verlängerung), damit beim ersten Zeichnen alles sichtbar ist.

- **Plugin v2.2** – **Pan/Zoom während der Nachjustage + Zoom-Fix**: (1) Der Zoom springt nicht mehr bei jeder Live-Änderung auf den Achsen-Layer (Extrem-Zoom) – stattdessen zoomt das Plugin EINMAL nach dem ersten Zeichnen auf das komplette Raster inkl. Achsen und Beschriftung; während der gesamten Anpassung bleibt die gewählte Ansicht erhalten. (2) Der Anpassungs-Dialog ist jetzt nicht-modal (Muster aus dem Ortho-Import-Plugin v2.11): **Pan und Zoom sind während der Rasteranpassung möglich** – Karte frei bedienbar, Pfeil-Klicks wirken trotzdem live aufs Raster. (3) Bugfix: „Abbrechen" im Anpassungs-Dialog stellte die ursprüngliche Platzierung live wieder her, lieferte aber `None` zurück (Crash in der Abschlussmeldung) – jetzt saubere Rückgabe mit Live-Rückzeichnung. (4) Alle Dialoge hängen am QGIS-Hauptfenster als Parent (Hauptfenster verschwindet nicht mehr hinter Dialogen)

- **Plugin v1.0** – Menüeintrag unter Erweiterungen → ProfilKoordinatensystem → „Profil-Koordinatenraster zeichnen“, Kernlogik in `raster_logik.py` ausgelagert (Klassen aus V3.18)
- **Plugin v2.1** – **QtCore-Bugfix** (Fehlermeldung „name 'QtCore' is not defined“ beim „Anpassen“) und **Aufruf bereinigt**: Der zweite Menüeintrag „Koord_Raster_Fenster“ ist entfallen – es gibt nur noch **einen** Eintrag („Profil-Koordinatenraster zeichnen“) mit dem kompletten Ablauf: Orthobilder wählen → automatisch zeichnen → „Passt so oder anpassen?“. Der komplette Fenster-/Gummiband-Apparat (FensterMapTool, Rubberband-Vorschau, Bestätigungsdialog, Fensterschnitt) ist aus dem Code entfernt
- **Plugin v2.0** – Feinschliff: (1) Modus-Häkchen im Auswahl-Dialog entfernt – automatische sichtbare Ausdehnung ist jetzt Standardverhalten, der Dialog ist wieder schlank. (2) cm-Versatz-Felder ersetzt durch **vier Controller-Pfeil-Buttons** (◀ ▲ ▼ ▶): 1 Klick = 1 cm, gedrückt halten = automatische Wiederholung (10 cm/s); Werte werden unten bei X-/Y-Min/Max eingetragen. (3) Bekannt: Beim Live-Aktualisieren flackern kurz die Werkzeugleisten (QGIS bewertet die Bearbeitungs-Werkzeuge pro Layer neu – kosmetisch, funktional harmlos)
- **Plugin v1.9** – **Live-Nachjustage nach dem Zeichnen (Mikedrop-Feature)**: Das Raster wird automatisch wie immer gezeichnet, dann fragt ein Dialog „Passt so oder anpassen?“. Bei „Anpassen“ öffnet sich ein Dialog mit cm-Versatz-Feldern (links/rechts/oben/unten, Pfeiltasten = 1 cm) und absoluten Grenzwerten (X-/Y-Min/Max) – **jede Änderung zeichnet das echte Koordinatenraster sofort neu**, die Verschiebung ist live am fertigen Raster sichtbar. OK übernimmt, Abbrechen stellt die ursprüngliche Platzierung wieder her ( ebenfalls live). Der Bestätigungsdialog vor dem Zeichnen ist entfallen – das Raster selbst ist jetzt die Vorschau
- **Plugin v1.8** – **Crash-Fix im Auto-Modus**: Der Bestätigungsdialog zeigte auch ohne aufgezogenes Fenster die Rubberband-Koordinaten an und stürzte dabei ab (Fehlermeldung fehlender X-Wert). Im Auto-Modus zeigt der Dialog jetzt stattdessen den Modus-Hinweis; die vier Grenzwerte bleiben wie gehabt manuell korrigierbar (1-cm-Schritte)
- **Plugin v1.7** – **Auto-Modus** im Auswahl-Dialog (Standard, Häkchen aktiv): Das Raster verwendet automatisch die **sichtbare Ausdehnung** der angehakten Orthobilder – ganz ohne Fenster-Aufziehen, wie beim alten Copilot-Ansatz (rechteckiger Bildumfang minus weißer Rand). Häkchen entfernen = Fenster-Modus wie gehabt (aufziehen + Bestätigungsdialog mit roter Live-Vorschau)
- **Plugin v1.6** – **BMP-Worldfile-Fix**: Die Pixel werden weiterhin über GDAL gelesen (robust), aber das Pixel-zu-Koordinate-Mapping kommt jetzt aus der **QGIS-Layer-Ausdehnung** statt aus dem GDAL-GeoTransform. Hintergrund: BMP-Dateien haben keine Georeferenz im Dateikörper – die steckt in der separaten .bpw-Worldfile, die QGIS kennt, nacktes GDAL aber nicht. Dadurch maß v1.3/v1.5 die sichtbaren Pixel an falschen Koordinaten und der Fensterschnitt verschob sich. TIFF (Georeferenz in der Datei) und PNG/JPG (+Worldfile) sind ebenfalls abgedeckt, da das Mapping einheitlich über die Layer-Ausdehnung läuft
- **Plugin v1.5** – **Live-Vorschau im Bestätigungsdialog**: Während der Dialog offen ist, wird die Ausdehnung als rotes Rechteck auf der Karte angezeigt; Änderungen in den vier Feldern wandern sofort ins Rechteck – das Raster lässt sich visuell exakt justieren, OK übernimmt, Abbrechen verwirft
- **Plugin v1.4** – **Bestätigungs-Dialog vor dem Zeichnen** im Fenster-Modus: zeigt das aufgezogene Fenster (Rubberband-Koordinaten) und die daraus berechnete Ausdehnung – alle vier Grenzwerte sind vor dem Zeichnen **von Hand korrigierbar** (OK zeichnet, Abbrechen verwirft). Damit lässt sich das Ergebnis exakt justieren und das Verhalten des Fenster-Schnitts ist vollständig nachvollziehbar
- **Plugin v1.3** – Robustere Erkennung der sichtbaren Ausdehnung: die Bilddatei wird jetzt **direkt über GDAL** gelesen (statt über den QGIS-Block-Umweg, der bei manchen Bildern stillschweigend die volle Ausdehnung lieferte); der Abschlussdialog zeigt die **verwendete Ausdehnung als Diagnose** (inkl. Hinweis, ob der weiße Rand tatsächlich übersprungen wurde)
- **Plugin v1.2** – Fenster-Schnitt berücksichtigt die **sichtbare Ausdehnung** der Orthobilder: Der weiße Rand (vom Ortho-Import nur darstellungsmäßig transparent gesetzt) wird übergangen – das Raster schmiegt sich eng ans sichtbare Profil, „Alpha lässt sich nicht ausschneiden“ ist gelöst
- **Plugin v1.1** – **Fenster-Modus „Koord_Raster_Fenster“**: Orthobilder eines Profils per Checkbox auswählen, Layergruppe benennen, Fenster wie in AutoCAD aufziehen; das Fenster wird mit der Gesamt-Ausdehnung der gewählten Orthobilder geschnitten (Raster schmiegt sich ans Profil). Damit lassen sich Profilserien (Grabung) mit je eigenem Raster und eigener X-Nummerierung ab Profilbeginn zeichnen.

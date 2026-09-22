# Plugin-Installation: ProfilKoordinatensystem (v1.1)

## Installieren

1. Repo als ZIP herunterladen (grüner „<> Code"-Button → Download ZIP) und entpacken
2. Den Ordner `plugin/profilkoordinatensystem` in das QGIS-Plugin-Verzeichnis kopieren:
   - **Windows:** `C:\Users\<NUTZER>\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\`
3. QGIS neu starten
4. Prüfen: **Erweiterungen → Plugins installieren/verwalten → Installiert** → „ProfilKoordinatensystem" muss aktiviert (Haken) sein
5. Aufrufen: Menü **Erweiterungen → ProfilKoordinatensystem**
   - **Profil-Koordinatenraster zeichnen** – klassischer Modus (Gesamtausdehnung aller Rasterlayer)
   - **Koord_Raster_Fenster** – Fenster-Modus (neu in v1.1)

## Voraussetzungen

- Mindestens ein Rasterlayer im Projekt (z. B. das per PhoToPlan Ortho-Import importierte Profil-Orthobild)
- Gültiges Projekt-CRS

## Benutzen

### Klassischer Modus: „Profil-Koordinatenraster zeichnen“

1. **Erweiterungen → ProfilKoordinatensystem → Profil-Koordinatenraster zeichnen**
2. Im Dialog „Raster-Abstände“ die Werte bestätigen oder anpassen (Pfeiltasten = 0,1-m-Schritte):
   - X-Achse: Standard 1,0 m, Zwischenticks 0,5 m
   - Y-Achse: Standard 0,5 m, Zwischenticks 0,1 m
3. Kreuzraster wählen: 0,5 × 0,5 m oder 1 × 1 m
4. Ergebnis: Layergruppe **„Koordinatenraster Profil“** mit 7 Layern (Achsen, Ticks/Sub-Ticks, Kreuze, X-/Y-Beschriftung, Achsentitel „Meter“ / „Höhe [mNHN]“)

### Fenster-Modus: „Koord_Raster_Fenster“ (neu in v1.1)

Für Projekte mit **mehreren Profilen** nebeneinander: Das Raster wird nur für die ausgewählten Orthobilder eines Profils innerhalb des aufgezogenen Fensters gezeichnet – wie in AutoCAD.

1. **Erweiterungen → ProfilKoordinatensystem → Koord_Raster_Fenster**
2. Im Dialog **„Orthobilder wählen“** die Orthobilder *dieses einen Profils* per Checkbox anhaken (ein, zwei, drei – beliebig viele) und den **Namen der Layergruppe** festlegen (z. B. „Koordinatenraster Profil_01“)
3. Raster-Abstände und Kreuzraster wie gewohnt wählen
4. In der Karte das **Fenster über das Profil aufziehen** (rote Gummiband-Vorschau, Mausklick ziehen loslassen; Esc bricht ab)
5. Das Fenster wird automatisch mit der **Gesamtausdehnung der sichtbaren (nicht-weißen) Pixel** der angehakten Orthobilder geschnitten – das Raster schmiegt sich sauber ans Profil, auch wenn das Fenster etwas zu groß gezogen wurde. Der weiße Bildrand, den das Ortho-Import-Plugin nur darstellungsmäßig transparent macht, wird dabei automatisch übergangen (v1.2)
6. Ergebnis: benannte Layergruppe (z. B. „Koordinatenraster Profil_01“) – im Layout über Kartenthemen pro Profil sauber zuordenbar

**Workflow für Profilserien (Grabung):** Pro Profil einmal Koord_Raster_Fenster ausführen → jedes Profil erhält sein eigenes Raster ab seinem Profilbeginn (X-Nummerierung startet am Profil, nicht an der Projekt-Gesamtausdehnung)

## Styling (Referenzmaßstab 1:20)

- Achsen, Ticks, Sub-Ticks: schwarz, 0,1 mm
- Koordinatenbeschriftung: 2,5 mm (DIN 6776/ISO 3098)
- Achsentitel: 3,5 mm, fett
- Schriftgrößen und Versätze skalieren mit dem Layout-Maßstab mit – bei 1:10 oder 1:50 bleiben alle Proportionen erhalten

## Aktualisieren

1. Neue ZIP herunterladen
2. Im Plugin-Verzeichnis den alten Ordner `profilkoordinatensystem` löschen
3. Neuen Ordner hineinkopieren
4. QGIS neu starten

## Architektur (für künftigen Ausbau)

```
profilkoordinatensystem/
├── __init__.py              ← Einstiegspunkt (classFactory)
├── metadata.txt             ← Plugin-Metadaten
├── profil_raster_plugin.py  ← Menüeintrag und Start (Plugin-Hülle)
└── raster_logik.py          ← Kernlogik (4 Klassen, aus V3.18)
```

Die Kernlogik ist vom Plugin-Code getrennt. Ein künftiges
**Flächen-Koordinatenraster** (z. B. für archäologische Ausgrabungen) kann
als weitere Zeichner-Klasse in `raster_logik.py` (oder einem eigenen Modul)
ergänzt werden, ohne die bestehende Profil-Funktion zu gefährden –
entsprechend dem Muster des PhoToPlan-Ortho-Import-Plugins
(Profil-Import und geplanter Flächen-Import).

## Fehlermeldung

Tritt ein Fehler auf, erscheint ein Dialog mit der Meldung – bitte Wortlaut
im Repo als Issue beschreiben: https://github.com/Itsaoipk/profil-koordinatenraster-qgis/issues

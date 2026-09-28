# Deepdive: Tachy2GIS_arch – Was wir für schöne, archivfähige Pläne lernen können

> Analyse des öffentlichen Repos [Landesamt-fuer-Archaeologie-Sachsen/Tachy2GIS_arch](https://github.com/Landesamt-fuer-Archaeologie-Sachsen/Tachy2GIS_arch)
> (Stand: Clone 29.09.). Ziel: gut lesbare, auswertbare Pläne – PDF auf säurefreiem Papier, in 150 Jahren noch lesbar wie die Handzeichnungen der Vorgänger.

## 1. Die zentrale Entdeckung: Der "schöne Plan" fehlt dort auch

Im Modul `arch_dock/profile/plan/plan.py` (Profilplan-Erstellung) steht der entscheidende Hinweis:

```python
# self.layout.startLayout(planData)
```

Der Layout-/Druck-Schritt ist **kommentiert out, also NICHT fertig**. Tachy2GIS_arch schafft es bis dahin:

- Profilfoto georeferenzieren (GCP-Punkte, Restfehler-Kontrolle)
- Befundlagen im Profil digitalisieren (eigene Canvas-Maptools)
- 3D-Messpunkte in die Profilebene rotieren (`rotation_coords.py`)
- Plan-Layer als Tabellen `profildata_*` ins GeoPackage des Projekts schreiben

**Der Schritt "Daten → hübscher, druckbarer Plan" existiert auch beim Landesamt Sachsen noch nicht als fertige Funktion.** Genau dort setzen unsere Plugins (Koordinatenraster, Achsen, Ticks, Beschriftung, DIN-Schriftgrößen) an. Keine Konkurrenz – die perfekte Ergänzung.

## 2. Konventionen, die wir uns abschauen sollten (Archivierungs-Sicht)

### a) Metadaten-Datei pro Profil (`.meta`-JSON)
Tachy2GIS_arch legt neben jedem Profilfoto eine JSON-Datei ab mit:
- `profilnummer`, `profil` (Name), `profilfoto`
- `blickrichtung` (Ansicht), `entzerrungsebene` (Entzerrungsebene)
- `aar_direction` (`horizontal` / `absolute height` / `original`)
- `gcps` (Passpunkte), `transform_params`

**Idee für uns:** Dasselbe pro Profilplan ins QGIS-Projekt legen – wer in 150 Jahren den Plan öffnet (oder das PDF liest), weiß sofort: Nummer, Blickrichtung, Maßstab, Erstellungsdatum. Das ist das digitale Äquivalent zum Arbeitstitel-Block am unteren Plarrand.

### b) Layer-Benennung nach Funktion, nicht nach Optik
- Eingabelayer heißen konstant `E_Point`, `E_Line`, `E_Polygon`, `Messpunkte` und liegen in einer Layergruppe **"Eingabelayer"**.
- Exporte heißen schematisch `profildata_<profilnummer>_<layer>`.

**Idee für uns:** Unsere generierten Layer (Achsen, Ticks, Kreuze, X_/Y_Beschriftung) könnte ein künftiges Feature mit Plan-Metadaten anreichern (Attribut "Plan-Nr."), damit der MultiLayerSaver sie sauber benannt wegschreibt.

### c) Datenhaltung: GeoPackage als Projektarchiv
Plan-Layer werden als Tabellen ins **eine GeoPackage des QGIS-Projekts** geschrieben (unregistrierte Tabellen `profildata_*`). Ein Datei-Archiv pro Grabung, nicht hunderte Shapefiles.

**Idee für uns:** MultiLayerSaver bietet GeoPackage bereits als optional an – für die Archivierung ist das Format der Zukunftsfähigste (offener OGC-Standard, ein einziger Container). SRS + Styling bleiben zusammen.

### d) Trennung: Erfassung (Messung) vs. Darstellung (Plan)
Ganze Modulstruktur trennt konsequent: `messen` (Tachymeter) / `digitize` (Zeichnen) / `georef` (Bild-Entzerrung) / `plan` (Zusammenführen). Das bestätigt unsere Plugin-Aufteilung (Ortho-Import / Koordinatenraster / Saver).

## 3. Was das für den "150-Jahre-Plan" konkret bedeutet

Ein Plan ist langzeit-lesbar, wenn drei Dinge zutreffen – alle drei sind mit QGIS + unseren Plugins erreichbar:

| Ebene | Maßnahme | Werkzeug |
|---|---|---|
| **Inhalt** | DIN-konforme Schriftgrößen (2,5/3,5 mm), saubere Achsen, keine verwechselbaren Signaturen | ProfilKoordinatensystem (fertig: v2.3.5/2.3.7) |
| **Ausgabe** | PDF in Vektorqualität (keine Raster-Pixelei), Layout mit Titelblock (Plan-Nr., Blickrichtung, Maßstab, Datum, Zeichner, LAD-Vorgaben) | QGIS-Layout-Druck – hier fehlt noch eine Komfort-Funktion, z. B. "Plan aus Raster-Gruppe generieren" |
| **Archiv** | Epsg-CRS dokumentiert, Geopackage-Datenarchiv mit Styling, Metadaten (Profil-Nr., Blickrichtung) pro Plan | MultiLayerSaver (v0.2.0, GeoPackage-fähig) + künftig `.meta`-Idee |

Der wichtigste Hebel für "schön & lesbar wie eine Handzeichnung" ist **der Titelblock und eine PDF-Layout-Vorlage** – genau das Teil, das Tachy2GIS_arch noch nicht hat und was wir als Nächstes angehen könnten: eine QGIS-Layout-Vorlage (.qpt) für Profilpläne nach LAD-Ba-Wü-Vorgaben, die das Koordinatenraster-Plugin direkt befüllt.

## 4. Konkrete Vorschläge (Priorität)

1. **Layout-Vorlage für Profilpläne (.qpt)** – Titelblock mit Plan-Nr., Profilname, Blickrichtung, Maßstab, Datum, Bearbeiter, LAD-Kopf. PDF-Export in Vektorqualität. Größter Sichtbarkeits-Gewinn, direkt auf dein Ziel.
2. **Plan-Metadaten im Raster-Plugin** – bei der Raster-Erstellung Attribute (Profil-Nr., Blickrichtung, Datum) mitgeben, wie Tachy2GIS_arch es im `.meta`-JSON vormacht.
3. **MultiLayerSaver: GeoPackage als Standard-Empfehlung** für Archivierung (dokumentieren, evtl. Standardoption tauschen) + QML bleibt daneben für Weitergabe.
4. **Kein Nachbau von Tachy2GIS-Messung** – die Befunderfassung am Totalstation ist deren Kern; unser Weg bleibt: Import (Ortho) → Raster (Koordinaten) → Sichern → Layout/PDF.

## 5. Fazit

Die Arbeit war nicht vergebens – sie sitzt exakt in der Lücke, die auch das Landesamt Sachsen offen lässt: **vom sauber vermessenen Profil zum druckreifen, archivfähigen Plan.** Mit einer Layout-Vorlage plus Metadaten-Attributen wären die Pläne digital so langlebig wie auf säurefreiem Papier.

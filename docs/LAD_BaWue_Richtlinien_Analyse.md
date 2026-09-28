# LAD Ba-Wü Grabungsrichtlinien – Analyse für unsere Plugins

> Quelle: [Firmenarchäologie / Downloadbereich](https://www.denkmalpflege-bw.de/geschichte-auftrag-struktur/archaeologische-denkmalpflege/firmenarchaeologie)
> Richtlinie: "Richtlinien für Grabungsfirmen und Investoren" (3. Fassung, Juli 2019, laufend fortgeschrieben).
> Analyse-Ziel: Welche LAD-Vorgaben berühren ProfilKoordinatensystem, Profil_Ortho_Import und MultiLayerSaver direkt?

## 1. Vorgangsnummer (Kap. 4.13) – auf ALLEN Dokumenten

- Format: `2014_1234` (Jahr_Maßnahmennummer, hinten vierstellig, **Unterstrich**).
- Nur bei Fundbeschriftung: Bindestrich (`2014-1234`).
- "Diese Vorgangsnummer muss auf allen angefertigten Dokumenten eindeutig identifizierbar sein (**Pläne**, Fototafeln, Fundzettel, Fundverpackungen, Berichte etc.)."

**→ Konsequenz für uns:** Die Vorgangsnummer gehört auf jeden Profilplan (Titelblock!) und idealerweise als Attribut in jede Layergruppe, die unsere Plugins erzeugen.

## 2. Datenstruktur ADAB (Kap. 5.1) – verbindliche Ordnerstruktur

Relevant für Pläne/Profile:
- `Berichte/Pläne` bzw. `Berichte/Profile`: **Planmaterial (Plana, Bearbeitungen, Profile) als PDF/A-2**.
- `Geodaten/Gesamtplan`: das GIS-Projekt der Grabung ("aktuell und ständig zu aktualisieren").
- `Geodaten/Profile`: Shapefiles + Farbinformationen (z. B. Orthobilder) pro Profil, Unterordner `S1_PR_1` (Schnitt-Profil-Nr).
- `Geodaten/Tools`: verwendete GIS-Formatvorlagen → hier gehören auch unsere QML-Stile hin!
- Änderungen an der Datenstruktur sind NICHT zulässig.

**→ Konsequenz:** MultiLayerSaver-Ausgabe muss in diese Struktur einspeisen können (Shapefile-Standard passt; GeoPackage nur als Zusatz, Abgabeformat bleibt Shapefile). PDF/A-2 ist das geforderte Archiv-PDF-Format für Planmaterial.

## 3. Geofachdaten (Kap. 5.2.1) – was als Geometrie erlaubt ist

- Abgabeformat: **Shapefile**, zulässig Polygone und Punkte.
- **Linien nur bei:** Profillinien zwischen Profilnägeln im Planum, Befundnummern-Bezugslinien, Grabungsgrenzen, **Befundgrenzen im Profil**.
- Punkte u. a.: Funde, Nivellements, Profilnägel, Passpunkte, Textinformationen.

**→ Wichtig fürs Raster-Plugin:** Achsen/Ticks/Kreuze sind **Zeichenelemente des Plans**, keine Abgabegeometrie. Sie gehören in den PDF-Plan (Berichte/Profile), nicht ins Abgabe-Shapefile. Der MultiLayerSaver speichert sie für die Projektarbeit – bei der ADAB-Abgabe zählt das PDF.

## 4. Fototafel-Pflichtangaben (Kap. 5.2.2) – gilt sinngemäß auch für Pläne

Vorgangsnummer, Vorgangsname, Schnittnummer, Profilnummer (PR), Befundnummer(n), Planumsnummer (PL), Datum.

**→ Das ist der perfekte Titelblock-Inhalt für unsere künftige Layout-Vorlage (.qpt).**

## 5. QGIS-Stilvorlagen (Downloadbereich, Kap. 8.6)

Das LAD bietet **offizielle QGIS-Stilvorlagen** (ZIP, für Polygone/Punkte/Linien) **plus SVG-Signaturen** an. Diese Stilvorlagen sind für Befund-/Fundgeometrien gedacht.

**→ Konsequenz:** Unsere erzeugten Layer (Befundgrenzen etc.) sollten mit den LAD-Stilvorlagen kompatibel sein bzw. diese nutzen – unser Raster-Plugin bleibt davon unberührt (reine Zeichenelemente), aber Ortho-Import und künftige Befund-Digitalisierung sollten die LAD-Styles laden können.

## 6. Werkzeuge des LAD

- **CSV-Validator** und **ADAB-Validator** (Prüfung der schriftlichen Dokumentation / Metadaten) – Web-Tools im Servicebereich.
- **survey2gis** wird ebenfalls verlinkt.

## 7. Was wir NICHT aus dem Web-PDF ziehen konnten (absichtlich dokumentiert)

Die Kapitel 5.3.6 (Dateibenennung Pläne/Profile), 5.4 (Gestaltung, Layout, Umfang), 5.4.3 (Darstellung Geometrien) und 5.4.5 (Profile) liegen im PDF hinter der Lese-Grenze des Web-Abrufs. **Nutzer hat das PDF lokal** → für die Layout-Vorlage (.qpt) diese Kapitel aus der lokalen PDF kopieren/refferenzieren, insbesondere: geforderte Maßstäbe, Blattformate (Normkartons!, "Formate Normkartons" gibt es als eigenes PDF im Download), Linienstärken, Beschriftungsregeln für Profile.

## 8. Maßnahmen-Backlog (priorisiert, abgeleitet aus den Richtlinien)

1. **Layout-Vorlage (.qpt) "Profilplan LAD-Ba-Wü"**: Titelblock mit Vorgangsnummer (Unterstrich-Format!), Vorgangsname, Schnitt-Nr., Profil-Nr., Datum, Maßstab; Ausgabe als **PDF/A-2** (QGIS kann PDF/A exportieren) nach `Berichte/Profile`; Blattformat nach "Formate Normkartons"-PDF.
2. **Vorgangsnummer im Workflow**: Raster-Plugin-Dialog um Feld "Vorgangsnummer" + "Profil-Nr." erweitern (z. B. `2026_0123` / `PR_1`); landet als Attribut auf der Layergruppe und im Titelblock.
3. **MultiLayerSaver**: Zielordner-Logik an ADAB-Struktur orientieren (Geodaten/Profile/<Schnitt>_<Profil>/), Shapefile bleibt Abgabeformat.
4. **LAD-Stilvorlagen einbinden**: QMLs + SVGs aus dem Downloadbereich ins Projekt-Ausstattungs-Setup; ggf. im Ortho-Import als Standard laden.
5. **PDF/A-2-Export** als Standard-Exportpfad im künftigen Layout-Feature.

## Fazit

Die Richtlinien bestätigen unsere Richtung vollständig: Shapefile als Abgabeformat, PDF/A-2 als Archiv-PDF, verbindliche Namens- und Ordnerstrukturen, Titelblock-Pflichtangaben auf jedem Plan. Unser Koordinatenraster ist reines Plan-Zeichenelement und damit abgabeunschädlich. Der größte Hebel bleibt die Layout-Vorlage mit Titelblock + PDF/A-2-Export.

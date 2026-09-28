# Deepdive: Planerstellungssoftware in der Ba-Wü-Archäologie

> Analyse vom 30.09.2026 (Sitzung). Frage des Nutzers: Womit zeichnen die Grabungsfirmen
> (ArchaeoBW, fodilus etc.) und das Landesdenkmalamt Ba-Wü ihre Profil-/Flächenpläne?
> Spiritus rector der Ba-Wü-Digitalisierung: **David Bibby** (LAD BW, Esslingen).

## 1. Das LAD Ba-Wü: Bibbys „Paradigmenwechsel" – von CAD zu Open Source GIS

David Bibby ist seit Jahren die treibende Kraft der Digitalen Grabungsdokumentation im
Landesamt für Denkmalpflege Ba-Wü (heute „Manager, Digital Archaeology"). Sein Vortrag auf
dem VLA-Workshop „Digitale Grabungsdokumentation – objektiv und nachhaltig" (Dresden,
Februar 2018) trug den Titel:

> „Paradigmenwechsel in der Digitalen Grabungsdokumentation im Landesamt für Denkmalpflege
> Baden-Württemberg: **von CAD zum Open Source GIS**" (D. Bibby)

Quellen:
- VLA-Projektseite mit Programm: https://landesarchaeologen.de/kommissionen/archaeologie-und-informationssysteme/projekte-7
- Workshop-Resümee (PDF): https://www.landesarchaeologen.de/... /Grabungsdoku/Resuemee.pdf
- Bibby, D. 2021: „Digital Archaeological Archiving in Baden-Württemberg, Germany: an
  evolving system", Internet Archaeology 58, https://intarch.ac.uk/journal/issue58/3/full-text.html

### Zeitlinie (lt. Resümee + Bibby 2021)

| Phase | Software |
|---|---|
| Bis ~2007 | ArchäoCAD / SingulArch, Access-Datenbanken (CAD-zentriert) |
| 2001–2018 | Aufbau des FIS **PGIS** (datenbankbasiert, GIS-Anbindung), Sammeln der Projektdaten |
| Ab 2007 | Definierte Datenformate + digitale Ordnerstruktur für Projekte |
| **2018** | Offizieller Parameterwechsel CAD → GIS; neue Datenstruktur, **ADAB**-Ordner Pflicht |
| Heute | Tachymeter + **Survey2GIS** + **QGIS** für neue Grabungen; Archiv auf BITBW-Servern (~30 TB, ~4000 Projekte) |

### Konsequenzen für Abgabe/Pläne

- Das LAD stellt im Downloadbereich der Firmenarchäologie bereit:
  - Grabungsrichtlinien (PDF, laufend fortgeschrieben)
  - **verbindliche Datenstruktur** (ZIP) + ADAB-Ordnerstruktur
  - **QGIS-Stilvorlagen für Polygone, Punkte und Linien + SVG-Symbolbibliothek** (!)
  - CSV-Validator + ADAB-Validator (Prüfung schriftliche Dokumentation/Metadaten)
- D.h.: Pläne, die Firmen an das LAD abliefern, werden auf **QGIS** als Zielsystem
  ausgerichtet – die Stilvorlagen des LAD definieren das Erscheinungsbild.
- Hinweis „ADAB" (PDF) und Archiv-PDF (PDF/A-2) richten sich an dieselbe Pipeline.

## 2. Die Grabungsfirmen in Ba-Wü: zwei Gesichter, klarer Trend

Ba-Wü kennt kommerzielle Grabungen Dritter erst seit ~2016 („Polluter pays"). Firmen:
ArchaeoBW GmbH, fodilus GmbH, ArchaeoConnect GmbH, SAPIENS Archäologie u.a.

- **Klassische CAD-Welt (immer noch verbreitet):** AutoCAD + **ArchäoCAD** (ArcTron,
  Applikation mit „plandraw" – kodierten Messdaten zeichnen automatisiert), **TachyCAD**
  (FARO/ACAD-Systemhaus, AutoCAD-Plugin für live Messung im CAD), BricsCAD als
  AutoCAD-kompatible Alternative, PhoToPlan für Entzerrung. Nachbarländer (z.B. Brandenburg)
  nennen ArchäoCAD/TachyCAD ausdrücklich als zulässige Systeme.
- **Der Ba-Wü-Pfad (Zukunft, vom LAD vorgegeben):** Survey2GIS + QGIS, weil Richtlinien,
  Stilvorlagen und Validatoren des LAD darauf ausgerichtet sind. Firmen im Umbruch;
  Websites (ArchaeoBW, fodilus) nennen keine konkrete Software, bewerben aber
  „modernste Technik" und 3D/Photogrammetrie.
- **Publikationspläne** (Fundberichte BW, Archäologische Ausgrabungen BW) entstehen
  vermutlich weiterhin gemischt: CAD-Zeichnungen und zunehmend QGIS-Layouts; für die
  Druckreife wird oft manuell nachgezeichnet (in CAD oder Illustrator/InDesign).
  → Genau hier soll der geplante 3–5-Seiten-Auszug aus einem Grabungsbericht Klarheit
  schaffen (siehe unten, offene Punkt).

## 3. Wie machen ArchäoCAD / TachyCAD Koordinatenraster? (Vergreich mit unserem Plugin)

Recherche-Ergebnis (Herstellerseiten ArcTron/ACAD-Systemhaus, FARO, Rundbrief Grabungstechnik,
B-F-K Projektbericht Kokschbarchfeld, Autodesk Civil 3D-Doku als CAD-Referenz):

1. **Kein archäologie-spezifischer „Koordinatenraster-Befehl" dokumentiert.** ArchäoCAD
   (plandraw: Messdaten → Layer/Symbole/Schraffuren) und TachyCAD (live Messung, Codierung,
   Datenbank-Anbindung) sind **erfassungs-zentriert** – sie kümmern sich um Befundaufmaß,
   nicht um den Planrahmen mit Achsen/Ticks/Höhenleisten.
2. **Planrahmen/Achsen kommen im CAD aus der Vermessungs-/Ingenieurswelt:** AutoCAD Civil 3D
   kennt „Planrahmen" als rechteckige Bereiche entlang einer Achse mit Layout-Vorlagen und
   Stilen (Größe/Form/Maßstab aus Ansichtsfenster-Vorlage). D.h. der klassische CAD-Workflow:
   der Zeichner**rastert manuell** (Befehl Linie/Array/Text oder LISP-Routinen der Firma)
   oder nutzt generische CAD-Planrahmen-Tools – nichts davon ist archäologisch spezialisiert.
3. **Fazit für unser Plugin:** Das automatische, LAD-konforme Koordinatenraster (gemeinsamer
   Ursprung, Haupt-/Sub-Ticks ab Achsfuß, beidseitige Höhenleisten, DIN-Schriftgrößen,
   LAD-Maßstabs-Voreinstellungen) existiert in der CAD-Welt nur als manueller/lisp-basierter
   Zusatzaufwand. Unser QGIS-Plugin erledigt genau das automatisiert – dort liegt unser
   Alleinstellungsmerkmal gegenüber ArchäoCAD/TachyCAD-Workflows.

## 4. Was heißt das konkret für UDB / das Raster-Plugin?

1. **Wir sind auf der offiziellen Linie:** QGIS ist das vom LAD vorgegebene Zielsystem für
   Planmaterial; unsere v2.4.x-Raster (Höhenleisten beidseitig nach Kap. 5.4.5,
   LAD-Maßstabs-Voreinstellungen nach 5.4.4) füllen eine Lücke, die weder das LAD noch
   die CAD-Welt automatisiert haben.
2. **Abschauwürdig (nächste Schritte im Backlog):**
   - LAD-**QGIS-Stilvorlagen** (ZIP, Downloadbereich) importieren und unsere Layer-Defaults
     daran angleichen (Befundstrichstärken 0,13 mm, Grabungsgrenze 0,5 mm, Arial, Befund im
     Kreis als SVG).
   - LAD-**SVG-Symbolbibliothek** für Befundnummern-Kreise verwenden.
   - Layout-Vorlage .qpt mit Zeichnungskopf nach 5.4.4-Maßen (76 × 91 mm, x 322 mm etc.)
     + PDF/A-2-Export.
3. **David Bibby als Vorbild:** Open Source statt Lizenzen, eigene Tools bauen, wenn
   passende fehlen, nachhaltige Archivierung („forever") als Ziel – exakt die Philosophie
   hinter Survey2GIS/PGIS und unserem Plugin-Set.

## Offene Punkte

- [ ] Nutzer liefert 3–5-Seiten-Auszug aus einem Grabungsbericht (Propylaeum 1614 oder
      eigenes Projekt) → visuelle Analyse der Publikationspläne (Software-Spuren:
      Schriftbild, Rahmenaufbau, Nordpfeil, Zeichnungskopf).
- [ ] LAD-QGIS-Stilvorlagen herunterladen und mit unseren Layer-Defaults vergleichen.
- [ ] Prüfen, ob Tachy2GIS_arch-Workflow (Klon liegt in /workspace) Raster-/Layout-Ansätze
      enthält, die wir übernehmen können (Deepdive-Doku existiert: docs/Tachy2GIS_arch_Deepdive.md).

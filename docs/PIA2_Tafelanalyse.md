# Analyse: PIA-Band-2-Tafeln (Propylaeum) – Wie sehen die LAD-Publikationspläne aus?

> Grundlage: `Testdaten/Screenshots/Seiten aus +PROPYLAEUM_PIA+2.pdf` (4 Seiten, vom Nutzer
> hochgeladen). Band: „PIA 2. Bericht des Pilotprojekts Inwertsetzung Ausgrabungen"
> (Krausse/Ebinger/Link, Hrsg.; Heilbronn-Sontheim u.a.). Analyse vom 30.09.2026.

## 1. PDF-Forensik: Die Tafeln

| Eigenschaft | Befund |
|---|---|
| Seiten | 4 (Tafel 24–27), DIN A4 hoch (210×297 mm) |
| PDF-Erzeugung | **Adobe InDesign 20.2 (Windows)**, Adobe PDF Library 17.0 |
| Buchsatz-Schrift | FedraSansPro (Book/Italic) – Verlagsausstattung des LAD-Buchprogramms |
| Tafel 24 (7 Profile, M 1:10–1:60) | **komplett Vektor** (180 Pfade, 3900 Liniensegmente) + Text |
| Tafeln 25–27 (Pläne + Fotos) | Plans als **JPEG-Rasterbilder** (652×1432 bis 3148×893 px, DCTDecode) |

**Interpretation der Werkzeugkette:**
- Der Buchdruck-Satz läuft über **Adobe InDesign** (typisch für das LAD-Buchprogramm/
  Propylaeum-Verlag – dort sitzt die Redaktion).
- Tafel 24 wurde dem InDesign als **Vektorgrafik** (vermutlich EPS/PDF-Export aus dem
  Zeichenprogramm) übergeben – d.h. diese Profile wurden in einer Software gezeichnet,
  die saubere Vektoren exportiert: CAD (AutoCAD/ArchäoCAD/BricsCAD) oder GIS-Druck, kein
  Hand-Scan.
- Die Tafeln 25–27 sind Print-Screens/Foto-Scans der Pläne (JPEG) – hier geht die
  Vektor-Herkunft verloren; die Pläne stammen vermutlich aus dem gleichen CAD/GIS-Pool.

## 2. Raster-Analyse der Profiltafel (Tafel 24, exakt vermessen)

Am Beispiel Pr. 82 (M 1:30) – aus den Vektorkoordinaten des PDF berechnet:

| Merkmal | Befund im LAD-Plan | Unser Plugin (v2.4.x) |
|---|---|---|
| X-Tick-Intervall | 0,50 m, Abstand 47,4 pt = exakt M 1:30 (1 m = 33,45 mm) | per Intervall einstellbar, LAD-Voreinstellungen 1:10/1:20/1:50 |
| Y-Tick-Intervall (Beschriftung) | **0,20 m** (184,60–185,60 in 0,20er-Schritten) | LAD-Voreinstellung erfüllt 0,20er (1:20)/0,10er (1:10) |
| Höhenleisten | **beidseitig** (links x≈30 pt, rechts x≈291 pt) | ✓ seit v2.4.0 (Checkbox, Standard an) |
| Achsfuß/Startwert | Beschriftung beginnt auf vollen 0,20er-Werten (184,60/184,80), kein halber Meter verschoben | ✓ Haupt-Ticks ceil ab Achsfuß (v2.3.4/2.3.5) |
| Gemeinsamer Ursprung | Achsen treffen sich an der Blattecke unten links | ✓ seit v2.3.3 |
| Zahlen-Schriftgröße | **1,76 mm** (89 Texte), Befundnummern 2,47–2,82 mm | DIN-Defaults 2,5/3,5 mm – liegt im gleichen Bereich |
| Layout | 7 Profile pro A4-Tafel nebeneinander, jeweils mit Profilnummer + Vorgangsnummer (2021_0670) in der Unterschrift | – |

**Das wichtigste Ergebnis:** Die Tafel-Profile zeigen exakt die Struktur, die unser
Plugin erzeugt – gemeinsamer Ursprung, saubere Intervall-Ticks, **beidseitige
Höhenleisten in 0,20er-Schritten**, dezente Schriftgrößen. Die v2.4.0-Entscheidung
(zweite Höhenleiste) ist damit vom Original-LAD-Publikationsplan bestätigt.

## 3. Was heißt das für die Werkzeugkette der Kollegen?

1. **Gezeichnet wird in CAD oder GIS, nicht in InDesign.** InDesign ist nur der
   Buchsatz des Verlags. Die Pläne kommen als Vektor-Export (Tafel 24) oder als
   hochauflösende Rasterbilder (Tafeln 25–27) hinein.
2. **Vermutung Software:** Der LAD-interne Zeichnungsstand für Publikationstafeln
   stammt aus der CAD-Welt (ArchäoCAD/BricsCAD-AutoCAD – traditionelle LAD-Pipeline)
   oder zunehmend aus QGIS-Layout-Exporten; die Struktur der Tafel 24 (Vektor,
   Fedra-fremde Zahlen-Schriftgrößen) spricht für einen CAD/GIS-Export, der in
   InDesign nur platziert wurde.
3. **Vorgangsnummer** (2021_0670, 2021_0669, 2022_0458) steht auf jeder Tafel –
   entspricht dem LAD-Kennungsschema (year_sequential), das auch die ADAB-Metadaten
   nutzen. Bestätigt die Backlog-Idee „Vorgangsnummer-Feld im Raster-Dialog".

## 4. Konkrete Anpassungs-Ideen für unser Plugin (Backlog, priorisiert)

1. **Schriftgrößen-Option „Publikation"**: Zahlen 1,76 mm statt 2,5 mm – für dichte
   Tafel-Layouts (mehrere Profile pro Blatt). Kleiner Dialog-Schalter.
2. **Tafel-Layout .qpt**: 7-Profile-nebeneinander-Anordnung mit gemeinsamer
   Unterschriftszeile (Profilnummer, M, Vorgangsnummer) nach dem Vorbild Tafel 24 –
   das wäre der Layout-Vorlagen-Schritt aus dem Backlog.
3. **Vorgangsnummer-Feld** im Raster-Dialog → als Text auf den Plan (wie im Original).
4. PDF/A-2-Export bleibt der Archiv-Pfad (Grabungsrichtlinie), InDesign-PDF ist nur
   der Publikationsweg des Verlags.

## 5. Offen

- Tafeln 25–27 (Flächenpläne) sind nur als JPEG vorhanden – dort keine Vektor-Analyse
  möglich. Falls gewünscht: Original-Vektor-PDF eines Flächenplans liefern.
- Die 0,50er-X-Intervalle bei M 1:30 zeigen: das LAD nutzt Zwischenmaßstäbe (1:30, 1:60)
  – überlegen, ob die LAD-Voreinstellungen um 1:30/1:60 ergänzt werden sollen (Richtlinie
  nennt nur 1:10/1:20/1:50, Praxis ist flexibler).

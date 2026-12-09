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

## Stand (v2.3.5 umgesetzt)

- v2.3.4 gemergt (PR #30), Nutzer-Test: X-Achse ok, aber Y-Achse hatte Luecke zwischen Achsfuss (z.B. 109,70) und erstem Haupt-Tick (110,00) - Haupt- UND Sub-Ticks begannen erst beim Haupt-Grid, die ersten 30 cm Achse waren ohne jeden Tick ("sieht mistig aus").
- v2.3.5 umgesetzt: Sub-Ticks X/Y bekommen eigene Schleifen ab eigenem Startwert (startwert_x_sub/startwert_y_sub: ceil auf Sub-Tick-Intervall ab Achsfuss). Sub-Ticks fuellen die Luecke bis zum ersten Haupt-Tick, Positionen die exakt auf einem Haupt-Tick liegen werden uebersprungen (keine Doppel-Ticks). Haupt-Ticks (und Beschriftung) bleiben am vollen/ halben Meter-Raster wie gefordert.
- **ABGESCHLOSSEN (Nutzer-bestätigt):** v2.3.5 gemergt (PR #31) und vom Nutzer getestet - "Jetzt ist es perfekt. Finally." Achsen-/Tick-Thema damit abgeschlossen. Endgueltiges Verhalten: (1) Geschlossenes Achsenkreuz bei xmin/ymin, keine Achse ragt darueber hinaus. (2) Haupt-Ticks/ Beschriftung am voreingestellten Meter-Raster (ceil ab Achsfuss). (3) Sub-Ticks fuellen dicht ab Achsfuss (eigenes Intervall, kein Doppel-Tick auf Haupt-Positionen). Nicht wieder anfassen, solange der Nutzer nichts Neues meldet.

## Stand (v2.3.6 umgesetzt)

- Nutzer-Frage: Dialog "Koordinatenraster anpassen" zeigt Y-Min = Profilgrund (z.B. 109,80), Ticks stehen aber ~105,x - kein Bug: Achsfuss liegt bewusst 0,35 x Skalierung unter dem Profilgrund (OFFSET_UNTEN), Skalierung waechst mit Profilgroesse, daher mehrere Meter Differenz. Nutzer wollte nur Kosmetik am Dialog, Achsen-Logik unberuehrt.
- v2.3.6: Anpassen-Dialog zeigt unter den Ausdehnungsfeldern zwei graue Hinweiszeilen "Achsfuss X: ... m" / "Achsfuss Y: ... m (hier beginnen Achse und Ticks)" - live mitgerechnet bei Pfeil-Buttons und Spin-Feldern, Formel identisch zur Zeichen-Logik (rxmin - OFFSET_LINKS*skalierung bzw. rymin - OFFSET_UNTEN*skalierung).
- Offen: Nutzer prueft Dialog-Optik nach ZIP-Install.

## Stand (v2.3.7 umgesetzt)

- Nutzer-Frage: Button in der Toolbar oben statt nur Menueeintrag. Umgesetzt als v2.3.7: QAction bekommt QIcon (neues icon.svg im Plugin-Ordner, selbst erzeugt: Plan-Blatt mit Achsenkreuz, Haupt-/Sub-Ticks, brauner Archiv-Profil-Linie), addToolBarIcon + removeToolBarIcon in initGui/unload, Tooltip ergaenzt. metadata.txt: icon=icon.svg (Plugin-Symbol im Erweiterungs-Dialog). Menueeintrag bleibt parallel bestehen.
- Offen: Nutzer prueft Toolbar-Button nach ZIP-Install (Icon sichtbar, Klick startet Zeichnen, Geister-Button-Check nach Plugin-Reload).

## Gelernte Lektionen (Raster-Plugin)

1. **QGIS 3.44 kennt QgsLabelingEngineSettings.DrawAllLabels NICHT** (weder Klassenattribut noch Flag.DrawAllLabels) - Engine-Flags komplett vermeiden; Label-Konflikte ueber Positionierung loesen (Meter-Titel sitzt 2,5x label_abstand rechts der X-Achse).
2. Screenshots des Nutzers landen in Testdaten/Screenshots/ (Upload im Browser, "Commit changes" nicht vergessen - sonst ist alles weg).
3. Nutzer merged schnell: PR-Beschreibung so schreiben, dass sie auch als alleinige Doku taugt; Versionsnummer immer im Titel.
4. QPixmap/Screenshots kann ich nicht direkt "ansehen" - Pixelstruktur programmatisch vermessen + Dateiname + Nutzer-Beschreibung ist der Weg.

## Ideen-Backlog (vom Nutzer, 29.09. - ausserhalb des Chats geparkt)

1. **Schwester-Plugin Flaechen-Koordinatenraster** - in metadata.txt bereits angekuendigt, Architektur (zweite Zeichner-Klasse ohne Plugin-Aenderung) dafuer vorbereitet.
2. **Icon fuer Profil_Ortho_Import** (https://github.com/Itsaoipk/asbuilt-orthobild-import-qgis) - dann einheitliches Toolbar-Set aller drei Plugins.
3. **Eigene Toolbar-Leiste** fuer die drei Plugins statt Standard-Leiste (Zehnzeiler, sieht professionell aus).

## Analyse: TachyCAD & Co. (Nutzer-Frage 29.09.: "Haben wir uns umsonst Arbeit gemacht?")

**Antwort: NEIN.** Die Recherche zeigt: Wir stehen mit unserem QGIS-Ansatz genau auf der Linie, die die Landesdenkmalpaegten einschlagen:

- **TachyCAD/PhoToPlan** = AutoCAD-Applikationen (CAD-zentrierter Ansatz, kostenpflichtig, in Ba-Wu ueblich). Arbeiten mit Layern und Codierung - die Plandarstellung/ Beschriftung passiert dort im CAD.
- **Tachy2GIS / Tachy2GIS_arch** (Landesamt Sachsen, FOSS): QGIS-Plugins fuer tachymetrische Grabungsdokumentation - genau unser Ökosystem. Und wichtig: Die offizielle Seite nennt unterstuetzte Features: "Unterstuetzung zur Erstellung von vertikalen **Profilplaenen in QGIS** (in Arbeit)". D.h. selbst das Profildokumentations-Plugin ist dort erst im Bau - wir sind bereits weiter, was das fertige Koordinatensystem fuer Profile angeht.
- **SfM-Workflows** (Photoscan/Metashape + QGIS): Profilbilder werden georeferenziert und in QGIS abgezeichnet - hierfuer braucht man genau unser Koordinatenraster als Zeichenunterlage.

**Abschaubares:** Workflow-Details von Tachy2GIS_arch (z.B. wie sie Profilplaene/ Layouts strukturieren, gdal-Bildbearbeitung, Layerkonventionen der Denkmalpaegten). Konkret geplant: Tachy2GIS_arch-Repo auf GitHub analysieren (oeffentlich), Layer-/Benennungskonventionen und Profil-Plan-Aufbau als Inspiration dokumentieren.

**Fazit:** Kein Grusel - die eigene Loesung ist komplementaer: Tachy2GIS erfasst Befunde live an der Grabung, unsere Plugins liefern die zeichnerische Profildarstellung in QGIS (Raster, Achsen, Ticks, Beschriftung), die dort noch fehlt oder laesst sich direkt integrieren. Wertvolle Arbeit, kein Redundanz-Risiko.

## Stand (v2.4.0 umgesetzt)

- v2.4.0: LAD-Konformitaet nach Richtlinien-Kap. 5.4.4/5.4.5: zweite Hoehenleiste rechts (Y-Achse + Ticks + Beschriftung, Checkbox im Raster-Dialog, Standard an) und LAD-Maßstabs-Voreinstellung (1:10/1:20/1:50/frei) als Dropdown, das Rahmen-/Tick-Intervalle automatisch setzt.
- Offen: Nutzer testet v2.4.0 (rechte Leiste sichtbar? Ticks/Beschriftung spiegelsymmetrisch? LAD-Voreinstellungen plausibel?). Danach naechster Backlog-Schritt: Layout-Vorlage .qpt mit Zeichnungskopf nach 5.4.4-Maßen + PDF/A-2-Export.

## Stand (v2.4.1 umgesetzt)

- v2.4.0 vom Nutzer getestet: zweite Hoehenleiste rechts klappt, Pläne "sehen jetzt sehr schoen aus". GeoPackage-Export-Problem des MultiLayerSaver gehoert in den anderen Chat (dort gemeldet).
- v2.4.1: Optionale Rahmenlinie oben (Checkbox, Standard aus) – schliesst Rahmen zum Rechteck, gespiegelte X-Achse ohne Ticks/Beschriftung. Nutzer: Geschmackssache, kann, muss aber nicht.
- Offen: Nutzer testet v2.4.1. PDF-Analyse der LAD-Beispielplaene (Propylaeum-Band 1614) wartet auf Nutzer-Upload (Repo-Upload zu gross, Alternativen kommuniziert: Seitenauszug/Screenshots/PDF-Eigenschaften).

## Stand (30.09.2026 - Sitzung: Planerstellungssoftware + PIA-Tafelanalyse)
- Deepdive Planerstellungssoftware (PR #43, docs/Planerstellungssoftware_LAD_BaWue.md): Bibbys "Paradigmenwechsel CAD->Open Source GIS" (2018), LAD setzt auf Survey2GIS+QGIS, liefert offizielle QGIS-Stilvorlagen+SVG im Downloadbereich. Grabungsfirmen (ArchaeoBW, fodilus u.a.): klassisch AutoCAD/ArchaeoCAD/TachyCAD, im Umbruch zu QGIS. ArchaeoCAD/TachyCAD haben KEINEN automatisierten Koordinatenraster-Befehl (erfassungs-zentriert) - unser Plugin ist Alleinstellungsmerkmal.
- PIA-2-Tafelanalyse (PR #44, docs/PIA2_Tafelanalyse.md): Nutzer lieferte 4 Seiten aus dem Propylaeum-Band (Testdaten/Screenshots/Seiten aus +PROPYLAEUM_PIA+2.pdf). Buchsatz: InDesign 20.2 (Verlag). Tafel 24 (7 Profile) = reine Vektorgrafik -> Pläne aus CAD/GIS-Export. Vermessung Pr. 82 (M 1:30): X-Ticks 0,50 m exakt, Y 0,20er-Schritte, BEIDSEITIGE Hoehenleisten, Zahlen 1,76 mm, Vorgangsnummer auf Tafel. => v2.4.0 (zweite Hoehenleiste) vom LAD-Original bestaetigt.
- Nutzerentscheid zur Beschriftung: bold/Groesse/Anzeige NICHT automatisieren - das stellt man je Layout in QGIS ein (Chefsache im Layout). Nur Defaults duerfen sich aendern, wenn dauerhaft unpassend.
- Backlog (neu, priorisiert): Vorgangsnummer-Feld im Raster-Dialog; Schriftgroessen-Option "Publikation" (1,76 mm); Tafel-Layout .qpt (mehrere Profile pro Blatt); LAD-Voreinstellungen evtl. um 1:30/1:60 ergaenzen; LAD-QGIS-Stilvorlagen importieren.
- v2.4.1 (Rahmenlinie oben, PR #42) vom Nutzer getestet: "Test ist super verlaufen" - abgenommen.
- Naechste Sitzung: PR #43 + #44 mergen lassen (Nutzer), dann Backlog-Arbeit (Vorschlag: Vorgangsnummer-Feld zuerst).

## Stand (29.09.2026 - Kosmetik-Sprint abgeschlossen)
- v2.4.2 (PR #45, gemergt): Keine Ticks/Sub-Ticks auf den Rahmen-Ecken - sauberes Rechteck wie PIA-Beispiel. Neue Hilfsfunktion an_ecke(), reiner Anzeige-Filter in ticks_layer, startwert*-Logik unberuehrt.
- v2.4.3 (PR #47, gemergt, vom Nutzer getestet: "alles getestet wunderbar"): X-Achsentitel ("Meter") mit Versatz VERSATZ_X_ACHSENTITEL = -4 mm naeher am Raster; beide Achsentitel nicht mehr fett und in Koordinaten-Schriftgroesse (2,5 mm). Darf justiert werden, wenn Nutzer andere Position wuenscht (Ein-Zeilen-Aenderung).
- Lehre gelernt: Kosmetik-PRs erst NACH dem Merge des Vorgaenger-PRs auf aktuellem main aufbauen (alter #46 basierte auf main vor v2.4.2 und war CONFLICTING; geschlossen, durch #47 ersetzt). Beim Branch-Neuaufbau pruefen, dass Features des Vorgaengers wirklich enthalten sind (an_ecke-Check haette den Verlust von v2.4.2 beim Merge verhindert).
- Nutzer-Entscheid (28.09.): bold/Schriftgroesse/Anzeige der Beschriftungen NICHT automatisieren - Chefsache im QGIS-Layout. Nur Defaults aendern, wenn dauerhaft unpassend.
- Backlog (prio): Vorgangsnummer-Feld im Raster-Dialog; Schriftgroessen-Option "Publikation" (1,76 mm); Tafel-Layout .qpt; LAD-Voreinstellungen evtl. um 1:30/1:60; LAD-QGIS-Stilvorlagen importieren.

## Backlog-Zusatz (29.09. - Survey2GIS)
- Survey2GIS (survey-tools.org, LAD Ba-Wue/CSGIS, Open Source): offizieller Uebersetzer Tachymeter->QGIS (Punkte/Linien/Polygone, 2D/3D, Parser-konfigurierbar, QGIS-Plugin "S2G DataProcessor" verfuegbar). Die bibbysche LAD-Pipeline: Tachymeter -> Survey2GIS -> QGIS -> ADAB.
- Nutzer-Recherche-Ergebnis: ArchaeoBW (SfM + QGIS/Survey2GIS, Hagner-Workflow) und ArchaeoConnect (SfM + QGIS, Tuebinger Schule) arbeiten im GIS-Lager, nicht ArchaeoCAD.
- Geparkte Ideen (bei Gelegenheit): (a) Doku "UDB-Weg zur LAD-Pipeline" (Installation Survey2GIS, Parser, Testgrabung, Anbindung ans Raster-Plugin); (b) Raster-Plugin langfristig an Survey2GIS-Ausgabe koppeln (Achsfuesse aus vermessenen Profilpunkten ableiten); (c) Firmen-Recherche ggf. als Nachtrag in docs/Planerstellungssoftware_LAD_BaWue.md dokumentieren.

## SESSION-REGEL (Dez 2026)
- **Bei 404/Flag (z. B. GitHub-Repo/API ploetzlich 404 trotz PAT):** SESSION-HANDOVER in der KONTEXT.md DES JEWEILS ARBEITENDEN REPOS aktualisieren (Stand, offene Punkte, naechste Schritte) und eine NEUE Sitzung starten - nicht in der kaputten Sitzung weiterdebuggen. (Regel eingefuehrt in profil-tafellayout-qgis- via PR #29; hier in allen Repos gespiegelt, damit die neue Sitzung sie findet, egal in welchem Repo gearbeitet wird.)

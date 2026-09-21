from qgis.PyQt.QtWidgets import (
    QInputDialog,
    QMessageBox
)

from qgis.core import (
    QgsProject,
    QgsRasterLayer,
    QgsVectorLayer,
    QgsFeature,
    QgsGeometry,
    QgsPointXY,
    QgsField,
    QgsPalLayerSettings,
    QgsVectorLayerSimpleLabeling,
    QgsTextFormat,
    QgsProperty,
    QgsLayerTreeGroup,
    QgsSimpleLineSymbolLayer,
    QgsSymbol,
    QgsUnitTypes,
    QgsMapUnitScale
)

from qgis.PyQt.QtGui import (
    QColor,
    QFont
)

from qgis.PyQt.QtCore import QVariant

# ------------------------------------------------
# FESTE DARSTELLUNG
# ------------------------------------------------

OFFSET_LINKS = 0.35
OFFSET_UNTEN = 0.35

KREUZ_STRICH = 0.15
TICK = 0.03
SUB_TICK = TICK / 2

# Festgelegte Werte für Linien und Schrift
LINIEN_BREITE = 0.1  # 0,1 mm für Achsen, Ticks und Sub-Ticks
SCHRIFTGROESSE_KOORDINATEN = 12  # 12 pt für Koordinatenbeschriftung
SCHRIFTGROESSE_ACHSEN = 14  # 14 pt für Achsenbeschriftung

# Feste Kreuzgröße
KREUZ_GROESSE = 0.015

# ------------------------------------------------
# PROJEKT CRS
# ------------------------------------------------

projekt_crs = QgsProject.instance().crs()
crs_authid = projekt_crs.authid()
if not crs_authid:
    raise ValueError("Projekt-CRS hat keine gültige Auth-ID.")

# ------------------------------------------------
# Rasterlayer suchen
# ------------------------------------------------

rasters = []
for lyr in QgsProject.instance().mapLayers().values():
    if isinstance(lyr, QgsRasterLayer):
        rasters.append(lyr)

if not rasters:
    raise Exception("Keine Rasterlayer gefunden.")

# ------------------------------------------------
# Ausdehnung bestimmen
# ------------------------------------------------

rxmin = float("inf")
rxmax = float("-inf")
rymin = float("inf")
rymax = float("-inf")

for r in rasters:
    ext = r.extent()
    rxmin = min(rxmin, ext.xMinimum())
    rxmax = max(rxmax, ext.xMaximum())
    rymin = min(rymin, ext.yMinimum())
    rymax = max(rymax, ext.yMaximum())

xmin = rxmin - OFFSET_LINKS
xmax = rxmax
ymin = rymin - OFFSET_UNTEN
ymax = rymax

# ------------------------------------------------
# Abfrage der Parameter (ohne Layoutmaßstab)
# ------------------------------------------------

x_step, ok = QInputDialog.getDouble(None, "Abstand X-Achse", "Raster X [m]", 0.50, 0.01, 100.0, 2)
if not ok:
    raise Exception("Abbruch")

sub_tick_x, ok = QInputDialog.getDouble(None, "Sub-Ticks X-Achse", "Sub-Tick-Intervall X [m]", x_step / 10, 0.01, x_step, 2)
if not ok:
    raise Exception("Abbruch")

y_step, ok = QInputDialog.getDouble(None, "Abstand Y-Achse", "Raster Y [m]", 0.50, 0.01, 100.0, 2)
if not ok:
    raise Exception("Abbruch")

sub_tick_y, ok = QInputDialog.getDouble(None, "Sub-Ticks Y-Achse", "Sub-Tick-Intervall Y [m]", y_step / 10, 0.01, y_step, 2)
if not ok:
    raise Exception("Abbruch")

# ------------------------------------------------
# Option für Kreuzraster: 0,5x0,5m oder 1x1m
# ------------------------------------------------

kreuz_raster, ok = QInputDialog.getItem(
    None,
    "Kreuzraster",
    "Abstand der Kreuze [m]:",
    ["0,5 x 0,5", "1 x 1"],
    0,
    False
)
if not ok:
    raise Exception("Abbruch")

# Kreuzraster-Abstand festlegen (Größe bleibt immer 0.015)
if kreuz_raster == "0,5 x 0,5":
    KREUZ_ABSTAND_X = 0.5
    KREUZ_ABSTAND_Y = 0.5
else:  # "1 x 1"
    KREUZ_ABSTAND_X = 1.0
    KREUZ_ABSTAND_Y = 1.0

# ------------------------------------------------
# Startwerte für Beschriftung berechnen
# ------------------------------------------------

x_start = 0 if xmin <= 0 else (round(xmin / x_step) * x_step)
y_start = round(rymin / y_step) * y_step
if (y_start - rymin) > y_step / 2:
    y_start -= y_step

# ------------------------------------------------
# Gruppe "Koordinatenraster Profil" erstellen
# ------------------------------------------------

root = QgsProject.instance().layerTreeRoot()
gruppe = root.addGroup("Koordinatenraster Profil")

# ------------------------------------------------
# 1. ACHSEN-LAYER (schwarz, 0,1 mm)
# ------------------------------------------------

achsen = QgsVectorLayer(f"LineString?crs={crs_authid}", "Achsen", "memory")
pr_achsen = achsen.dataProvider()
pr_achsen.addAttributes([QgsField("Typ", QVariant.String)])
achsen.updateFields()

# X-Achse
feat = QgsFeature(achsen.fields())
feat["Typ"] = "X-Achse"
feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(xmin, ymin), QgsPointXY(xmax, ymin)]))
pr_achsen.addFeature(feat)

# Y-Achse
feat = QgsFeature(achsen.fields())
feat["Typ"] = "Y-Achse"
feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(xmin, ymin), QgsPointXY(xmin, ymax)]))
pr_achsen.addFeature(feat)

achsen.updateExtents()
QgsProject.instance().addMapLayer(achsen, False)
gruppe.addLayer(achsen)

# Styling: Schwarz, 0,1 mm
symbol_achsen = QgsSymbol.defaultSymbol(achsen.geometryType())
symbol_layer_achsen = QgsSimpleLineSymbolLayer.create({
    'color': '0,0,0',
    'width': LINIEN_BREITE,
    'width_unit': QgsUnitTypes.RenderMillimeters
})
symbol_achsen.deleteSymbolLayer(0)
symbol_achsen.appendSymbolLayer(symbol_layer_achsen)
achsen.renderer().setSymbol(symbol_achsen)

# ------------------------------------------------
# 2. TICKS-UND-SUB-TICKS-LAYER (schwarz, 0,1 mm)
# ------------------------------------------------

ticks = QgsVectorLayer(f"LineString?crs={crs_authid}", "Ticks und Sub-Ticks", "memory")
pr_ticks = ticks.dataProvider()
pr_ticks.addAttributes([QgsField("Typ", QVariant.String), QgsField("Laenge", QVariant.Double)])
ticks.updateFields()

# X-Ticks und Sub-Ticks
x = x_start
while x <= xmax:
    # Haupt-Tick
    feat = QgsFeature(ticks.fields())
    feat["Typ"] = "Haupt-Tick X"
    feat["Laenge"] = TICK
    feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(x, ymin), QgsPointXY(x, ymin - TICK)]))
    pr_ticks.addFeature(feat)

    # Sub-Ticks
    if sub_tick_x > 0:
        first_sub_x = xmin if (xmin - x) % sub_tick_x < 0.0001 else x + sub_tick_x
        if first_sub_x >= x:
            sub_x = first_sub_x
            while sub_x < x + x_step and sub_x <= xmax:
                sub_feat = QgsFeature(ticks.fields())
                sub_feat["Typ"] = "Sub-Tick X"
                sub_feat["Laenge"] = SUB_TICK
                sub_feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(sub_x, ymin), QgsPointXY(sub_x, ymin - SUB_TICK)]))
                pr_ticks.addFeature(sub_feat)
                sub_x += sub_tick_x
    x += x_step

# Y-Ticks und Sub-Ticks
y = y_start
while y <= ymax:
    # Haupt-Tick
    feat = QgsFeature(ticks.fields())
    feat["Typ"] = "Haupt-Tick Y"
    feat["Laenge"] = TICK
    feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(xmin, y), QgsPointXY(xmin - TICK, y)]))
    pr_ticks.addFeature(feat)

    # Sub-Ticks
    if sub_tick_y > 0:
        first_sub_y = ymin if (ymin - y) % sub_tick_y < 0.0001 else y + sub_tick_y
        if first_sub_y >= y:
            sub_y = first_sub_y
            while sub_y < y + y_step and sub_y <= ymax:
                sub_feat = QgsFeature(ticks.fields())
                sub_feat["Typ"] = "Sub-Tick Y"
                sub_feat["Laenge"] = SUB_TICK
                sub_feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(xmin, sub_y), QgsPointXY(xmin - SUB_TICK, sub_y)]))
                pr_ticks.addFeature(sub_feat)
                sub_y += sub_tick_y
    y += y_step

ticks.updateExtents()
QgsProject.instance().addMapLayer(ticks, False)
gruppe.addLayer(ticks)

# Styling: Schwarz, 0,1 mm
symbol_ticks = QgsSymbol.defaultSymbol(ticks.geometryType())
symbol_layer_ticks = QgsSimpleLineSymbolLayer.create({
    'color': '0,0,0',
    'width': LINIEN_BREITE,
    'width_unit': QgsUnitTypes.RenderMillimeters
})
symbol_ticks.deleteSymbolLayer(0)
symbol_ticks.appendSymbolLayer(symbol_layer_ticks)
ticks.renderer().setSymbol(symbol_ticks)

# ------------------------------------------------
# 3. KREUZE-LAYER (mit gewählter Rastergröße, aber fester Kreuzgröße)
# ------------------------------------------------

kreuze = QgsVectorLayer(f"LineString?crs={crs_authid}", "Kreuze", "memory")
pr_kreuze = kreuze.dataProvider()
pr_kreuze.addAttributes([QgsField("Typ", QVariant.String)])
kreuze.updateFields()

x = x_start
while x <= xmax:
    y = y_start
    while y <= ymax:
        # Horizontale Linie
        feat = QgsFeature(kreuze.fields())
        feat["Typ"] = "Kreuz horizontal"
        feat.setGeometry(QgsGeometry.fromPolylineXY([
            QgsPointXY(x - KREUZ_GROESSE, y),
            QgsPointXY(x + KREUZ_GROESSE, y)
        ]))
        pr_kreuze.addFeature(feat)

        # Vertikale Linie
        feat = QgsFeature(kreuze.fields())
        feat["Typ"] = "Kreuz vertikal"
        feat.setGeometry(QgsGeometry.fromPolylineXY([
            QgsPointXY(x, y - KREUZ_GROESSE),
            QgsPointXY(x, y + KREUZ_GROESSE)
        ]))
        pr_kreuze.addFeature(feat)

        y += KREUZ_ABSTAND_Y
    x += KREUZ_ABSTAND_X

kreuze.updateExtents()
QgsProject.instance().addMapLayer(kreuze, False)
gruppe.addLayer(kreuze)

# Styling: Grau, dünn
kreuze.renderer().symbol().setColor(QColor(128, 128, 128))
kreuze.renderer().symbol().setWidth(KREUZ_STRICH)

# ------------------------------------------------
# 4. X-BESCHRIFTUNG (12 pt, Modus: OverPoint)
# ------------------------------------------------

x_beschriftung = QgsVectorLayer(f"Point?crs={crs_authid}", "X_Beschriftung", "memory")
pr_x_beschriftung = x_beschriftung.dataProvider()
pr_x_beschriftung.addAttributes([QgsField("TEXT", QVariant.String), QgsField("Wert", QVariant.Double)])
x_beschriftung.updateFields()

x = x_start
while x <= xmax:
    feat = QgsFeature(x_beschriftung.fields())
    if abs(x - round(x)) < 0.0001:
        txt = str(int(round(x)))
    else:
        txt = f"{x:.1f}"
    feat["TEXT"] = txt
    feat["Wert"] = x
    feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x, ymin - 0.08)))
    pr_x_beschriftung.addFeature(feat)
    x += x_step

x_beschriftung.updateExtents()
QgsProject.instance().addMapLayer(x_beschriftung, False)
gruppe.addLayer(x_beschriftung)

# Label-Stil: 12 pt, Modus: OverPoint
fmt_x = QgsTextFormat()
fmt_x.setFont(QFont("Arial", SCHRIFTGROESSE_KOORDINATEN))
fmt_x.setSize(SCHRIFTGROESSE_KOORDINATEN)
fmt_x.setColor(QColor(0, 0, 0))

settings_x = QgsPalLayerSettings()
settings_x.enabled = True
settings_x.fieldName = "TEXT"
settings_x.setFormat(fmt_x)
settings_x.placement = QgsPalLayerSettings.Placement.OverPoint
settings_x.xOffset = 0.0
settings_x.yOffset = -0.08
settings_x.dist = 0.0
settings_x.distInMapUnits = False
settings_x.allowUpsideDown = False
settings_x.duplicateLabels = False

x_beschriftung.setLabelsEnabled(True)
x_beschriftung.setLabeling(QgsVectorLayerSimpleLabeling(settings_x))
x_beschriftung.renderer().symbol().setOpacity(0)

# ------------------------------------------------
# 5. Y-BESCHRIFTUNG (12 pt, Modus: OverPoint)
# ------------------------------------------------

y_beschriftung = QgsVectorLayer(f"Point?crs={crs_authid}", "Y_Beschriftung", "memory")
pr_y_beschriftung = y_beschriftung.dataProvider()
pr_y_beschriftung.addAttributes([QgsField("TEXT", QVariant.String), QgsField("Wert", QVariant.Double)])
y_beschriftung.updateFields()

y = y_start
while y <= ymax:
    feat = QgsFeature(y_beschriftung.fields())
    feat["TEXT"] = f"{y:.2f}"
    feat["Wert"] = y
    feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(xmin - 0.08, y)))
    pr_y_beschriftung.addFeature(feat)
    y += y_step

y_beschriftung.updateExtents()
QgsProject.instance().addMapLayer(y_beschriftung, False)
gruppe.addLayer(y_beschriftung)

# Label-Stil: 12 pt, Modus: OverPoint
fmt_y = QgsTextFormat()
fmt_y.setFont(QFont("Arial", SCHRIFTGROESSE_KOORDINATEN))
fmt_y.setSize(SCHRIFTGROESSE_KOORDINATEN)
fmt_y.setColor(QColor(0, 0, 0))

settings_y = QgsPalLayerSettings()
settings_y.enabled = True
settings_y.fieldName = "TEXT"
settings_y.setFormat(fmt_y)
settings_y.placement = QgsPalLayerSettings.Placement.OverPoint
settings_y.xOffset = -0.08
settings_y.yOffset = 0.0
settings_y.dist = 0.0
settings_y.distInMapUnits = False
settings_y.allowUpsideDown = False
settings_y.duplicateLabels = False

y_beschriftung.setLabelsEnabled(True)
y_beschriftung.setLabeling(QgsVectorLayerSimpleLabeling(settings_y))
y_beschriftung.renderer().symbol().setOpacity(0)

# ------------------------------------------------
# 6. X-ACHSENBESCHRIFTUNG (Meter, 14 pt fett, Modus: OverPoint)
# ------------------------------------------------

x_achsen_beschriftung = QgsVectorLayer(f"Point?crs={crs_authid}", "X_Achsenbeschriftung", "memory")
pr_x_achsen = x_achsen_beschriftung.dataProvider()
pr_x_achsen.addAttributes([QgsField("TEXT", QVariant.String), QgsField("ROTATION", QVariant.Double)])
x_achsen_beschriftung.updateFields()

feat = QgsFeature(x_achsen_beschriftung.fields())
feat["TEXT"] = "Meter"
feat["ROTATION"] = 0
feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(xmax + 0.08, ymin - 0.04)))
pr_x_achsen.addFeature(feat)

x_achsen_beschriftung.updateExtents()
QgsProject.instance().addMapLayer(x_achsen_beschriftung, False)
gruppe.addLayer(x_achsen_beschriftung)

# Label-Stil: 14 pt, fett, Modus: OverPoint
fmt_x_achsen = QgsTextFormat()
fmt_x_achsen.setFont(QFont("Arial", SCHRIFTGROESSE_ACHSEN, QFont.Bold))
fmt_x_achsen.setSize(SCHRIFTGROESSE_ACHSEN)
fmt_x_achsen.setColor(QColor(0, 0, 0))

settings_x_achsen = QgsPalLayerSettings()
settings_x_achsen.enabled = True
settings_x_achsen.fieldName = "TEXT"
settings_x_achsen.setFormat(fmt_x_achsen)
settings_x_achsen.placement = QgsPalLayerSettings.Placement.OverPoint
settings_x_achsen.xOffset = 0.0
settings_x_achsen.yOffset = 0.0
settings_x_achsen.dist = 0.0
settings_x_achsen.distInMapUnits = False
settings_x_achsen.allowUpsideDown = False
settings_x_achsen.duplicateLabels = False

x_achsen_beschriftung.setLabelsEnabled(True)
x_achsen_beschriftung.setLabeling(QgsVectorLayerSimpleLabeling(settings_x_achsen))
x_achsen_beschriftung.renderer().symbol().setOpacity(0)

# ------------------------------------------------
# 7. Y-ACHSENBESCHRIFTUNG (Höhe [mNHN], 14 pt fett, Modus: OverPoint)
# ------------------------------------------------

y_achsen_beschriftung = QgsVectorLayer(f"Point?crs={crs_authid}", "Y_Achsenbeschriftung", "memory")
pr_y_achsen = y_achsen_beschriftung.dataProvider()
pr_y_achsen.addAttributes([QgsField("TEXT", QVariant.String), QgsField("ROTATION", QVariant.Double)])
y_achsen_beschriftung.updateFields()

feat = QgsFeature(y_achsen_beschriftung.fields())
feat["TEXT"] = "Höhe\n[mNHN]"  # Zweizeilig
feat["ROTATION"] = 0  # Keine Drehung
feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(xmin - 0.10, ymax + 0.05)))
pr_y_achsen.addFeature(feat)

y_achsen_beschriftung.updateExtents()
QgsProject.instance().addMapLayer(y_achsen_beschriftung, False)
gruppe.addLayer(y_achsen_beschriftung)

# Label-Stil: 14 pt, fett, Modus: OverPoint
fmt_y_achsen = QgsTextFormat()
fmt_y_achsen.setFont(QFont("Arial", SCHRIFTGROESSE_ACHSEN, QFont.Bold))
fmt_y_achsen.setSize(SCHRIFTGROESSE_ACHSEN)
fmt_y_achsen.setColor(QColor(0, 0, 0))

settings_y_achsen = QgsPalLayerSettings()
settings_y_achsen.enabled = True
settings_y_achsen.fieldName = "TEXT"
settings_y_achsen.setFormat(fmt_y_achsen)
settings_y_achsen.placement = QgsPalLayerSettings.Placement.OverPoint
settings_y_achsen.xOffset = 0.0
settings_y_achsen.yOffset = 0.0
settings_y_achsen.dist = 0.0
settings_y_achsen.distInMapUnits = False
settings_y_achsen.allowUpsideDown = False
settings_y_achsen.duplicateLabels = False

y_achsen_beschriftung.setLabelsEnabled(True)
y_achsen_beschriftung.setLabeling(QgsVectorLayerSimpleLabeling(settings_y_achsen))
y_achsen_beschriftung.renderer().symbol().setOpacity(0)

# ------------------------------------------------
# Zoom
# ------------------------------------------------

from qgis.utils import iface
iface.setActiveLayer(achsen)
iface.zoomToActiveLayer()

# ------------------------------------------------
# Meldung
# ------------------------------------------------

msg = (
    "ProfilKoordinatensystem V3_11_DEV\n\n"
    "Feste Styling-Werte:\n"
    "- Achsen, Ticks, Sub-Ticks: Schwarz, 0,1 mm\n"
    "- Koordinatenbeschriftung: 12 pt\n"
    "- Achsenbeschriftung: 14 pt, fett\n"
    "- Modus 'Abstand vom Punkt' (OverPoint) für alle Beschriftungen\n"
    "- X-Achsenbeschriftung: 'Meter' nah an der Achse\n"
    "- Y-Achsenbeschriftung: 'Höhe\\n[mNHN]' zweizeilig, horizontal\n\n"
    f"- Kreuzraster: {kreuz_raster} (Kreuzgröße immer 0,015)\n\n"
    f"Raster X: {x_step} m (Sub-Ticks: {sub_tick_x:.2f} m)\n"
    f"Raster Y: {y_step} m (Sub-Ticks: {sub_tick_y:.2f} m)\n\n"
    f"KBS: {crs_authid}"
)

QMessageBox.information(None, "ProfilKoordinatensystem V3_7_DEV", msg)
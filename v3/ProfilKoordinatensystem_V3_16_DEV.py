from qgis.PyQt.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QInputDialog,
    QLabel,
    QMessageBox,
    QVBoxLayout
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
from qgis.core import QgsUnitTypes

# ------------------------------------------------
# FESTE DARSTELLUNG
# ------------------------------------------------

OFFSET_LINKS = 0.35
OFFSET_UNTEN = 0.35

KREUZ_STRICH = 0.15
TICK = 0.03
SUB_TICK = TICK / 2

LINIEN_BREITE = 0.1

# Schriftgroessen: Referenz ist der Layout-Massstab 1:20 (DIN 6776 / ISO 3098:
# 2,5 mm Koordinatenwerte, 3,5 mm fett fuer Achsentitel auf dem Papier).
# Die Werte werden in Karteneinheit (Meter) umgerechnet, damit die Schrift
# beim Massstabswechsel proportional mitskaliert (wie eine Zeichnung).
LAYOUT_MASSSTAB = 20

SCHRIFTGROESSE_KOORDINATEN_MM = 2.5
SCHRIFTGROESSE_ACHSEN_MM = 3.5

SCHRIFTGROESSE_KOORDINATEN_M = SCHRIFTGROESSE_KOORDINATEN_MM * LAYOUT_MASSSTAB / 1000.0
SCHRIFTGROESSE_ACHSEN_M = SCHRIFTGROESSE_ACHSEN_MM * LAYOUT_MASSSTAB / 1000.0

# Label-Versatz-Paare (mm bei 1:20) und Umrechnung in Meter
VERSATZ_X = (0.0, 2.0)
VERSATZ_Y = (-2.0, 0.0)
VERSATZ_Y_ACHSENTITEL = (0.0, -3.5)


def mm_nach_m(wert_mm):
    return wert_mm * LAYOUT_MASSSTAB / 1000.0

KREUZ_GROESSE = 0.015

projekt_crs = QgsProject.instance().crs()
crs_authid = projekt_crs.authid()
if not crs_authid:
    raise ValueError("Projekt-CRS hat keine gültige Auth-ID.")

rasters = []
for lyr in QgsProject.instance().mapLayers().values():
    if isinstance(lyr, QgsRasterLayer):
        rasters.append(lyr)

if not rasters:
    raise Exception("Keine Rasterlayer gefunden.")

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

profil_breite = rxmax - rxmin
profil_hoehe = rymax - rymin

SKALIERUNG = max(
    min(profil_breite, profil_hoehe) / 10.0,
    0.1
)
if SKALIERUNG < 1.0:
    SKALIERUNG = 1.0

OFFSET_LINKS_SKAL = OFFSET_LINKS * SKALIERUNG
OFFSET_UNTEN_SKAL = OFFSET_UNTEN * SKALIERUNG
KREUZ_GROESSE_SKAL = KREUZ_GROESSE * SKALIERUNG
LABEL_ABSTAND = 0.08 * SKALIERUNG
TICK_SKAL = TICK * SKALIERUNG
SUB_TICK_SKAL = SUB_TICK * SKALIERUNG

xmin = rxmin - OFFSET_LINKS_SKAL
xmax = rxmax
ymin = rymin - OFFSET_UNTEN_SKAL
ymax = rymax

def raster_abfrage():

    dialog = QDialog(None)
    dialog.setWindowTitle("Raster-Abstände")

    layout = QVBoxLayout(dialog)

    layout.addWidget(QLabel("X-Achse (Stationierung):"))

    spin_x = QDoubleSpinBox(dialog)
    spin_x.setRange(0.1, 100.0)
    spin_x.setSingleStep(0.1)
    spin_x.setDecimals(2)
    spin_x.setValue(1.0)
    spin_x.setSuffix(" m")
    layout.addWidget(spin_x)

    layout.addWidget(QLabel("X Sub-Tick-Intervall (Zwischenticks):"))

    spin_sub_x = QDoubleSpinBox(dialog)
    spin_sub_x.setRange(0.05, spin_x.value())
    spin_sub_x.setSingleStep(0.1)
    spin_sub_x.setDecimals(2)
    spin_sub_x.setValue(0.5)
    spin_sub_x.setSuffix(" m")
    layout.addWidget(spin_sub_x)

    layout.addWidget(QLabel("Y-Achse (Höhe):"))

    spin_y = QDoubleSpinBox(dialog)
    spin_y.setRange(0.1, 100.0)
    spin_y.setSingleStep(0.1)
    spin_y.setDecimals(2)
    spin_y.setValue(0.5)
    spin_y.setSuffix(" m")
    layout.addWidget(spin_y)

    layout.addWidget(QLabel("Y Sub-Tick-Intervall (Zwischenticks):"))

    spin_sub_y = QDoubleSpinBox(dialog)
    spin_sub_y.setRange(0.05, spin_y.value())
    spin_sub_y.setSingleStep(0.1)
    spin_sub_y.setDecimals(2)
    spin_sub_y.setValue(0.1)
    spin_sub_y.setSuffix(" m")
    layout.addWidget(spin_sub_y)

    button = QDialogButtonBox(
        QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
        parent=dialog
    )
    button.accepted.connect(dialog.accept)
    button.rejected.connect(dialog.reject)
    layout.addWidget(button)

    dialog.resize(320, 380)

    if dialog.exec_() != QDialog.Accepted:
        raise Exception("Abbruch")

    return (
        spin_x.value(),
        spin_sub_x.value(),
        spin_y.value(),
        spin_sub_y.value()
    )

x_step, sub_tick_x, y_step, sub_tick_y = raster_abfrage()

if sub_tick_x >= x_step:
    raise Exception("X Sub-Tick-Intervall muss kleiner als Raster X sein.")

if sub_tick_y >= y_step:
    raise Exception("Y Sub-Tick-Intervall muss kleiner als Raster Y sein.")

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

if kreuz_raster == "0,5 x 0,5":
    KREUZ_ABSTAND_X = 0.5
    KREUZ_ABSTAND_Y = 0.5
else:
    KREUZ_ABSTAND_X = 1.0
    KREUZ_ABSTAND_Y = 1.0

x_start = 0 if xmin <= 0 else (round(xmin / x_step) * x_step)
y_start = round(rymin / y_step) * y_step
if (y_start - rymin) > y_step / 2:
    y_start -= y_step

root = QgsProject.instance().layerTreeRoot()
gruppe = root.addGroup("Koordinatenraster Profil")

achsen = QgsVectorLayer(f"LineString?crs={crs_authid}", "Achsen", "memory")
pr_achsen = achsen.dataProvider()
pr_achsen.addAttributes([QgsField("Typ", QVariant.String)])
achsen.updateFields()

feat = QgsFeature(achsen.fields())
feat["Typ"] = "X-Achse"
feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(xmin, ymin), QgsPointXY(xmax, ymin)]))
pr_achsen.addFeature(feat)

feat = QgsFeature(achsen.fields())
feat["Typ"] = "Y-Achse"
feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(xmin, ymin), QgsPointXY(xmin, ymax)]))
pr_achsen.addFeature(feat)

achsen.updateExtents()
QgsProject.instance().addMapLayer(achsen, False)
gruppe.addLayer(achsen)

symbol_achsen = QgsSymbol.defaultSymbol(achsen.geometryType())
symbol_layer_achsen = QgsSimpleLineSymbolLayer.create({
    'color': '0,0,0',
    'width': LINIEN_BREITE,
    'width_unit': QgsUnitTypes.RenderMillimeters
})
symbol_achsen.deleteSymbolLayer(0)
symbol_achsen.appendSymbolLayer(symbol_layer_achsen)
achsen.renderer().setSymbol(symbol_achsen)

ticks = QgsVectorLayer(f"LineString?crs={crs_authid}", "Ticks und Sub-Ticks", "memory")
pr_ticks = ticks.dataProvider()
pr_ticks.addAttributes([QgsField("Typ", QVariant.String), QgsField("Laenge", QVariant.Double)])
ticks.updateFields()

x = x_start
while x <= xmax:
    feat = QgsFeature(ticks.fields())
    feat["Typ"] = "Haupt-Tick X"
    feat["Laenge"] = TICK
    feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(x, ymin), QgsPointXY(x, ymin - TICK_SKAL)]))
    pr_ticks.addFeature(feat)

    if sub_tick_x > 0:
        sub_x = x + sub_tick_x
        while sub_x < x + x_step - 0.000001 and sub_x <= xmax:
            sub_feat = QgsFeature(ticks.fields())
            sub_feat["Typ"] = "Sub-Tick X"
            sub_feat["Laenge"] = SUB_TICK
            sub_feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(sub_x, ymin), QgsPointXY(sub_x, ymin - SUB_TICK)]))
            pr_ticks.addFeature(sub_feat)
            sub_x += sub_tick_x
    x += x_step

y = y_start
while y <= ymax:
    feat = QgsFeature(ticks.fields())
    feat["Typ"] = "Haupt-Tick Y"
    feat["Laenge"] = TICK
    feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(xmin, y), QgsPointXY(xmin - TICK_SKAL, y)]))
    pr_ticks.addFeature(feat)

    if sub_tick_y > 0:
        sub_y = y + sub_tick_y
        while sub_y < y + y_step - 0.000001 and sub_y <= ymax:
            sub_feat = QgsFeature(ticks.fields())
            sub_feat["Typ"] = "Sub-Tick Y"
            sub_feat["Laenge"] = SUB_TICK
            sub_feat.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(xmin, sub_y), QgsPointXY(xmin - SUB_TICK_SKAL, sub_y)]))
            pr_ticks.addFeature(sub_feat)
            sub_y += sub_tick_y
    y += y_step

ticks.updateExtents()
QgsProject.instance().addMapLayer(ticks, False)
gruppe.addLayer(ticks)

symbol_ticks = QgsSymbol.defaultSymbol(ticks.geometryType())
symbol_layer_ticks = QgsSimpleLineSymbolLayer.create({
    'color': '0,0,0',
    'width': LINIEN_BREITE,
    'width_unit': QgsUnitTypes.RenderMillimeters
})
symbol_ticks.deleteSymbolLayer(0)
symbol_ticks.appendSymbolLayer(symbol_layer_ticks)
ticks.renderer().setSymbol(symbol_ticks)

kreuze = QgsVectorLayer(f"LineString?crs={crs_authid}", "Kreuze", "memory")
pr_kreuze = kreuze.dataProvider()
pr_kreuze.addAttributes([QgsField("Typ", QVariant.String)])
kreuze.updateFields()

x = x_start
while x <= xmax:
    y = y_start
    while y <= ymax:
        feat = QgsFeature(kreuze.fields())
        feat["Typ"] = "Kreuz horizontal"
        feat.setGeometry(QgsGeometry.fromPolylineXY([
            QgsPointXY(x - KREUZ_GROESSE_SKAL, y),
            QgsPointXY(x + KREUZ_GROESSE_SKAL, y)
        ]))
        pr_kreuze.addFeature(feat)

        feat = QgsFeature(kreuze.fields())
        feat["Typ"] = "Kreuz vertikal"
        feat.setGeometry(QgsGeometry.fromPolylineXY([
            QgsPointXY(x, y - KREUZ_GROESSE_SKAL),
            QgsPointXY(x, y + KREUZ_GROESSE_SKAL)
        ]))
        pr_kreuze.addFeature(feat)

        y += KREUZ_ABSTAND_Y
    x += KREUZ_ABSTAND_X

kreuze.updateExtents()
QgsProject.instance().addMapLayer(kreuze, False)
gruppe.addLayer(kreuze)

kreuze.renderer().symbol().setColor(QColor(128, 128, 128))
kreuze.renderer().symbol().setWidth(KREUZ_STRICH)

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
    feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x, ymin)))
    pr_x_beschriftung.addFeature(feat)
    x += x_step

x_beschriftung.updateExtents()
QgsProject.instance().addMapLayer(x_beschriftung, False)
gruppe.addLayer(x_beschriftung)

fmt_x = QgsTextFormat()
fmt_x.setFont(QFont("Arial"))
fmt_x.setSize(SCHRIFTGROESSE_KOORDINATEN_M)
fmt_x.setSizeUnit(QgsUnitTypes.RenderMapUnits)
fmt_x.setColor(QColor(0, 0, 0))

settings_x = QgsPalLayerSettings()
settings_x.enabled = True
settings_x.fieldName = "TEXT"
settings_x.setFormat(fmt_x)
settings_x.placement = QgsPalLayerSettings.Placement.OverPoint
settings_x.quadOffset = QgsPalLayerSettings.QuadrantBelow
settings_x.xOffset = mm_nach_m(VERSATZ_X[0])
settings_x.yOffset = mm_nach_m(VERSATZ_X[1])
settings_x.offsetUnits = QgsUnitTypes.RenderMapUnits
settings_x.dist = 0.0
settings_x.distInMapUnits = False
settings_x.allowUpsideDown = False
settings_x.duplicateLabels = False

x_beschriftung.setLabelsEnabled(True)
x_beschriftung.setLabeling(QgsVectorLayerSimpleLabeling(settings_x))
x_beschriftung.renderer().symbol().setOpacity(0)

y_beschriftung = QgsVectorLayer(f"Point?crs={crs_authid}", "Y_Beschriftung", "memory")
pr_y_beschriftung = y_beschriftung.dataProvider()
pr_y_beschriftung.addAttributes([QgsField("TEXT", QVariant.String), QgsField("Wert", QVariant.Double)])
y_beschriftung.updateFields()

y = y_start
while y <= ymax:
    feat = QgsFeature(y_beschriftung.fields())
    feat["TEXT"] = f"{y:.2f}"
    feat["Wert"] = y
    feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(xmin, y)))
    pr_y_beschriftung.addFeature(feat)
    y += y_step

y_beschriftung.updateExtents()
QgsProject.instance().addMapLayer(y_beschriftung, False)
gruppe.addLayer(y_beschriftung)

fmt_y = QgsTextFormat()
fmt_y.setFont(QFont("Arial"))
fmt_y.setSize(SCHRIFTGROESSE_KOORDINATEN_M)
fmt_y.setSizeUnit(QgsUnitTypes.RenderMapUnits)
fmt_y.setColor(QColor(0, 0, 0))

settings_y = QgsPalLayerSettings()
settings_y.enabled = True
settings_y.fieldName = "TEXT"
settings_y.setFormat(fmt_y)
settings_y.placement = QgsPalLayerSettings.Placement.OverPoint
settings_y.quadOffset = QgsPalLayerSettings.QuadrantLeft
settings_y.xOffset = mm_nach_m(VERSATZ_Y[0])
settings_y.yOffset = mm_nach_m(VERSATZ_Y[1])
settings_y.offsetUnits = QgsUnitTypes.RenderMapUnits
settings_y.dist = 0.0
settings_y.distInMapUnits = False
settings_y.allowUpsideDown = False
settings_y.duplicateLabels = False

y_beschriftung.setLabelsEnabled(True)
y_beschriftung.setLabeling(QgsVectorLayerSimpleLabeling(settings_y))
y_beschriftung.renderer().symbol().setOpacity(0)

x_achsen_beschriftung = QgsVectorLayer(f"Point?crs={crs_authid}", "X_Achsenbeschriftung", "memory")
pr_x_achsen = x_achsen_beschriftung.dataProvider()
pr_x_achsen.addAttributes([QgsField("TEXT", QVariant.String), QgsField("ROTATION", QVariant.Double)])
x_achsen_beschriftung.updateFields()

feat = QgsFeature(x_achsen_beschriftung.fields())
feat["TEXT"] = "Meter"
feat["ROTATION"] = 0
feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(xmax + LABEL_ABSTAND, ymin - LABEL_ABSTAND / 2)))
pr_x_achsen.addFeature(feat)

x_achsen_beschriftung.updateExtents()
QgsProject.instance().addMapLayer(x_achsen_beschriftung, False)
gruppe.addLayer(x_achsen_beschriftung)

font_x_achsen = QFont("Arial")
font_x_achsen.setBold(True)
fmt_x_achsen = QgsTextFormat()
fmt_x_achsen.setFont(font_x_achsen)
fmt_x_achsen.setSize(SCHRIFTGROESSE_ACHSEN_M)
fmt_x_achsen.setSizeUnit(QgsUnitTypes.RenderMapUnits)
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

y_achsen_beschriftung = QgsVectorLayer(f"Point?crs={crs_authid}", "Y_Achsenbeschriftung", "memory")
pr_y_achsen = y_achsen_beschriftung.dataProvider()
pr_y_achsen.addAttributes([QgsField("TEXT", QVariant.String), QgsField("ROTATION", QVariant.Double)])
y_achsen_beschriftung.updateFields()

feat = QgsFeature(y_achsen_beschriftung.fields())
feat["TEXT"] = "Höhe\n[mNHN]"
feat["ROTATION"] = 0
feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(xmin - LABEL_ABSTAND * 1.25, ymax + LABEL_ABSTAND * 0.625)))
pr_y_achsen.addFeature(feat)

y_achsen_beschriftung.updateExtents()
QgsProject.instance().addMapLayer(y_achsen_beschriftung, False)
gruppe.addLayer(y_achsen_beschriftung)

font_y_achsen = QFont("Arial")
font_y_achsen.setBold(True)
fmt_y_achsen = QgsTextFormat()
fmt_y_achsen.setFont(font_y_achsen)
fmt_y_achsen.setSize(SCHRIFTGROESSE_ACHSEN_M)
fmt_y_achsen.setSizeUnit(QgsUnitTypes.RenderMapUnits)
fmt_y_achsen.setColor(QColor(0, 0, 0))

settings_y_achsen = QgsPalLayerSettings()
settings_y_achsen.enabled = True
settings_y_achsen.fieldName = "TEXT"
settings_y_achsen.setFormat(fmt_y_achsen)
settings_y_achsen.placement = QgsPalLayerSettings.Placement.OverPoint
settings_y_achsen.xOffset = mm_nach_m(VERSATZ_Y_ACHSENTITEL[0])
settings_y_achsen.yOffset = mm_nach_m(VERSATZ_Y_ACHSENTITEL[1])
settings_y_achsen.offsetUnits = QgsUnitTypes.RenderMapUnits
settings_y_achsen.dist = 0.0
settings_y_achsen.distInMapUnits = False
settings_y_achsen.allowUpsideDown = False
settings_y_achsen.duplicateLabels = False

y_achsen_beschriftung.setLabelsEnabled(True)
y_achsen_beschriftung.setLabeling(QgsVectorLayerSimpleLabeling(settings_y_achsen))
y_achsen_beschriftung.renderer().symbol().setOpacity(0)

from qgis.utils import iface
iface.setActiveLayer(achsen)
iface.zoomToActiveLayer()

msg = (
    "ProfilKoordinatensystem V3_16_DEV\n\n"
    "Feste Styling-Werte:\n"
    "- Achsen, Ticks, Sub-Ticks: Schwarz, 0,1 mm\n"
    "- Koordinatenbeschriftung: 12 pt\n"
    "- Achsenbeschriftung: 14 pt, fett\n"
    "- X-Achsenbeschriftung: 'Meter' nah an der Achse\n"
    "- Y-Achsenbeschriftung: zweizeilig, horizontal\n\n"
    f"Kreuzraster: {kreuz_raster}\n\n"
    f"Raster X: {x_step} m (Sub-Ticks: {sub_tick_x:.2f} m)\n"
    f"Raster Y: {y_step} m (Sub-Ticks: {sub_tick_y:.2f} m)\n\n"
    f"KBS: {crs_authid}"
)

QMessageBox.information(None, "ProfilKoordinatensystem V3_16_DEV", msg)

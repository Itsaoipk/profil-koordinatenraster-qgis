"""ProfilKoordinatensystem V3.18 (DEV)

Zeichnet automatisch ein Koordinatenraster (Achsen, Ticks, Sub-Ticks,
Kreuzraster, Beschriftungen) ueber alle Rasterlayer im QGIS-Projekt.

Struktur: Klassen mit klar getrennten Verantworklichkeiten als
Vorbereitung auf ein QGIS-Plugin (Menueeintrag).
"""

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
    QgsSimpleLineSymbolLayer,
    QgsSymbol,
    QgsUnitTypes
)

from qgis.PyQt.QtGui import (
    QColor,
    QFont
)

from qgis.PyQt.QtCore import QVariant


# ------------------------------------------------
# KONSTANTEN (feste Darstellung)
# ------------------------------------------------

OFFSET_LINKS = 0.35
OFFSET_UNTEN = 0.35

KREUZ_STRICH = 0.15
TICK = 0.03
SUB_TICK = TICK / 2

LINIEN_BREITE = 0.1

# Schriftgroessen: Referenz ist der Layout-Massstab 1:20 (DIN 6776/ISO 3098:
# 2,5 mm Koordinatenwerte, 3,5 mm fett fuer Achsentitel auf dem Papier).
# Umrechnung in Karteneinheit (Meter), damit die Schrift beim Massstabswechsel
# proportional mitskaliert (wie eine Zeichnung).
LAYOUT_MASSSTAB = 20

SCHRIFTGROESSE_KOORDINATEN_MM = 2.5
SCHRIFTGROESSE_ACHSEN_MM = 3.5

SCHRIFTGROESSE_KOORDINATEN_M = (
    SCHRIFTGROESSE_KOORDINATEN_MM * LAYOUT_MASSSTAB / 1000.0
)
SCHRIFTGROESSE_ACHSEN_M = (
    SCHRIFTGROESSE_ACHSEN_MM * LAYOUT_MASSSTAB / 1000.0
)

VERSATZ_X = (0.0, 2.0)
VERSATZ_Y = (-2.0, 0.0)
VERSATZ_Y_ACHSENTITEL = (-0.07, -0.07)

KREUZ_GROESSE = 0.015


def mm_nach_m(wert_mm):
    return wert_mm * LAYOUT_MASSSTAB / 1000.0


class RasterParameterDialog:
    """Fragt die Raster-Abstaende in einem gemeinsamen Dialog ab."""

    @staticmethod
    def abfragen():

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

    @staticmethod
    def kreuzraster_abfragen():

        wahl, ok = QInputDialog.getItem(
            None,
            "Kreuzraster",
            "Abstand der Kreuze [m]:",
            ["0,5 x 0,5", "1 x 1"],
            0,
            False
        )

        if not ok:
            raise Exception("Abbruch")

        if wahl == "0,5 x 0,5":
            return 0.5, 0.5

        return 1.0, 1.0


class ProfilAusdehnung:
    """Ermittelt die Gesamt-Ausdehnung aller Rasterlayer im Projekt."""

    def __init__(self):
        pass

    @staticmethod
    def ermitteln():

        projekt_crs = QgsProject.instance().crs()
        crs_authid = projekt_crs.authid()

        if not crs_authid:
            raise ValueError("Projekt-CRS hat keine gültige Auth-ID.")

        rasters = [
            lyr for lyr in QgsProject.instance().mapLayers().values()
            if isinstance(lyr, QgsRasterLayer)
        ]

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

        skalierung = max(min(profil_breite, profil_hoehe) / 10.0, 0.1)
        if skalierung < 1.0:
            skalierung = 1.0

        return {
            "crs_authid": crs_authid,
            "rxmin": rxmin,
            "rxmax": rxmax,
            "rymin": rymin,
            "rymax": rymax,
            "skalierung": skalierung
        }


class RasterZeichner:
    """Erzeugt alle Layer des Koordinatenrasters mit Styling und Labeling."""

    def __init__(self, ausdehnung, parameter):

        self.crs = ausdehnung["crs_authid"]
        self.skalierung = ausdehnung["skalierung"]

        self.xmin = ausdehnung["rxmin"] - OFFSET_LINKS * self.skalierung
        self.xmax = ausdehnung["rxmax"]
        self.ymin = ausdehnung["rymin"] - OFFSET_UNTEN * self.skalierung
        self.ymax = ausdehnung["rymax"]

        self.x_step = parameter["x_step"]
        self.sub_tick_x = parameter["sub_tick_x"]
        self.y_step = parameter["y_step"]
        self.sub_tick_y = parameter["sub_tick_y"]
        self.kreuz_abstand_x = parameter["kreuz_abstand_x"]
        self.kreuz_abstand_y = parameter["kreuz_abstand_y"]

        self.kreuz_groesse = KREUZ_GROESSE * self.skalierung
        self.label_abstand = 0.08 * self.skalierung
        self.tick = TICK * self.skalierung
        self.sub_tick = SUB_TICK * self.skalierung

        root = QgsProject.instance().layerTreeRoot()
        self.gruppe = root.addGroup("Koordinatenraster Profil")

    def layer_anlegen(self, geom_typ, name, felder):

        layer = QgsVectorLayer(
            f"{geom_typ}?crs={self.crs}",
            name,
            "memory"
        )

        provider = layer.dataProvider()
        provider.addAttributes(felder)
        layer.updateFields()

        QgsProject.instance().addMapLayer(layer, False)
        self.gruppe.addLayer(layer)

        return layer

    @staticmethod
    def linien_styling(layer, farbe_rgb="0,0,0", breite_mm=LINIEN_BREITE):

        symbol = QgsSymbol.defaultSymbol(layer.geometryType())
        symbol_layer = QgsSimpleLineSymbolLayer.create({
            'color': farbe_rgb,
            'width': breite_mm,
            'width_unit': QgsUnitTypes.RenderMillimeters
        })
        symbol.deleteSymbolLayer(0)
        symbol.appendSymbolLayer(symbol_layer)
        layer.renderer().setSymbol(symbol)

    def achsen_layer(self):

        layer = self.layer_anlegen(
            "LineString", "Achsen",
            [QgsField("Typ", QVariant.String)]
        )
        provider = layer.dataProvider()

        for typ, p1, p2 in [
            ("X-Achse",
             QgsPointXY(self.xmin, self.ymin),
             QgsPointXY(self.xmax, self.ymin)),
            ("Y-Achse",
             QgsPointXY(self.xmin, self.ymin),
             QgsPointXY(self.xmin, self.ymax))
        ]:
            feat = QgsFeature(layer.fields())
            feat["Typ"] = typ
            feat.setGeometry(QgsGeometry.fromPolylineXY([p1, p2]))
            provider.addFeature(feat)

        layer.updateExtents()
        self.linien_styling(layer)

        return layer

    def ticks_layer(self):

        layer = self.layer_anlegen(
            "LineString", "Ticks und Sub-Ticks",
            [
                QgsField("Typ", QVariant.String),
                QgsField("Laenge", QVariant.Double)
            ]
        )
        provider = layer.dataProvider()

        x_start = self.startwert_x()
        y_start = self.startwert_y()

        x = x_start
        while x <= self.xmax:

            feat = QgsFeature(layer.fields())
            feat["Typ"] = "Haupt-Tick X"
            feat["Laenge"] = TICK
            feat.setGeometry(QgsGeometry.fromPolylineXY([
                QgsPointXY(x, self.ymin),
                QgsPointXY(x, self.ymin - self.tick)
            ]))
            provider.addFeature(feat)

            if self.sub_tick_x > 0:
                sub_x = x + self.sub_tick_x
                while (
                    sub_x < x + self.x_step - 0.000001
                    and sub_x <= self.xmax
                ):
                    sub_feat = QgsFeature(layer.fields())
                    sub_feat["Typ"] = "Sub-Tick X"
                    sub_feat["Laenge"] = SUB_TICK
                    sub_feat.setGeometry(QgsGeometry.fromPolylineXY([
                        QgsPointXY(sub_x, self.ymin),
                        QgsPointXY(sub_x, self.ymin - self.sub_tick)
                    ]))
                    provider.addFeature(sub_feat)
                    sub_x += self.sub_tick_x
            x += self.x_step

        y = y_start
        while y <= self.ymax:

            feat = QgsFeature(layer.fields())
            feat["Typ"] = "Haupt-Tick Y"
            feat["Laenge"] = TICK
            feat.setGeometry(QgsGeometry.fromPolylineXY([
                QgsPointXY(self.xmin, y),
                QgsPointXY(self.xmin - self.tick, y)
            ]))
            provider.addFeature(feat)

            if self.sub_tick_y > 0:
                sub_y = y + self.sub_tick_y
                while (
                    sub_y < y + self.y_step - 0.000001
                    and sub_y <= self.ymax
                ):
                    sub_feat = QgsFeature(layer.fields())
                    sub_feat["Typ"] = "Sub-Tick Y"
                    sub_feat["Laenge"] = SUB_TICK
                    sub_feat.setGeometry(QgsGeometry.fromPolylineXY([
                        QgsPointXY(self.xmin, sub_y),
                        QgsPointXY(self.xmin - self.sub_tick, sub_y)
                    ]))
                    provider.addFeature(sub_feat)
                    sub_y += self.sub_tick_y
            y += self.y_step

        layer.updateExtents()
        self.linien_styling(layer)

        return layer

    def kreuze_layer(self):

        layer = self.layer_anlegen(
            "LineString", "Kreuze",
            [QgsField("Typ", QVariant.String)]
        )
        provider = layer.dataProvider()

        x_start = self.startwert_x()
        y_start = self.startwert_y()

        x = x_start
        while x <= self.xmax:
            y = y_start
            while y <= self.ymax:

                feat = QgsFeature(layer.fields())
                feat["Typ"] = "Kreuz horizontal"
                feat.setGeometry(QgsGeometry.fromPolylineXY([
                    QgsPointXY(x - self.kreuz_groesse, y),
                    QgsPointXY(x + self.kreuz_groesse, y)
                ]))
                provider.addFeature(feat)

                feat = QgsFeature(layer.fields())
                feat["Typ"] = "Kreuz vertikal"
                feat.setGeometry(QgsGeometry.fromPolylineXY([
                    QgsPointXY(x, y - self.kreuz_groesse),
                    QgsPointXY(x, y + self.kreuz_groesse)
                ]))
                provider.addFeature(feat)

                y += self.kreuz_abstand_y
            x += self.kreuz_abstand_x

        layer.updateExtents()

        layer.renderer().symbol().setColor(QColor(128, 128, 128))
        layer.renderer().symbol().setWidth(KREUZ_STRICH)

        return layer

    def startwert_x(self):
        if self.xmin <= 0:
            return 0
        return round(self.xmin / self.x_step) * self.x_step

    def startwert_y(self):

        rymin = self.ymin + OFFSET_UNTEN * self.skalierung

        start = round(rymin / self.y_step) * self.y_step

        if (start - rymin) > self.y_step / 2:
            start -= self.y_step

        return start

    @staticmethod
    def text_format(groesse_m, fett=False):

        font = QFont("Arial")
        font.setBold(fett)

        fmt = QgsTextFormat()
        fmt.setFont(font)
        fmt.setSize(groesse_m)
        fmt.setSizeUnit(QgsUnitTypes.RenderMapUnits)
        fmt.setColor(QColor(0, 0, 0))

        return fmt

    @staticmethod
    def label_settings(fmt, quadrant=None):

        settings = QgsPalLayerSettings()
        settings.enabled = True
        settings.fieldName = "TEXT"
        settings.setFormat(fmt)
        settings.placement = QgsPalLayerSettings.Placement.OverPoint

        if quadrant is not None:
            settings.quadOffset = quadrant

        settings.dist = 0.0
        settings.distInMapUnits = False
        settings.allowUpsideDown = False
        settings.duplicateLabels = False

        return settings

    @staticmethod
    def labeling_aktivieren(layer, settings):

        layer.setLabelsEnabled(True)
        layer.setLabeling(QgsVectorLayerSimpleLabeling(settings))
        layer.renderer().symbol().setOpacity(0)

    def x_beschriftung_layer(self):

        layer = self.layer_anlegen(
            "Point", "X_Beschriftung",
            [
                QgsField("TEXT", QVariant.String),
                QgsField("Wert", QVariant.Double)
            ]
        )
        provider = layer.dataProvider()

        x_start = self.startwert_x()

        x = x_start
        while x <= self.xmax:

            feat = QgsFeature(layer.fields())

            if abs(x - round(x)) < 0.0001:
                txt = str(int(round(x)))
            else:
                txt = f"{x:.1f}"

            feat["TEXT"] = txt
            feat["Wert"] = x
            feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x, self.ymin)))
            provider.addFeature(feat)
            x += self.x_step

        layer.updateExtents()

        settings = self.label_settings(
            self.text_format(SCHRIFTGROESSE_KOORDINATEN_M),
            QgsPalLayerSettings.QuadrantBelow
        )
        settings.xOffset = mm_nach_m(VERSATZ_X[0])
        settings.yOffset = mm_nach_m(VERSATZ_X[1])
        settings.offsetUnits = QgsUnitTypes.RenderMapUnits

        self.labeling_aktivieren(layer, settings)

        return layer

    def y_beschriftung_layer(self):

        layer = self.layer_anlegen(
            "Point", "Y_Beschriftung",
            [
                QgsField("TEXT", QVariant.String),
                QgsField("Wert", QVariant.Double)
            ]
        )
        provider = layer.dataProvider()

        y_start = self.startwert_y()

        y = y_start
        while y <= self.ymax:

            feat = QgsFeature(layer.fields())
            feat["TEXT"] = f"{y:.2f}"
            feat["Wert"] = y
            feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(self.xmin, y)))
            provider.addFeature(feat)
            y += self.y_step

        layer.updateExtents()

        settings = self.label_settings(
            self.text_format(SCHRIFTGROESSE_KOORDINATEN_M),
            QgsPalLayerSettings.QuadrantLeft
        )
        settings.xOffset = mm_nach_m(VERSATZ_Y[0])
        settings.yOffset = mm_nach_m(VERSATZ_Y[1])
        settings.offsetUnits = QgsUnitTypes.RenderMapUnits

        self.labeling_aktivieren(layer, settings)

        return layer

    def x_achsen_titel_layer(self):

        layer = self.layer_anlegen(
            "Point", "X_Achsenbeschriftung",
            [
                QgsField("TEXT", QVariant.String),
                QgsField("ROTATION", QVariant.Double)
            ]
        )
        provider = layer.dataProvider()

        feat = QgsFeature(layer.fields())
        feat["TEXT"] = "Meter"
        feat["ROTATION"] = 0
        feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(
            self.xmax + self.label_abstand,
            self.ymin - self.label_abstand / 2
        )))
        provider.addFeature(feat)

        layer.updateExtents()

        settings = self.label_settings(
            self.text_format(SCHRIFTGROESSE_ACHSEN_M, fett=True)
        )
        settings.xOffset = 0.0
        settings.yOffset = 0.0

        self.labeling_aktivieren(layer, settings)

        return layer

    def y_achsen_titel_layer(self):

        layer = self.layer_anlegen(
            "Point", "Y_Achsenbeschriftung",
            [
                QgsField("TEXT", QVariant.String),
                QgsField("ROTATION", QVariant.Double)
            ]
        )
        provider = layer.dataProvider()

        feat = QgsFeature(layer.fields())
        feat["TEXT"] = "Höhe\n[mNHN]"
        feat["ROTATION"] = 0
        feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(
            self.xmin - self.label_abstand * 1.25,
            self.ymax + self.label_abstand * 0.625
        )))
        provider.addFeature(feat)

        layer.updateExtents()

        settings = self.label_settings(
            self.text_format(SCHRIFTGROESSE_ACHSEN_M, fett=True)
        )
        settings.xOffset = VERSATZ_Y_ACHSENTITEL[0]
        settings.yOffset = VERSATZ_Y_ACHSENTITEL[1]
        settings.offsetUnits = QgsUnitTypes.RenderMapUnits

        self.labeling_aktivieren(layer, settings)

        return layer


class ProfilKoordinatensystem:
    """Steuerklasse: fuehrt alle Schritte des Imports aus."""

    VERSION = "V3_18_DEV"

    def __init__(self, iface=None):
        self.iface = iface

    def initGui(self):
        pass

    def unload(self):
        pass

    def run(self):
        try:
            self.ausfuehren()
        except Exception as fehler:
            QMessageBox.critical(
                None,
                "ProfilKoordinatensystem",
                str(fehler)
            )

    def ausfuehren(self):

        ausdehnung = ProfilAusdehnung.ermitteln()

        x_step, sub_tick_x, y_step, sub_tick_y = (
            RasterParameterDialog.abfragen()
        )

        if sub_tick_x >= x_step:
            raise Exception(
                "X Sub-Tick-Intervall muss kleiner als Raster X sein."
            )

        if sub_tick_y >= y_step:
            raise Exception(
                "Y Sub-Tick-Intervall muss kleiner als Raster Y sein."
            )

        kreuz_abstand_x, kreuz_abstand_y = (
            RasterParameterDialog.kreuzraster_abfragen()
        )

        parameter = {
            "x_step": x_step,
            "sub_tick_x": sub_tick_x,
            "y_step": y_step,
            "sub_tick_y": sub_tick_y,
            "kreuz_abstand_x": kreuz_abstand_x,
            "kreuz_abstand_y": kreuz_abstand_y
        }

        zeichner = RasterZeichner(ausdehnung, parameter)

        achsen = zeichner.achsen_layer()
        zeichner.ticks_layer()
        zeichner.kreuze_layer()
        zeichner.x_beschriftung_layer()
        zeichner.y_beschriftung_layer()
        zeichner.x_achsen_titel_layer()
        zeichner.y_achsen_titel_layer()

        if self.iface is not None:
            self.iface.setActiveLayer(achsen)
            self.iface.zoomToActiveLayer()

        msg = (
            "ProfilKoordinatensystem {}\n\n".format(self.VERSION)
            + "Feste Styling-Werte:\n"
            "- Achsen, Ticks, Sub-Ticks: Schwarz, 0,1 mm\n"
            "- Koordinatenbeschriftung: 2,5 mm bei 1:20 (DIN-Konvention)\n"
            "- Achsenbeschriftung: 3,5 mm bei 1:20, fett\n"
            "- Schrift und Versatz skalieren mit dem Maßstab mit\n\n"
            "Raster X: {} m (Sub-Ticks: {:.2f} m)\n".format(x_step, sub_tick_x)
            + "Raster Y: {} m (Sub-Ticks: {:.2f} m)\n\n".format(y_step, sub_tick_y)
            + "KBS: {}".format(ausdehnung["crs_authid"])
        )

        QMessageBox.information(
            None,
            "ProfilKoordinatensystem " + self.VERSION,
            msg
        )


# Konsolen-Skript: Ausfuehren beim Laden (wie bisher gewohnt)
from qgis.utils import iface
ProfilKoordinatensystem(iface).run()

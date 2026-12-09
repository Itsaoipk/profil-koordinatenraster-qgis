"""ProfilKoordinatensystem-Plugin (v2.3)

Zeichnet automatisch ein Koordinatenraster (Achsen, Ticks, Sub-Ticks,
Kreuzraster, Beschriftungen) fuer Profile.

Zeichnet ein Koordinatenraster fuer die ausgewaehlten Orthobilder
eines Profils: automatische Platzierung auf der sichtbaren Ausdehnung
(Bildumfang minus weisser Rand), danach Live-Nachjustage per
cm-Pfeilen oder absoluten Grenzwerten - jede Aenderung zeichnet das
Raster sofort neu.
"""

import math

from qgis.PyQt.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QGridLayout,
    QPushButton,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QInputDialog,
    QLabel,
    QLineEdit,
    QDoubleSpinBox,
    QMessageBox,
    QScrollArea,
    QVBoxLayout,
    QWidget
)

from qgis.core import (
    QgsProject,
    QgsRasterLayer,
    QgsVectorLayer,
    QgsFeature,
    QgsGeometry,
    QgsPointXY,
    QgsRectangle,
    QgsWkbTypes,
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

from qgis.PyQt.QtCore import (
    QEventLoop,
    QTimer,
    Qt,
    QVariant
)


def hauptfenster():
    """Liefert das QGIS-Hauptfenster als Dialog-Parent (oder None im
    Konsolen-Modus ohne iface), damit Dialoge es nicht verdecken."""
    from qgis.utils import iface
    if iface is None:
        return None
    return iface.mainWindow()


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
VERSATZ_X_ACHSENTITEL = (-4.0, 0.0)
VERSATZ_Y_ACHSENTITEL = (-0.07, -0.07)

KREUZ_GROESSE = 0.015


def mm_nach_m(wert_mm):
    return wert_mm * LAYOUT_MASSSTAB / 1000.0


class RasterParameterDialog:
    """Fragt die Raster-Abstaende in einem gemeinsamen Dialog ab."""

    @staticmethod
    def abfragen():

        dialog = QDialog(hauptfenster())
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

        layout.addWidget(QLabel(
            "LAD-Maßstabs-Voreinstellung (Ba-Wü):"
        ))
        layout.addWidget(QLabel(
            "  Setzt NUR die Rahmen- und Tick-Intervalle nach LAD Ba-Wü "
            "Kap. 5.4.4/5.4.5 - NICHT die Schriftgroesse. "
            "  1:10 = Rahmen alle 1 m, Hoehen alle 0,10 m; "
            "1:20 = Rahmen 1 m, Hoehen 0,20 m; "
            "1:50 = Rahmen 2 m, Hoehen 0,50 m."
        ))

        lad_auswahl = QComboBox(dialog)
        lad_auswahl.addItems([
            "1:10  (Rahmen 1 m, Höhen 0,10 m)",
            "1:20  (Rahmen 1 m, Höhen 0,20 m)",
            "1:50  (Rahmen 2 m, Höhen 0,50 m)",
            "frei (eigene Werte behalten)"
        ])
        layout.addWidget(lad_auswahl)

        def lad_anwenden(index):
            werte = [
                (1.0, 0.10, 0.10, 0.05),
                (1.0, 0.20, 0.20, 0.10),
                (2.0, 0.50, 0.50, 0.10),
                None
            ][index]
            if werte is None:
                return
            spin_x.setValue(werte[0])
            spin_sub_x.setValue(werte[1])
            spin_y.setValue(werte[2])
            spin_sub_y.setValue(werte[3])

        lad_auswahl.currentIndexChanged.connect(lad_anwenden)

        check_y_rechts = QCheckBox(
            "Zweite Höhenleiste rechts (LAD 5.4.5)", dialog
        )
        check_y_rechts.setChecked(True)
        layout.addWidget(check_y_rechts)

        check_rahmen_oben = QCheckBox(
            "Rahmenlinie oben (Rahmen als Rechteck schliessen)", dialog
        )
        check_rahmen_oben.setChecked(False)
        layout.addWidget(check_rahmen_oben)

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
            spin_sub_y.value(),
            check_y_rechts.isChecked(),
            check_rahmen_oben.isChecked()
        )

    @staticmethod
    def kreuzraster_abfragen():

        wahl, ok = QInputDialog.getItem(
            hauptfenster(),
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


class RasterAuswahlDialog:
    """Laesst den Nutzer per Checkbox die Orthobilder EINES Profils waehlen
    und den Namen der Layergruppe fuer das Koordinatenraster festlegen."""

    @staticmethod
    def abfragen():

        rasters = [
            lyr for lyr in QgsProject.instance().mapLayers().values()
            if isinstance(lyr, QgsRasterLayer)
        ]

        if not rasters:
            raise Exception("Keine Rasterlayer gefunden.")

        dialog = QDialog(hauptfenster())
        dialog.setWindowTitle("ProfilKoordinatensystem: Orthobilder wählen")

        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel(
            "Orthobilder dieses Profils anhaken (Strg-Klick nicht nötig):"
        ))

        checkboxen = []
        for lyr in rasters:
            box = QCheckBox(lyr.name())
            layout.addWidget(box)
            checkboxen.append((box, lyr))

        layout.addWidget(QLabel("Name der Layergruppe (Profil):"))
        name_feld = QLineEdit("Koordinatenraster Profil")
        layout.addWidget(name_feld)


        button = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
            parent=dialog
        )
        button.accepted.connect(dialog.accept)
        button.rejected.connect(dialog.reject)
        layout.addWidget(button)

        dialog.resize(360, 420)

        if dialog.exec_() != QDialog.Accepted:
            raise Exception("Abbruch")

        gewaehlt = [lyr for box, lyr in checkboxen if box.isChecked()]

        if not gewaehlt:
            raise Exception("Kein Orthobild ausgewählt.")

        gruppen_name = name_feld.text().strip()
        if not gruppen_name:
            gruppen_name = "Koordinatenraster Profil"

        return gewaehlt, gruppen_name



class ProfilAusdehnung:
    """Ermittelt die Ausdehnung: entweder aller Rasterlayer im Projekt
    (klassisch) oder der gewaehlten Orthobilder geschnitten mit dem
    aufgezogenen Fenster (Fenster-Modus).

    Im Fenster-Modus wird zusaetzlich die WEISS-TRANSPARENZ der
    Orthobilder beruecksichtigt: PhoToPlan-Orthobilder haben oft einen
    weissen Rand, der vom Ortho-Import-Plugin nur DARSTELLUNGSmassig
    transparent gesetzt wird. Die Layer-Ausdehnung umfasst trotzdem
    den ganzen weissen Rand. Damit das Koordinatenraster sich wirklich
    eng ans sichtbare Profil anschmiegt, wird pro Orthobild die
    Bounding-Box der nicht-weissen (sichtbaren) Pixel ermittelt."""

    WEISS = 250
    BLOCK = 512

    def __init__(self):
        pass

    @staticmethod
    def sichtbare_ausdehnung(raster):
        """Bounding-Box der nicht-weissen Pixel eines Rasterlayers.

        Das Ortho-Import-Plugin macht reine Weiss-Pixel nur
        darstellungsmaessig transparent; die Layer-Ausdehnung umfasst
        den weissen Rand trotzdem. Diese Methode liefert die Ausdehnung
        der sichtbaren (nicht-weissen) Pixel, gelesen direkt ueber
        GDAL aus der Bilddatei (robust gegen Block- und
        Datentyp-Eigenheiten des QGIS-Data-Providers).

        Wichtig: Das Pixel-zu-Koordinate-Mapping kommt aus der
        QGIS-Layer-Ausdehnung, NICHT aus dem GDAL-GeoTransform. Bei
        BMP (+ .bpw-Worldfile) kennt GDAL die Georeferenz naemlich
        nicht, QGIS sehr wohl (Worldfile wird beim Laden gelesen).

        Fallback: die volle Layer-Ausdehnung, wenn die Datei nicht
        gelesen werden kann.
        """

        ext = raster.extent()

        quelle = raster.source()
        if not quelle:
            return ext

        try:
            from osgeo import gdal
        except ImportError:
            return ext

        try:
            import numpy as np
        except ImportError:
            return ext

        ds = gdal.Open(quelle, gdal.GA_ReadOnly)
        if ds is None:
            return ext

        try:
            breite = ds.RasterXSize
            hoehe = ds.RasterYSize
            if breite <= 0 or hoehe <= 0:
                return ext

            lay_breite = raster.width()
            lay_hoehe = raster.height()
            if lay_breite != breite or lay_hoehe != hoehe:
                return ext

            px_breite = ext.width() / breite
            px_hoehe = ext.height() / hoehe

            baender = [1, 2, 3] if ds.RasterCount >= 3 else [1]

            min_spalte = breite
            min_zeile = hoehe
            max_spalte = -1
            max_zeile = -1

            for bx in range(0, breite, ProfilAusdehnung.BLOCK):
                bw = min(ProfilAusdehnung.BLOCK, breite - bx)
                for by in range(0, hoehe, ProfilAusdehnung.BLOCK):
                    bh = min(ProfilAusdehnung.BLOCK, hoehe - by)

                    sichtbar = None
                    fehler = False

                    for band_nr in baender:
                        band = ds.GetRasterBand(band_nr)
                        if band is None:
                            fehler = True
                            break

                        arr = band.ReadAsArray(
                            xoff=bx, yoff=by,
                            win_xsize=bw, win_ysize=bh
                        )
                        if arr is None:
                            fehler = True
                            break

                        arr = np.asarray(arr)
                        if arr.ndim != 2:
                            fehler = True
                            break

                        if arr.dtype != np.uint8:
                            arr = arr.astype(np.uint8)

                        maske = arr < ProfilAusdehnung.WEISS
                        sichtbar = maske if sichtbar is None else (
                            sichtbar | maske
                        )

                    if fehler:
                        return ext

                    if sichtbar is None or not sichtbar.any():
                        continue

                    zeilen, spalten = sichtbar.nonzero()

                    min_spalte = min(
                        min_spalte, bx + int(spalten.min())
                    )
                    max_spalte = max(
                        max_spalte, bx + int(spalten.max())
                    )
                    min_zeile = min(
                        min_zeile, by + int(zeilen.min())
                    )
                    max_zeile = max(
                        max_zeile, by + int(zeilen.max())
                    )

            if max_spalte < 0 or max_zeile < 0:
                return ext

            return QgsRectangle(
                ext.xMinimum() + min_spalte * px_breite,
                ext.yMaximum() - (max_zeile + 1) * px_hoehe,
                ext.xMinimum() + (max_spalte + 1) * px_breite,
                ext.yMaximum() - min_zeile * px_hoehe
            )
        finally:
            ds = None

    @staticmethod
    def sammeln(rasters, sichtbar=False):

        rxmin = float("inf")
        rxmax = float("-inf")
        rymin = float("inf")
        rymax = float("-inf")

        erkannt = True

        for r in rasters:
            if sichtbar:
                ext = ProfilAusdehnung.sichtbare_ausdehnung(r)
                voll = r.extent()
                if (
                    abs(ext.xMinimum() - voll.xMinimum()) < 1e-12
                    and abs(ext.xMaximum() - voll.xMaximum()) < 1e-12
                    and abs(ext.yMinimum() - voll.yMinimum()) < 1e-12
                    and abs(ext.yMaximum() - voll.yMaximum()) < 1e-12
                ):
                    erkannt = False
            else:
                ext = r.extent()
            rxmin = min(rxmin, ext.xMinimum())
            rxmax = max(rxmax, ext.xMaximum())
            rymin = min(rymin, ext.yMinimum())
            rymax = max(rymax, ext.yMaximum())

        return rxmin, rxmax, rymin, rymax, erkannt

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

        return rxmin, rxmax, rymin, rymax

    @staticmethod
    def ermitteln(rasters=None, sichtbar_erzwingen=False):

        projekt_crs = QgsProject.instance().crs()
        crs_authid = projekt_crs.authid()

        if not crs_authid:
            raise ValueError("Projekt-CRS hat keine gültige Auth-ID.")

        if rasters is None:
            rasters = [
                lyr for lyr in QgsProject.instance().mapLayers().values()
                if isinstance(lyr, QgsRasterLayer)
            ]

        if not rasters:
            raise Exception("Keine Rasterlayer gefunden.")

        rxmin, rxmax, rymin, rymax, erkannt = ProfilAusdehnung.sammeln(
            rasters, sichtbar=sichtbar_erzwingen
        )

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
            "skalierung": skalierung,
            "sichtbar": erkannt
        }


class RasterZeichner:
    """Erzeugt alle Layer des Koordinatenrasters mit Styling und Labeling."""

    def __init__(self, ausdehnung, parameter, gruppen_name="Koordinatenraster Profil"):

        self.crs = ausdehnung["crs_authid"]
        self.skalierung = ausdehnung["skalierung"]

        self.xmin = ausdehnung["rxmin"] - OFFSET_LINKS * self.skalierung
        self.xmax = ausdehnung["rxmax"]
        self.ymin = ausdehnung["rymin"] - OFFSET_UNTEN * self.skalierung
        self.ymax = ausdehnung["rymax"]

        # Snap auf volle 0,1 m (X = Meter ab Profilanfang, Y = m NHN):
        # alle Profile liegen danach auf derselben Hoehenachse, im
        # ProfilTafellayout reicht dy=0 pro Zeile (Ticks/Beschriftungen
        # sitzen eh auf dem y_step-Raster).
        self.xmin = math.floor(self.xmin * 10.0) / 10.0
        self.xmax = math.ceil(self.xmax * 10.0) / 10.0
        self.ymin = math.floor(self.ymin * 10.0) / 10.0
        self.ymax = math.ceil(self.ymax * 10.0) / 10.0

        self.x_step = parameter["x_step"]
        self.sub_tick_x = parameter["sub_tick_x"]
        self.y_step = parameter["y_step"]
        self.sub_tick_y = parameter["sub_tick_y"]
        self.kreuz_abstand_x = parameter["kreuz_abstand_x"]
        self.kreuz_abstand_y = parameter["kreuz_abstand_y"]
        self.y_rechts = parameter.get("y_rechts", False)
        self.rahmen_oben = parameter.get("rahmen_oben", False)

        self.kreuz_groesse = KREUZ_GROESSE * self.skalierung
        self.label_abstand = 0.08 * self.skalierung
        self.tick = TICK * self.skalierung
        self.sub_tick = SUB_TICK * self.skalierung

        root = QgsProject.instance().layerTreeRoot()
        self.gruppe = root.addGroup(gruppen_name)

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

        if self.y_rechts:
            feat = QgsFeature(layer.fields())
            feat["Typ"] = "Y-Achse rechts"
            feat.setGeometry(QgsGeometry.fromPolylineXY([
                QgsPointXY(self.xmax, self.ymin),
                QgsPointXY(self.xmax, self.ymax)
            ]))
            provider.addFeature(feat)

        if self.rahmen_oben:
            feat = QgsFeature(layer.fields())
            feat["Typ"] = "Rahmenlinie oben"
            feat.setGeometry(QgsGeometry.fromPolylineXY([
                QgsPointXY(self.xmin, self.ymax),
                QgsPointXY(self.xmax, self.ymax)
            ]))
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

            if self.an_ecke(x, self.xmin) or self.an_ecke(x, self.xmax):
                x += self.x_step
                continue

            feat = QgsFeature(layer.fields())
            feat["Typ"] = "Haupt-Tick X"
            feat["Laenge"] = TICK
            feat.setGeometry(QgsGeometry.fromPolylineXY([
                QgsPointXY(x, self.ymin),
                QgsPointXY(x, self.ymin - self.tick)
            ]))
            provider.addFeature(feat)

            x += self.x_step

        if self.sub_tick_x > 0:
            sub_x = self.startwert_x_sub()
            while sub_x <= self.xmax:

                ist_haupt = (
                    abs(sub_x / self.x_step - round(sub_x / self.x_step))
                    < 0.000001
                )
                if not ist_haupt and not (
                    self.an_ecke(sub_x, self.xmin)
                    or self.an_ecke(sub_x, self.xmax)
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

        y = y_start
        while y <= self.ymax:

            if self.an_ecke(y, self.ymin) or self.an_ecke(y, self.ymax):
                y += self.y_step
                continue

            feat = QgsFeature(layer.fields())
            feat["Typ"] = "Haupt-Tick Y"
            feat["Laenge"] = TICK
            feat.setGeometry(QgsGeometry.fromPolylineXY([
                QgsPointXY(self.xmin, y),
                QgsPointXY(self.xmin - self.tick, y)
            ]))
            provider.addFeature(feat)

            y += self.y_step

        if self.sub_tick_y > 0:
            sub_y = self.startwert_y_sub()
            while sub_y <= self.ymax:

                ist_haupt = (
                    abs(sub_y / self.y_step - round(sub_y / self.y_step))
                    < 0.000001
                )
                if not ist_haupt and not (
                    self.an_ecke(sub_y, self.ymin)
                    or self.an_ecke(sub_y, self.ymax)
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

        if self.y_rechts:
            y = y_start
            while y <= self.ymax:

                if self.an_ecke(y, self.ymin) or self.an_ecke(y, self.ymax):
                    y += self.y_step
                    continue

                feat = QgsFeature(layer.fields())
                feat["Typ"] = "Haupt-Tick Y rechts"
                feat["Laenge"] = TICK
                feat.setGeometry(QgsGeometry.fromPolylineXY([
                    QgsPointXY(self.xmax, y),
                    QgsPointXY(self.xmax + self.tick, y)
                ]))
                provider.addFeature(feat)
                y += self.y_step

            sub_y = self.startwert_y_sub()
            while sub_y <= self.ymax:

                ist_haupt = (
                    abs(sub_y / self.y_step - round(sub_y / self.y_step))
                    < 0.000001
                )
                if not ist_haupt and not (
                    self.an_ecke(sub_y, self.ymin)
                    or self.an_ecke(sub_y, self.ymax)
                ):
                    sub_feat = QgsFeature(layer.fields())
                    sub_feat["Typ"] = "Sub-Tick Y rechts"
                    sub_feat["Laenge"] = SUB_TICK
                    sub_feat.setGeometry(QgsGeometry.fromPolylineXY([
                        QgsPointXY(self.xmax, sub_y),
                        QgsPointXY(self.xmax + self.sub_tick, sub_y)
                    ]))
                    provider.addFeature(sub_feat)
                sub_y += self.sub_tick_y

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

    def an_ecke(self, wert, grenze):

        return abs(wert - grenze) < 0.000001

    def startwert_x(self):
        if self.xmin <= 0:
            return 0
        return math.ceil(self.xmin / self.x_step - 1e-6) * self.x_step

    def startwert_y(self):

        return math.ceil(self.ymin / self.y_step - 1e-6) * self.y_step

    def startwert_x_sub(self):
        if self.xmin <= 0:
            return 0
        return math.ceil(self.xmin / self.sub_tick_x - 1e-6) * self.sub_tick_x

    def startwert_y_sub(self):

        return math.ceil(self.ymin / self.sub_tick_y - 1e-6) * self.sub_tick_y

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
            "Point", "Y_Beschriftung links",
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

        if self.y_rechts:

            layer_rechts = self.layer_anlegen(
                "Point", "Y_Beschriftung_rechts",
                [
                    QgsField("TEXT", QVariant.String),
                    QgsField("Wert", QVariant.Double)
                ]
            )
            provider_rechts = layer_rechts.dataProvider()

            y = y_start
            while y <= self.ymax:

                feat = QgsFeature(layer_rechts.fields())
                feat["TEXT"] = f"{y:.2f}"
                feat["Wert"] = y
                feat.setGeometry(QgsGeometry.fromPointXY(
                    QgsPointXY(self.xmax, y)
                ))
                provider_rechts.addFeature(feat)
                y += self.y_step

            layer_rechts.updateExtents()

            settings = self.label_settings(
                self.text_format(SCHRIFTGROESSE_KOORDINATEN_M),
                QgsPalLayerSettings.QuadrantRight
            )
            settings.xOffset = -mm_nach_m(VERSATZ_Y[0])
            settings.yOffset = mm_nach_m(VERSATZ_Y[1])
            settings.offsetUnits = QgsUnitTypes.RenderMapUnits

            self.labeling_aktivieren(layer_rechts, settings)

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
            self.xmax + self.label_abstand * 2.5,
            self.ymin - self.label_abstand / 2
        )))
        provider.addFeature(feat)

        layer.updateExtents()

        settings = self.label_settings(
            self.text_format(SCHRIFTGROESSE_KOORDINATEN_M, fett=False)
        )
        settings.xOffset = mm_nach_m(VERSATZ_X_ACHSENTITEL[0])
        settings.yOffset = mm_nach_m(VERSATZ_X_ACHSENTITEL[1])
        settings.offsetUnits = QgsUnitTypes.RenderMapUnits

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
            self.text_format(SCHRIFTGROESSE_KOORDINATEN_M, fett=False)
        )
        settings.xOffset = VERSATZ_Y_ACHSENTITEL[0]
        settings.yOffset = VERSATZ_Y_ACHSENTITEL[1]
        settings.offsetUnits = QgsUnitTypes.RenderMapUnits

        self.labeling_aktivieren(layer, settings)

        return layer


class RasterNachjustageDialog:
    """Live-Nachjustage des bereits gezeichneten Koordinatenrasters.

    Ablauf: Das Raster wird automatisch gezeichnet (wie immer). Danach
    fragt ein Fenster 'Passt so oder anpassen?'. Bei 'Anpassen' oeffnet
    sich ein Dialog mit cm-Versatz-Feldern (links/rechts/oben/unten)
    und absoluten Grenzwerten (X-Min/Max, Y-Min/Max). Jede Aenderung
    zeichnet das echte Koordinatenraster sofort neu - die Verschiebung
    ist live am Raster sichtbar (Mikedrop-Feature)."""

    @staticmethod
    def frage():
        box = QMessageBox(hauptfenster())
        box.setWindowTitle("Koordinatenraster")
        box.setText("Das Koordinatenraster wurde gezeichnet.")
        box.setInformativeText("Passt die Platzierung so?")
        btn_ok = box.addButton("OK", QMessageBox.AcceptRole)
        btn_anpassen = box.addButton("Anpassen", QMessageBox.ActionRole)
        box.exec_()
        return box.clickedButton() is btn_anpassen

    @staticmethod
    def nachjustieren(ausdehnung, zeichnen_callback):
        """Oeffnet den Anpassungs-Dialog. Zurueck: die finale
        Ausdehnung (bei Abbrecher die urspruengliche)."""

        basis = {
            "rxmin": ausdehnung["rxmin"],
            "rxmax": ausdehnung["rxmax"],
            "rymin": ausdehnung["rymin"],
            "rymax": ausdehnung["rymax"]
        }

        dialog = QDialog(hauptfenster())
        dialog.setWindowTitle("Koordinatenraster anpassen")

        layout = QVBoxLayout(dialog)

        layout.addWidget(QLabel(
            "Verschieben (1 Klick = 1 cm, gedrückt halten = wiederholt):"
        ))

        kreuz_grid = QGridLayout()

        btn_oben = QPushButton("▲")
        btn_oben.setToolTip("1 cm nach oben")
        btn_unten = QPushButton("▼")
        btn_unten.setToolTip("1 cm nach unten")
        btn_links = QPushButton("◀")
        btn_links.setToolTip("1 cm nach links")
        btn_rechts = QPushButton("▶")
        btn_rechts.setToolTip("1 cm nach rechts")

        kreuz_grid.addWidget(btn_oben, 0, 1)
        kreuz_grid.addWidget(btn_links, 1, 0)
        kreuz_grid.addWidget(btn_rechts, 1, 2)
        kreuz_grid.addWidget(btn_unten, 2, 1)

        layout.addLayout(kreuz_grid)

        def auto_wiederholung(button, callback):
            timer = QTimer(dialog)
            timer.setInterval(100)
            timer.timeout.connect(callback)
            state = {"gedrückt": False}

            def pressed():
                state["gedrückt"] = True
                callback()
                timer.start()

            def released():
                state["gedrückt"] = False
                timer.stop()

            button.pressed.connect(pressed)
            button.released.connect(released)

        class VersatzAktionen:
            def __init__(self):
                self.delta_x = 0.0
                self.delta_y = 0.0

            def anwenden(self):
                if self.delta_x != 0:
                    felder["rxmin"].setValue(
                        felder["rxmin"].value() + self.delta_x
                    )
                    felder["rxmax"].setValue(
                        felder["rxmax"].value() + self.delta_x
                    )
                if self.delta_y != 0:
                    felder["rymin"].setValue(
                        felder["rymin"].value() + self.delta_y
                    )
                    felder["rymax"].setValue(
                        felder["rymax"].value() + self.delta_y
                    )

        aktionen = VersatzAktionen()

        def verschieben(dx, dy):
            aktionen.delta_x = dx / 10.0
            aktionen.delta_y = dy / 10.0
            aktionen.anwenden()

        auto_wiederholung(btn_links, lambda: verschieben(-1, 0))
        auto_wiederholung(btn_rechts, lambda: verschieben(1, 0))
        auto_wiederholung(btn_oben, lambda: verschieben(0, 1))
        auto_wiederholung(btn_unten, lambda: verschieben(0, -1))

        layout.addWidget(QLabel(
            "Ausdehnung [m] (absolut, 0,1-m-Schritte wie Snap):"
        ))

        werte_grid = QGridLayout()
        felder = {}

        for schluessel, titel in [
            ("rxmin", "X-Minimum"),
            ("rxmax", "X-Maximum"),
            ("rymin", "Y-Minimum"),
            ("rymax", "Y-Maximum")
        ]:
            feld = QDoubleSpinBox(dialog)
            feld.setDecimals(1)
            feld.setRange(-1000000000.0, 1000000000.0)
            feld.setSingleStep(0.1)
            feld.setValue(ausdehnung[schluessel])
            werte_grid.addWidget(QLabel(titel + ":"), len(felder), 0)
            werte_grid.addWidget(feld, len(felder), 1)
            felder[schluessel] = feld

        layout.addLayout(werte_grid)

        hinweis_x = QLabel(dialog)
        hinweis_y = QLabel(dialog)
        for hinweis in (hinweis_x, hinweis_y):
            hinweis.setStyleSheet("color: gray;")
            hinweis.setWordWrap(True)
        layout.addWidget(hinweis_x)
        layout.addWidget(hinweis_y)

        button = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
            parent=dialog
        )
        button.accepted.connect(dialog.accept)
        button.rejected.connect(dialog.reject)
        layout.addWidget(button)

        dialog.resize(380, 420)

        def achsfuss_hinweise_aktualisieren():

            skalierung = ausdehnung["skalierung"]
            fuss_x = felder["rxmin"].value() - OFFSET_LINKS * skalierung
            fuss_y = felder["rymin"].value() - OFFSET_UNTEN * skalierung
            hinweis_x.setText(
                f"Achsfuss X: {fuss_x:.2f} m "
                "(hier beginnen X-Achse und Ticks)"
            )
            hinweis_y.setText(
                f"Achsfuss Y: {fuss_y:.2f} m "
                "(hier beginnen Y-Achse und Ticks)"
            )

        def neu_zeichnen():

            aktuell = dict(ausdehnung)
            aktuell["rxmin"] = felder["rxmin"].value()
            aktuell["rxmax"] = felder["rxmax"].value()
            aktuell["rymin"] = felder["rymin"].value()
            aktuell["rymax"] = felder["rymax"].value()

            achsfuss_hinweise_aktualisieren()

            if (
                aktuell["rxmin"] >= aktuell["rxmax"]
                or aktuell["rymin"] >= aktuell["rymax"]
            ):
                return

            zeichnen_callback(aktuell)

        achsfuss_hinweise_aktualisieren()

        for feld in felder.values():
            feld.valueChanged.connect(lambda _: neu_zeichnen())

        dialog.setModal(False)
        dialog.show()

        schleife = QEventLoop(dialog)
        dialog.finished.connect(lambda: schleife.quit())

        button.accepted.connect(lambda: setattr(dialog, "ok", True))
        button.rejected.connect(lambda: setattr(dialog, "ok", False))

        dialog.ok = False
        schleife.exec_()

        ergebnis = dict(ausdehnung)
        ergebnis["rxmin"] = felder["rxmin"].value()
        ergebnis["rxmax"] = felder["rxmax"].value()
        ergebnis["rymin"] = felder["rymin"].value()
        ergebnis["rymax"] = felder["rymax"].value()
        if not dialog.ok:
            for schluessel, wert in basis.items():
                felder[schluessel].setValue(wert)
            neu_zeichnen()
            ergebnis = dict(ausdehnung)
            for schluessel, wert in basis.items():
                ergebnis[schluessel] = wert

        return ergebnis


class ProfilKoordinatensystem:
    """Steuerklasse: fuehrt alle Schritte des Zeichnens aus."""

    VERSION = "V2_3"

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
                hauptfenster(),
                "ProfilKoordinatensystem",
                str(fehler)
            )

    def parameter_lesen(self):

        x_step, sub_tick_x, y_step, sub_tick_y, y_rechts, rahmen_oben = (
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

        return {
            "x_step": x_step,
            "sub_tick_x": sub_tick_x,
            "y_step": y_step,
            "sub_tick_y": sub_tick_y,
            "kreuz_abstand_x": kreuz_abstand_x,
            "kreuz_abstand_y": kreuz_abstand_y,
            "y_rechts": y_rechts,
            "rahmen_oben": rahmen_oben
        }

    def zeichnen(self, ausdehnung, parameter, gruppen_name):

        root = QgsProject.instance().layerTreeRoot()
        alte_gruppe = root.findGroup(gruppen_name)
        if alte_gruppe is not None:
            for layer in alte_gruppe.findLayers():
                QgsProject.instance().removeMapLayer(layer.layer().id())
            root.removeChildNode(alte_gruppe)

        zeichner = RasterZeichner(ausdehnung, parameter, gruppen_name)
        achsen = zeichner.achsen_layer()
        zeichner.ticks_layer()
        zeichner.kreuze_layer()
        zeichner.x_beschriftung_layer()
        zeichner.y_beschriftung_layer()
        zeichner.x_achsen_titel_layer()
        zeichner.y_achsen_titel_layer()

        return achsen

    def einmal_zoomen(self, ausdehnung, achsen=None):
        """Zoomt EINMAL auf das komplette Koordinatenraster (inklusive
        Achsen-Offsets), damit das Profil mit Beschriftung sichtbar ist.
        Nicht bei jedem Neuzeichnen (Live-Nachjustage) - der Nutzer
        behaelt seine gewaehlte Ansicht (Pan/Zoom bleiben moeglich)."""

        if self.iface is None:
            return

        skalierung = ausdehnung.get("skalierung", 1.0)
        rand = 0.1 * skalierung
        rechteck = QgsRectangle(
            ausdehnung["rxmin"]
            - OFFSET_LINKS * skalierung - rand,
            ausdehnung["rymin"]
            - OFFSET_UNTEN * skalierung - rand,
            ausdehnung["rxmax"] + rand,
            ausdehnung["rymax"] + rand
        )
        if achsen is not None:
            rechteck.combineExtentWith(achsen.extent())

        self.iface.mapCanvas().setExtent(rechteck)
        self.iface.mapCanvas().refresh()

    def meldung_zeigen(self, ausdehnung, parameter):

        msg = (
            "ProfilKoordinatensystem {}\n\n".format(self.VERSION)
            + "Feste Styling-Werte:\n"
            "- Achsen, Ticks, Sub-Ticks: Schwarz, 0,1 mm\n"
            "- Koordinatenbeschriftung: 2,5 mm bei 1:20 (DIN-Konvention)\n"
            "- Achsenbeschriftung: 3,5 mm bei 1:20, fett\n"
            "- Schrift und Versatz skalieren mit dem Massstab mit\n\n"
            "Raster X: {} m (Sub-Ticks: {:.2f} m)\n".format(
                parameter["x_step"], parameter["sub_tick_x"]
            )
            + "Raster Y: {} m (Sub-Ticks: {:.2f} m)\n\n".format(
                parameter["y_step"], parameter["sub_tick_y"]
            )
            + "KBS: {}\n\n".format(ausdehnung["crs_authid"])
            + "Ausdehnung:\n"
            "X: {:.3f} bis {:.3f}\n".format(
                ausdehnung["rxmin"], ausdehnung["rxmax"]
            )
            + "Y: {:.3f} bis {:.3f}".format(
                ausdehnung["rymin"], ausdehnung["rymax"]
            )
        )

        QMessageBox.information(
            hauptfenster(),
            "ProfilKoordinatensystem " + self.VERSION,
            msg
        )

    def ausfuehren(self):

        rasters, gruppen_name = RasterAuswahlDialog.abfragen()

        parameter = self.parameter_lesen()

        ausdehnung = ProfilAusdehnung.ermitteln(
            rasters, sichtbar_erzwingen=True
        )
        ausdehnung.pop("sichtbar", None)

        achsen = self.zeichnen(ausdehnung, parameter, gruppen_name)
        self.einmal_zoomen(ausdehnung, achsen)

        ausdehnung = self.nachjustage_anbieten(
            ausdehnung, parameter, gruppen_name
        )

        self.meldung_zeigen(ausdehnung, parameter)

    def nachjustage_anbieten(self, ausdehnung, parameter, gruppen_name):

        if not RasterNachjustageDialog.frage():
            return ausdehnung

        return RasterNachjustageDialog.nachjustieren(
            ausdehnung,
            lambda neu: self.zeichnen(
                neu, parameter, gruppen_name
            )
        )





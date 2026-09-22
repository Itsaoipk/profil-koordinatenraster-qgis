"""ProfilKoordinatensystem-Plugin (v1.1)

Menueeintraege unter Erweiterungen -> ProfilKoordinatensystem:
- "Profil-Koordinatenraster zeichnen" (klassisch: Gesamtausdehnung
  aller Rasterlayer)
- "Koord_Raster_Fenster" (Orthobilder eines Profils per Checkbox
  auswaehlen, Layergruppe benennen, Fenster aufziehen wie in AutoCAD)

Die Kernlogik liegt in raster_logik.py (Klassen RasterParameterDialog,
RasterAuswahlDialog, FensterMapTool, ProfilAusdehnung, RasterZeichner,
ProfilKoordinatensystem). Fuer einen kuenftigen Flaechen-Koordinatenraster
kann eine zweite Zeichner-Klasse ergaenzt werden, ohne dieses Plugin
zu aendern.
"""

from qgis.PyQt.QtWidgets import QAction, QMessageBox

from .raster_logik import ProfilKoordinatensystem


class ProfilKoordinatensystemPlugin:

    def __init__(self, iface):
        self.iface = iface
        self.aktion = None
        self.aktion_fenster = None
        self.logik = ProfilKoordinatensystem(iface)

    def initGui(self):
        self.aktion = QAction(
            "Profil-Koordinatenraster zeichnen",
            self.iface.mainWindow()
        )
        self.aktion.triggered.connect(self.starten)

        self.aktion_fenster = QAction(
            "Koord_Raster_Fenster",
            self.iface.mainWindow()
        )
        self.aktion_fenster.triggered.connect(self.starten_fenster)

        self.iface.addPluginToMenu(
            "ProfilKoordinatensystem",
            self.aktion
        )
        self.iface.addPluginToMenu(
            "ProfilKoordinatensystem",
            self.aktion_fenster
        )

    def unload(self):
        if self.aktion:
            self.iface.removePluginMenu(
                "ProfilKoordinatensystem",
                self.aktion
            )
            self.aktion = None

        if self.aktion_fenster:
            self.iface.removePluginMenu(
                "ProfilKoordinatensystem",
                self.aktion_fenster
            )
            self.aktion_fenster = None

    def starten(self):
        try:
            self.logik.ausfuehren()
        except Exception as fehler:
            QMessageBox.critical(
                None,
                "ProfilKoordinatensystem",
                str(fehler)
            )

    def starten_fenster(self):
        try:
            self.logik.ausfuehren_fenster()
        except Exception as fehler:
            QMessageBox.critical(
                None,
                "ProfilKoordinatensystem",
                str(fehler)
            )

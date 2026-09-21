"""ProfilKoordinatensystem-Plugin (v1.0)

Menüeintrag unter Erweiterungen → ProfilKoordinatensystem →
„Profil-Koordinatenraster zeichnen".

Die Kernlogik liegt in raster_logik.py (Klassen RasterParameterDialog,
ProfilAusdehnung, RasterZeichner, ProfilKoordinatensystem). Für einen
künftigen Flächen-Koordinatenraster kann eine zweite Zeichner-Klasse
ergänzt werden, ohne dieses Plugin zu ändern.
"""

from qgis.PyQt.QtWidgets import QAction, QMessageBox

from .raster_logik import ProfilKoordinatensystem


class ProfilKoordinatensystemPlugin:

    def __init__(self, iface):
        self.iface = iface
        self.aktion = None
        self.logik = ProfilKoordinatensystem(iface)

    def initGui(self):

        self.aktion = QAction(
            "Profil-Koordinatenraster zeichnen",
            self.iface.mainWindow()
        )

        self.aktion.triggered.connect(self.starten)

        self.iface.addPluginToMenu(
            "ProfilKoordinatensystem",
            self.aktion
        )

    def unload(self):

        if self.aktion:
            self.iface.removePluginMenu(
                "ProfilKoordinatensystem",
                self.aktion
            )
            self.aktion = None

    def starten(self):
        try:
            self.logik.ausfuehren()
        except Exception as fehler:
            QMessageBox.critical(
                None,
                "ProfilKoordinatensystem",
                str(fehler)
            )

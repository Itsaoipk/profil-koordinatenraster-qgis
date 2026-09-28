"""ProfilKoordinatensystem-Plugin (v2.3)

Menueeintrag unter Erweiterungen -> ProfilKoordinatensystem ->
"Profil-Koordinatenraster zeichnen".

Ablauf: Orthobilder eines Profils auswaehlen (Checkboxen) ->
Layergruppe benennen -> automatische Platzierung auf der sichtbaren
Ausdehnung -> Live-Nachjustage (cm-Pfeile oder Grenzwerte).

Die Kernlogik liegt in raster_logik.py. Fuer einen kuenftigen
Flaechen-Koordinatenraster kann eine zweite Zeichner-Klasse ergaenzt
werden, ohne dieses Plugin zu aendern.
"""

from qgis.PyQt.QtWidgets import QAction, QMessageBox
from qgis.PyQt.QtGui import QIcon
import os

from .raster_logik import ProfilKoordinatensystem


class ProfilKoordinatensystemPlugin:

    def __init__(self, iface):
        self.iface = iface
        self.aktion = None
        self.logik = ProfilKoordinatensystem(iface)

    def initGui(self):
        icon_pfad = os.path.join(
            os.path.dirname(__file__), "icon.svg"
        )
        self.aktion = QAction(
            QIcon(icon_pfad),
            "Profil-Koordinatenraster zeichnen",
            self.iface.mainWindow()
        )
        self.aktion.setToolTip(
            "Profil-Koordinatenraster zeichnen (Achsen, Ticks, Beschriftung)"
        )
        self.aktion.triggered.connect(self.starten)

        self.iface.addPluginToMenu(
            "ProfilKoordinatensystem",
            self.aktion
        )
        self.iface.addToolBarIcon(self.aktion)

    def unload(self):
        if self.aktion:
            self.iface.removePluginMenu(
                "ProfilKoordinatensystem",
                self.aktion
            )
            self.iface.removeToolBarIcon(self.aktion)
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

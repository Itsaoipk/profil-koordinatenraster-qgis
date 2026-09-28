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

from .layer_speichern import temporaere_layer_speichern
from .raster_logik import ProfilKoordinatensystem


class ProfilKoordinatensystemPlugin:

    def __init__(self, iface):
        self.iface = iface
        self.aktion = None
        self.aktion_speichern = None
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

        self.aktion_speichern = QAction(
            "Temporäre Layer als GeoPackage speichern",
            self.iface.mainWindow()
        )
        self.aktion_speichern.triggered.connect(self.speichern)

        self.iface.addPluginToMenu(
            "ProfilKoordinatensystem",
            self.aktion_speichern
        )

    def unload(self):
        for aktion in (self.aktion, self.aktion_speichern):
            if aktion:
                self.iface.removePluginMenu(
                    "ProfilKoordinatensystem",
                    aktion
                )
        self.aktion = None
        self.aktion_speichern = None

    def starten(self):
        try:
            self.logik.ausfuehren()
        except Exception as fehler:
            QMessageBox.critical(
                None,
                "ProfilKoordinatensystem",
                str(fehler)
            )

    def speichern(self):
        try:
            temporaere_layer_speichern("ProfilKoordinatensystem")
        except Exception as fehler:
            QMessageBox.critical(
                None,
                "ProfilKoordinatensystem",
                str(fehler)
            )

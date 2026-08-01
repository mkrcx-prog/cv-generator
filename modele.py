"""
Génère le modèle 3D du ratelier dans FreeCAD.

Lancement : freecad.cmd modele.py
Sortie     : ratelier.FCStd
"""

import os
import sys

# ---------------------------------------------------------------------------
# Géométrie de l'assemblage
# Repère : X = gauche→droite, Y = avant→mur, Z = bas→haut
# ---------------------------------------------------------------------------
GEOMETRIE = {
    # Montants triangulaires
    # type="triangle" → prisme extrudé d'un triangle rectangle (angle droit bas-mur)
    # Le triangle a ses sommets en (Y=0,Z=0), (Y=base,Z=0), (Y=base,Z=hauteur)
    "Montant_G": {
        "type": "triangle",
        "pos": (0, 0, 0),
        "base": 600, "hauteur": 1800, "ep": 18,
    },
    "Montant_D": {
        "type": "triangle",
        "pos": (1018, 0, 0),
        "base": 600, "hauteur": 1800, "ep": 18,
    },
    # Bras rotatifs (en position horizontale)
    # Attachés sur la face intérieure du montant, ils s'étendent vers le centre
    # Y de fixation suit l'hypoténuse : à hauteur Z, Y_hpot = Z/3
    "Bras_G_bas":    {"type": "box", "pos": (18,  140, 450), "L": 300, "W": 40, "H": 40},
    "Bras_G_milieu": {"type": "box", "pos": (18,  290, 890), "L": 300, "W": 40, "H": 40},
    "Bras_G_haut":   {"type": "box", "pos": (18,  440, 1340), "L": 300, "W": 40, "H": 40},
    "Bras_D_bas":    {"type": "box", "pos": (718, 140, 450), "L": 300, "W": 40, "H": 40},
    "Bras_D_milieu": {"type": "box", "pos": (718, 290, 890), "L": 300, "W": 40, "H": 40},
    "Bras_D_haut":   {"type": "box", "pos": (718, 440, 1340), "L": 300, "W": 40, "H": 40},
    # Axe_rotation : non modélisé (trop petit), présent dans la BOM uniquement
}


def construire_document(doc, pieces, echelle=1):
    """Ajoute toutes les pièces modélisées dans un document FreeCAD ouvert."""
    import FreeCAD as App
    import Part  # noqa: F401

    for p in pieces:
        key = p.nom.replace(" ", "_")
        geo = GEOMETRIE.get(key)
        if geo is None:
            continue

        s = echelle
        px, py, pz = geo["pos"][0] / s, geo["pos"][1] / s, geo["pos"][2] / s

        if geo["type"] == "triangle":
            base    = geo["base"] / s
            hauteur = geo["hauteur"] / s
            ep      = geo["ep"] / s
            # Profil triangulaire dans le plan YZ, extrudé en X
            pts = [
                App.Vector(0, 0,    0),
                App.Vector(0, base, 0),
                App.Vector(0, base, hauteur),
                App.Vector(0, 0,    0),
            ]
            wire  = Part.makePolygon(pts)
            face  = Part.Face(wire)
            solid = face.extrude(App.Vector(ep, 0, 0))
            obj = doc.addObject("Part::Feature", key)
            obj.Label = p.nom
            obj.Shape = solid
            obj.Placement = App.Placement(App.Vector(px, py, pz), App.Rotation())

        elif geo["type"] == "box":
            obj = doc.addObject("Part::Box", key)
            obj.Label  = p.nom
            obj.Length = geo["L"] / s
            obj.Width  = geo["W"] / s
            obj.Height = geo["H"] / s
            obj.Placement = App.Placement(App.Vector(px, py, pz), App.Rotation())


if os.path.abspath(sys.argv[-1]) == os.path.abspath(__file__):
    import FreeCAD as App

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from pieces import PIECES

    OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ratelier.FCStd")
    doc = App.newDocument("Ratelier")
    construire_document(doc, PIECES)
    doc.recompute()
    doc.saveAs(OUTPUT)
    App.closeDocument(doc.Name)
    print(f"Modèle exporté : {OUTPUT}")

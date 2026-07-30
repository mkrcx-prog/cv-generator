"""
Génère le modèle 3D du ratelier dans FreeCAD.

Lancement : freecad.cmd modele.py
Sortie     : ratelier.FCStd (s'ouvre dans FreeCAD GUI)
"""

import os
import sys

# ---------------------------------------------------------------------------
# Positionnement dans l'assemblage
# Coordonnées (x, y, z) du coin avant-bas-gauche de chaque pièce, en mm.
# Repère : X = largeur (gauche→droite), Y = profondeur (avant→arrière), Z = hauteur.
# ---------------------------------------------------------------------------
POSITIONS = {
    "Montant_G":       (  0,   0,   0),
    "Montant_D":       (782,   0,   0),
    "Traverse_basse":  ( 18, 103,  80),
    "Traverse_milieu": ( 18, 103, 380),
    "Traverse_haute":  ( 18, 103, 650),
    "Fond":            ( 18,   0,   0),
}

# ---------------------------------------------------------------------------
# Dimensions FreeCAD (Length=X, Width=Y, Height=Z) pour chaque pièce.
# Elles diffèrent parfois des champs longueur/largeur/epaisseur de pieces.py
# car l'orientation dans l'assemblage peut tourner la pièce.
# ---------------------------------------------------------------------------
DIMENSIONS_FREECAD = {
    "Montant_G":       {"Length":  18, "Width": 250, "Height": 800},
    "Montant_D":       {"Length":  18, "Width": 250, "Height": 800},
    "Traverse_basse":  {"Length": 764, "Width":  44, "Height":  44},
    "Traverse_milieu": {"Length": 764, "Width":  44, "Height":  44},
    "Traverse_haute":  {"Length": 764, "Width":  44, "Height":  44},
    "Fond":            {"Length": 764, "Width":   9, "Height": 800},
}


def construire_document(doc, pieces, echelle=1):
    """Ajoute toutes les pièces dans un document FreeCAD ouvert, à l'échelle donnée."""
    import FreeCAD as App
    import Part  # noqa: F401

    for p in pieces:
        nom_key = p.nom.replace(" ", "_")
        obj = doc.addObject("Part::Box", nom_key)
        obj.Label = p.nom

        dims = DIMENSIONS_FREECAD.get(
            nom_key,
            {"Length": p.longueur, "Width": p.largeur, "Height": p.epaisseur},
        )
        obj.Length = dims["Length"] / echelle
        obj.Width  = dims["Width"]  / echelle
        obj.Height = dims["Height"] / echelle

        pos = POSITIONS.get(nom_key, (0, 0, 0))
        obj.Placement = App.Placement(
            App.Vector(pos[0] / echelle, pos[1] / echelle, pos[2] / echelle),
            App.Rotation(),
        )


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

"""
Génère le modèle 3D du ratelier dans FreeCAD.
Lancement : freecad.cmd modele.py
"""
import math, os, sys

# ---------------------------------------------------------------------------
# Repère : X = gauche→droite | Y = avant→mur | Z = bas→haut
#
# Cadre triangulaire (angle droit bas-mur) :
#   Vertical  : le long du mur (Y=555, Z=0→1800)
#   Base      : au sol (Y=0→600, Z=0)
#   Diagonale : de (Y=0,Z=0) à (Y=555,Z=1800) — hypoténuse
#
# Total : X 0→1000 | Y 0→600 | Z 0→1800
# ---------------------------------------------------------------------------

SEC = 45    # section des chevrons de cadre (mm)
DY  = 555   # longueur utile de la diagonale en Y (600 - 45mm épaisseur vertical)
DZ  = 1800  # hauteur

GEOMETRIE = {
    # Cadre gauche (X : 0→45)
    "Vertical_G":  {"type": "box",  "pos": (0,   DY, 0),  "L": SEC, "W": SEC, "H": DZ},
    "Base_G":      {"type": "box",  "pos": (0,   0,  0),  "L": SEC, "W": 600, "H": SEC},
    "Diagonale_G": {"type": "diag", "pos": (0,   0,  0),  "sec": SEC, "dy": DY, "dz": DZ},
    # Cadre droit (X : 955→1000)
    "Vertical_D":  {"type": "box",  "pos": (955, DY, 0),  "L": SEC, "W": SEC, "H": DZ},
    "Base_D":      {"type": "box",  "pos": (955, 0,  0),  "L": SEC, "W": 600, "H": SEC},
    "Diagonale_D": {"type": "diag", "pos": (955, 0,  0),  "sec": SEC, "dy": DY, "dz": DZ},
    # Bras escamotables (position horizontale)
    # Y du pivot suit l'hypoténuse : Y_hpot(Z) = Z × DY/DZ
    "Bras_G_bas":    {"type": "box", "pos": (45,  155, 430),  "L": 300, "W": 40, "H": 40},
    "Bras_G_milieu": {"type": "box", "pos": (45,  295, 880),  "L": 300, "W": 40, "H": 40},
    "Bras_G_haut":   {"type": "box", "pos": (45,  435, 1330), "L": 300, "W": 40, "H": 40},
    "Bras_D_bas":    {"type": "box", "pos": (655, 155, 430),  "L": 300, "W": 40, "H": 40},
    "Bras_D_milieu": {"type": "box", "pos": (655, 295, 880),  "L": 300, "W": 40, "H": 40},
    "Bras_D_haut":   {"type": "box", "pos": (655, 435, 1330), "L": 300, "W": 40, "H": 40},
}


def construire_document(doc, pieces, echelle=1):
    import FreeCAD as App
    import Part  # noqa: F401

    for p in pieces:
        key = p.nom.replace(" ", "_")
        geo = GEOMETRIE.get(key)
        if geo is None:
            continue
        s = echelle
        px, py, pz = geo["pos"][0]/s, geo["pos"][1]/s, geo["pos"][2]/s

        if geo["type"] == "box":
            obj = doc.addObject("Part::Box", key)
            obj.Label  = p.nom
            obj.Length = geo["L"] / s
            obj.Width  = geo["W"] / s
            obj.Height = geo["H"] / s
            obj.Placement = App.Placement(App.Vector(px, py, pz), App.Rotation())

        elif geo["type"] == "diag":
            dy  = geo["dy"] / s
            dz  = geo["dz"] / s
            sec = geo["sec"] / s
            longueur = math.sqrt(dy**2 + dz**2)
            angle = math.degrees(math.atan2(dy, dz))  # rotation autour de X
            obj = doc.addObject("Part::Box", key)
            obj.Label  = p.nom
            obj.Length = sec
            obj.Width  = sec
            obj.Height = longueur
            rot = App.Rotation(App.Vector(1, 0, 0), angle)
            obj.Placement = App.Placement(App.Vector(px, py, pz), rot)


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

import os
import sys

import FreeCAD as App
import Part  # noqa: F401 — requis pour initialiser le module Part dans FreeCAD

OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ratelier.FCStd")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces import PIECES  # noqa: E402

doc = App.newDocument("Ratelier")

for p in PIECES:
    obj = doc.addObject("Part::Box", p.nom.replace(" ", "_"))
    obj.Length = p.longueur
    obj.Width = p.largeur
    obj.Height = p.epaisseur
    obj.Label = p.nom

doc.recompute()
doc.saveAs(OUTPUT)
App.closeDocument("Ratelier")
print(f"Modèle exporté : {OUTPUT}")

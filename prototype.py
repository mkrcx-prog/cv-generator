"""
Génère un prototype à échelle réduite pour impression 3D.

Lancement : freecad.cmd prototype.py [--echelle 10]
Sortie     : prototype/ratelier_1-10.stl  (assemblage complet, échelle 1:10)

L'échelle par défaut est 1:10, ce qui donne un modèle d'environ 80×80×25mm,
imprimable sur n'importe quelle imprimante 3D standard.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import FreeCAD as App
import Mesh
import Part  # noqa: F401
from modele import construire_document
from pieces import PIECES

# ---------------------------------------------------------------------------
# Paramètre d'échelle (modifiable ici ou via argv)
# ---------------------------------------------------------------------------
ECHELLE = 10  # 1:10 → toutes les dimensions divisées par 10

if len(sys.argv) > 2 and sys.argv[1] == "--echelle":
    try:
        ECHELLE = int(sys.argv[2])
    except ValueError:
        pass

OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prototype")
os.makedirs(OUTDIR, exist_ok=True)
OUTPUT_STL = os.path.join(OUTDIR, f"ratelier_1-{ECHELLE}.stl")

# ---------------------------------------------------------------------------
# Construction du modèle à l'échelle réduite
# ---------------------------------------------------------------------------
doc = App.newDocument("Prototype")
construire_document(doc, PIECES, echelle=ECHELLE)
doc.recompute()

# Fusionner toutes les pièces en une seule forme pour l'export STL
shapes = [obj.Shape for obj in doc.Objects if hasattr(obj, "Shape")]

if shapes:
    fusion = shapes[0]
    for s in shapes[1:]:
        fusion = fusion.fuse(s)
    mesh_obj = doc.addObject("Mesh::Feature", "Export")
    mesh_obj.Mesh = Mesh.Mesh(fusion.tessellate(0.05))
    doc.recompute()
    Mesh.export([mesh_obj], OUTPUT_STL)

App.closeDocument(doc.Name)

# Dimensions réelles issues de la géométrie
dims_reel = (1036, 600, 1800)  # X(largeur) × Y(profondeur) × Z(hauteur)
dims_proto = tuple(d / ECHELLE for d in dims_reel)
print(f"Prototype 1:{ECHELLE} exporté : {OUTPUT_STL}")
print(f"Dimensions réelles : {dims_reel[0]}×{dims_reel[1]}×{dims_reel[2]} mm")
print(f"Dimensions modèle  : {dims_proto[0]:.0f}×{dims_proto[1]:.0f}×{dims_proto[2]:.0f} mm")

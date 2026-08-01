"""
Génère le modèle 3D du ratelier dans FreeCAD.
Lancement : freecad.cmd modele.py
"""
import math, os, sys

# ---------------------------------------------------------------------------
# Repère : X = gauche→droite | Y = avant→mur | Z = bas→haut
#
# Montant gauche : triangle rectangle à X=0→45
#   Vertical_G  : Y=555→600, Z=0→1800
#   Base_G      : Y=0→600,   Z=0→45
#   Hyp_G       : diagonale de (Y=0,Z=0) à (Y=555,Z=1800)
#
# À chaque niveau, un rectangle escamotable : Bras_G + Bras_D + Traverse
#   Bras_G / Bras_D : Chevron 60×45, L=500mm, orientés en Y (vers avant)
#   Traverse        : Tasseau 30×30, L=880mm, en X (solidarise G et D)
# Les planches reposent à plat sur les bras G et D.
# ---------------------------------------------------------------------------

SEC_M  = 45   # section chevrons montants
LAR_B  = 60   # largeur bras (dimension X)
SEC_B  = 45   # hauteur bras (dimension Z)
LNG_B  = 500  # longueur bras (dimension Y, vers avant)
SEC_T  = 30   # section traverse (30×30)
DY     = 555  # Y des montants (600 - 45mm du vertical)
DZ     = 1800 # hauteur totale

# Niveaux des bras
Z1, Z2, Z3 = 530, 930, 1330
# X bras droit : 1000 - LAR_B = 940
XD = 1000 - LAR_B
# Longueur traverse : entre les deux bras = XD - LAR_B = 880mm
LNG_T = XD - LAR_B
# Y départ des bras (extrémité avant)
Y_BRAS = DY - LNG_B

GEOMETRIE = {
    # ── Montant gauche (X : 0→45) ────────────────────────────────────────
    "Vertical_G": {"type": "box",  "pos": (0,   DY, 0),  "L": SEC_M, "W": SEC_M, "H": DZ   },
    "Base_G":     {"type": "box",  "pos": (0,   0,  0),  "L": SEC_M, "W": 600,   "H": SEC_M },
    "Hyp_G":      {"type": "diag", "pos": (0,   0,  0),  "sec": SEC_M, "dy": DY,  "dz": DZ  },
    # ── Montant droit (X : 955→1000) ─────────────────────────────────────
    "Vertical_D": {"type": "box",  "pos": (955, DY, 0),  "L": SEC_M, "W": SEC_M, "H": DZ   },
    "Base_D":     {"type": "box",  "pos": (955, 0,  0),  "L": SEC_M, "W": 600,   "H": SEC_M },
    "Hyp_D":      {"type": "diag", "pos": (955, 0,  0),  "sec": SEC_M, "dy": DY,  "dz": DZ  },
    # ── Bras gauches (fixés au montant G, orientés en Y vers l'avant) ────
    "Bras_G_1":   {"type": "box",  "pos": (0,    Y_BRAS, Z1), "L": LAR_B, "W": LNG_B, "H": SEC_B},
    "Bras_G_2":   {"type": "box",  "pos": (0,    Y_BRAS, Z2), "L": LAR_B, "W": LNG_B, "H": SEC_B},
    "Bras_G_3":   {"type": "box",  "pos": (0,    Y_BRAS, Z3), "L": LAR_B, "W": LNG_B, "H": SEC_B},
    # ── Bras droits (fixés au montant D, orientés en Y vers l'avant) ─────
    "Bras_D_1":   {"type": "box",  "pos": (XD,   Y_BRAS, Z1), "L": LAR_B, "W": LNG_B, "H": SEC_B},
    "Bras_D_2":   {"type": "box",  "pos": (XD,   Y_BRAS, Z2), "L": LAR_B, "W": LNG_B, "H": SEC_B},
    "Bras_D_3":   {"type": "box",  "pos": (XD,   Y_BRAS, Z3), "L": LAR_B, "W": LNG_B, "H": SEC_B},
    # ── Traverses (solidarisent Bras_G et Bras_D, 2 par niveau) ──────────
    # Traverse avant (extrémité avant des bras, côté utilisateur)
    # Traverse arrière (extrémité arrière des bras, côté mur)
    # centrées en Z sur les bras : offset = (SEC_B - SEC_T) / 2 ≈ 8mm
    "Tr_1_av":    {"type": "box",  "pos": (LAR_B, Y_BRAS,        Z1+8), "L": LNG_T, "W": SEC_T, "H": SEC_T},
    "Tr_1_ar":    {"type": "box",  "pos": (LAR_B, DY - SEC_T,    Z1+8), "L": LNG_T, "W": SEC_T, "H": SEC_T},
    "Tr_2_av":    {"type": "box",  "pos": (LAR_B, Y_BRAS,        Z2+8), "L": LNG_T, "W": SEC_T, "H": SEC_T},
    "Tr_2_ar":    {"type": "box",  "pos": (LAR_B, DY - SEC_T,    Z2+8), "L": LNG_T, "W": SEC_T, "H": SEC_T},
    "Tr_3_av":    {"type": "box",  "pos": (LAR_B, Y_BRAS,        Z3+8), "L": LNG_T, "W": SEC_T, "H": SEC_T},
    "Tr_3_ar":    {"type": "box",  "pos": (LAR_B, DY - SEC_T,    Z3+8), "L": LNG_T, "W": SEC_T, "H": SEC_T},
}

# Mapping pièces → objets géométriques (pour les pièces à quantité > 1)
PIECE_TO_GEO = {
    "Bras":     ["Bras_G_1","Bras_G_2","Bras_G_3","Bras_D_1","Bras_D_2","Bras_D_3"],
    "Traverse": ["Tr_1_av","Tr_1_ar","Tr_2_av","Tr_2_ar","Tr_3_av","Tr_3_ar"],
}


def construire_document(doc, pieces, echelle=1):
    import FreeCAD as App
    import Part  # noqa: F401

    def creer_objet(key, label, s):
        geo = GEOMETRIE.get(key)
        if geo is None:
            return
        px, py, pz = geo["pos"][0]/s, geo["pos"][1]/s, geo["pos"][2]/s

        if geo["type"] == "box":
            obj = doc.addObject("Part::Box", key)
            obj.Label  = label
            obj.Length = geo["L"] / s
            obj.Width  = geo["W"] / s
            obj.Height = geo["H"] / s
            obj.Placement = App.Placement(App.Vector(px,py,pz), App.Rotation())

        elif geo["type"] == "diag":
            dy  = geo["dy"] / s
            dz  = geo["dz"] / s
            sec = geo["sec"] / s
            lng = math.sqrt(dy**2 + dz**2)
            ang = math.degrees(math.atan2(dy, dz))
            obj = doc.addObject("Part::Box", key)
            obj.Label  = label
            obj.Length = sec
            obj.Width  = sec
            obj.Height = lng
            obj.Placement = App.Placement(
                App.Vector(px, py, pz),
                App.Rotation(App.Vector(1,0,0), -ang)
            )

    s = echelle
    for p in pieces:
        key = p.nom.replace(" ", "_")
        sub_keys = PIECE_TO_GEO.get(p.nom)
        if sub_keys:
            for sk in sub_keys:
                creer_objet(sk, sk, s)
        else:
            creer_objet(key, p.nom, s)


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

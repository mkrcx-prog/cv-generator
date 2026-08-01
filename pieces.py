from dataclasses import dataclass
from typing import List


@dataclass
class Piece:
    nom: str
    matiere: str
    longueur: float  # mm
    largeur: float   # mm
    epaisseur: float # mm
    quantite: int


# Ratelier mural — design final
#
# Vue de côté :              Vue de dessus (1 niveau) :
#
#  C                          [MONTANT G]              [MONTANT D]
#  │╲                         │ Bras_G │←── Traverse ──→│ Bras_D │
#  │  ╲  hyp.                 │        │                 │        │
#  │    ╲                     └────────┘ (vers l'avant) └────────┘
#  B──────A
# (mur) (avant)
#
# L'ensemble Bras_G + Bras_D + Traverse est escamotable (pivote vers le haut).
# Les planches sont posées à plat sur les bras G et D.
PIECES: List[Piece] = [
    # ── Montants triangulaires : 3 chevrons par côté ──────────────────────
    Piece("Vertical_G",   "Chevron 45×45", 1800.0, 45.0, 45.0, 1),
    Piece("Base_G",       "Chevron 45×45",  600.0, 45.0, 45.0, 1),
    Piece("Hyp_G",        "Chevron 45×45", 1900.0, 45.0, 45.0, 1),  # ~1883mm à l'onglet
    Piece("Vertical_D",   "Chevron 45×45", 1800.0, 45.0, 45.0, 1),
    Piece("Base_D",       "Chevron 45×45",  600.0, 45.0, 45.0, 1),
    Piece("Hyp_D",        "Chevron 45×45", 1900.0, 45.0, 45.0, 1),
    # ── Bras escamotables (fixés aux montants, pivotants vers l'avant) ───
    # 2 bras par niveau × 3 niveaux = 6 bras
    # Les planches reposent sur les bras G et D
    Piece("Bras",         "Chevron 60×45",  500.0, 60.0, 45.0, 6),
    # ── Traverses (solidarisent Bras_G et Bras_D, 1 par niveau) ─────────
    # longueur = 1000 - 2×60 = 880mm (entre les deux bras)
    Piece("Traverse",     "Tasseau 30×30",  880.0, 30.0, 30.0, 6),
    # ── Quincaillerie ─────────────────────────────────────────────────────
    Piece("Axe_bras",    "Boulon M8 × 60mm + écrou papillon", 60.0, 8.0, 8.0, 6),
]

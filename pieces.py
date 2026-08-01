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


# Ratelier mural — cadres triangulaires en chevrons + bras escamotables
# Dimensions globales : 1000 × 600 × 1800 mm
# Chaque cadre triangulaire : 3 chevrons (vertical + base + diagonale)
PIECES: List[Piece] = [
    # ── Cadre triangulaire gauche ─────────────────────────────────────────
    Piece("Vertical_G",  "Chevron 45×45",  1800.0, 45.0, 45.0, 1),
    Piece("Base_G",      "Chevron 45×45",   600.0, 45.0, 45.0, 1),
    Piece("Diagonale_G", "Chevron 45×45",  1900.0, 45.0, 45.0, 1),  # couper à l'onglet (~1883mm)
    # ── Cadre triangulaire droit ──────────────────────────────────────────
    Piece("Vertical_D",  "Chevron 45×45",  1800.0, 45.0, 45.0, 1),
    Piece("Base_D",      "Chevron 45×45",   600.0, 45.0, 45.0, 1),
    Piece("Diagonale_D", "Chevron 45×45",  1900.0, 45.0, 45.0, 1),
    # ── Bras rotatifs escamotables (3 niveaux × 2 côtés) ─────────────────
    # Position horizontale dans le modèle / s'escamotent contre le cadre
    Piece("Bras_G_bas",    "Chevron 40×40",  300.0, 40.0, 40.0, 1),
    Piece("Bras_G_milieu", "Chevron 40×40",  300.0, 40.0, 40.0, 1),
    Piece("Bras_G_haut",   "Chevron 40×40",  300.0, 40.0, 40.0, 1),
    Piece("Bras_D_bas",    "Chevron 40×40",  300.0, 40.0, 40.0, 1),
    Piece("Bras_D_milieu", "Chevron 40×40",  300.0, 40.0, 40.0, 1),
    Piece("Bras_D_haut",   "Chevron 40×40",  300.0, 40.0, 40.0, 1),
    # ── Quincaillerie ─────────────────────────────────────────────────────
    Piece("Axe_rotation",  "Boulon M10 × 80mm + écrou papillon", 80.0, 10.0, 10.0, 6),
]

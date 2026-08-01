from dataclasses import dataclass
from typing import List


@dataclass
class Piece:
    nom: str
    matiere: str
    longueur: float  # mm — dimension principale (pour la commande)
    largeur: float   # mm
    epaisseur: float # mm
    quantite: int


# Ratelier mural 2 planches à voile — design triangulaire avec bras escamotables
# Dimensions globales : 1036 × 600 × 1800 mm
PIECES: List[Piece] = [
    # Montants triangulaires (angle droit bas-mur)
    # Couper dans un panneau 1800×600mm : triangle rectangle base=600, hauteur=1800
    Piece("Montant_G",       "Contreplaqué 18mm",  1800.0, 600.0, 18.0, 1),
    Piece("Montant_D",       "Contreplaqué 18mm",  1800.0, 600.0, 18.0, 1),
    # Bras rotatifs (3 niveaux × 2 côtés)
    # En position horizontale, les bras s'étendent vers le centre du ratelier
    # En position escamotée, ils s'appuient contre le montant
    Piece("Bras_G_bas",      "Pin massif 40×40",    300.0,  40.0, 40.0, 1),
    Piece("Bras_G_milieu",   "Pin massif 40×40",    300.0,  40.0, 40.0, 1),
    Piece("Bras_G_haut",     "Pin massif 40×40",    300.0,  40.0, 40.0, 1),
    Piece("Bras_D_bas",      "Pin massif 40×40",    300.0,  40.0, 40.0, 1),
    Piece("Bras_D_milieu",   "Pin massif 40×40",    300.0,  40.0, 40.0, 1),
    Piece("Bras_D_haut",     "Pin massif 40×40",    300.0,  40.0, 40.0, 1),
    # Axes de rotation (boulons + écrous papillon pour réglage sans outil)
    Piece("Axe_rotation",    "Boulon M10 × 80mm",    80.0,  10.0, 10.0, 6),
]

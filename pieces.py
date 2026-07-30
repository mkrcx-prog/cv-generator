from dataclasses import dataclass
from typing import List


@dataclass
class Piece:
    nom: str
    matiere: str
    longueur: float  # mm — dimension principale (pour la commande matière)
    largeur: float   # mm — deuxième dimension
    epaisseur: float # mm — troisième dimension (épaisseur pour les panneaux)
    quantite: int


# Source de vérité du ratelier mural 2 planches (800 × 800 × 250mm)
# Modifiez ces valeurs pour adapter le ratelier à vos besoins.
PIECES: List[Piece] = [
    # Montants latéraux : 2 panneaux en contreplaqué vissés au mur
    Piece("Montant_G",       "Contreplaqué 18mm", 800.0, 250.0, 18.0, 1),
    Piece("Montant_D",       "Contreplaqué 18mm", 800.0, 250.0, 18.0, 1),
    # Traverses horizontales : barres de pin 44×44mm reliant les deux montants
    # Les planches à voile reposent sur ces traverses (avec mousse de protection)
    Piece("Traverse_basse",  "Pin massif 44×44",  764.0,  44.0, 44.0, 1),
    Piece("Traverse_milieu", "Pin massif 44×44",  764.0,  44.0, 44.0, 1),
    Piece("Traverse_haute",  "Pin massif 44×44",  764.0,  44.0, 44.0, 1),
    # Fond : panneau fin qui rigidifie l'ensemble et sert d'appui mural
    Piece("Fond",            "Contreplaqué 9mm",  764.0, 800.0,  9.0, 1),
]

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


PIECES: List[Piece] = [
    Piece("Fond", "Contreplaqué 18mm", 400.0, 200.0, 18.0, 1),
]

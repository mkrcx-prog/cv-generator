import csv
from pieces import PIECES

CHAMPS = ["nom", "matiere", "longueur_mm", "largeur_mm", "epaisseur_mm", "quantite"]


def generer_bom(chemin: str = "bom.csv") -> None:
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(CHAMPS)
        for p in PIECES:
            w.writerow([p.nom, p.matiere, p.longueur, p.largeur, p.epaisseur, p.quantite])


if __name__ == "__main__":
    generer_bom()
    print(f"{len(PIECES)} pièce(s) exportée(s) dans bom.csv")

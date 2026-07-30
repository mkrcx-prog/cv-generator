import csv
import os
import shutil
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bom import generer_bom
from pieces import PIECES


def test_pieces_non_vide():
    assert len(PIECES) > 0


def test_dimensions_positives():
    for p in PIECES:
        assert p.longueur > 0, f"{p.nom}: longueur <= 0"
        assert p.largeur > 0, f"{p.nom}: largeur <= 0"
        assert p.epaisseur > 0, f"{p.nom}: épaisseur <= 0"
        assert p.quantite > 0, f"{p.nom}: quantité <= 0"


def test_dimensions_realistes():
    for p in PIECES:
        assert p.longueur <= 3000, f"{p.nom}: longueur > 3m"
        assert p.largeur <= 1500, f"{p.nom}: largeur > 1.5m"
        assert p.epaisseur <= 100, f"{p.nom}: épaisseur > 10cm"


def test_bom_genere_csv(tmp_path):
    chemin = str(tmp_path / "bom.csv")
    generer_bom(chemin)
    assert os.path.exists(chemin)
    with open(chemin, encoding="utf-8") as f:
        lignes = list(csv.reader(f))
    assert len(lignes) == len(PIECES) + 1  # header + données


FREECAD_CMD = "freecad.cmd"


@pytest.mark.skipif(
    shutil.which(FREECAD_CMD) is None,
    reason="FreeCAD non installé (sudo snap install freecad)",
)
def test_modele_sans_erreur():
    projet = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    result = subprocess.run(
        [FREECAD_CMD, "modele.py"],
        capture_output=True,
        text=True,
        cwd=projet,
    )
    assert result.returncode == 0, f"Erreur FreeCAD:\n{result.stderr}"

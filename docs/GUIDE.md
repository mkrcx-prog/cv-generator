# Guide de personnalisation — CadIA Ratelier

## Principe fondamental

**Toute modification passe par `pieces.py`** — c'est la seule source de vérité.  
Après chaque changement : tests → modèle 3D → BOM → commit.

---

## 1. Modifier une dimension

Exemple : agrandir la largeur du ratelier de 800mm à 1000mm.

**Étape 1** — Ouvrir `pieces.py` et ajuster les dimensions concernées :

```python
# Avant
Piece("Montant_D",      "Contreplaqué 18mm", 800.0, 250.0, 18.0, 1),
Piece("Traverse_basse", "Pin massif 44×44",  764.0,  44.0, 44.0, 1),
# ...

# Après (largeur 800 → 1000, traverses 764 → 964)
Piece("Montant_D",      "Contreplaqué 18mm", 800.0, 250.0, 18.0, 1),
Piece("Traverse_basse", "Pin massif 44×44",  964.0,  44.0, 44.0, 1),
# ...
```

**Étape 2** — Mettre à jour `modele.py` (section `POSITIONS` et `DIMENSIONS_FREECAD`) :

```python
# modele.py — adapter la position du montant droit et la longueur des traverses
POSITIONS = {
    "Montant_D":       (982, 0, 0),   # 1000 - 18 = 982
    "Traverse_basse":  (18, 103, 80),
    # ...
}
DIMENSIONS_FREECAD = {
    "Traverse_basse": {"Length": 964, "Width": 44, "Height": 44},
    # ...
}
```

**Étape 3** — Vérifier et régénérer :

```bash
.venv/bin/pytest tests/ -v
freecad.cmd modele.py
python3 bom.py
```

---

## 2. Ajouter une pièce

Exemple : ajouter une `Traverse_retenue` pour bloquer les planches.

**Étape 1** — Ajouter dans `pieces.py` :

```python
PIECES: List[Piece] = [
    # ... pièces existantes ...
    Piece("Traverse_retenue", "Pin massif 44×44", 764.0, 44.0, 44.0, 2),
]
```

**Étape 2** — Ajouter dans `modele.py` :

```python
POSITIONS = {
    # ... positions existantes ...
    "Traverse_retenue": (18, 15, 300),   # à l'avant, mi-hauteur
}
DIMENSIONS_FREECAD = {
    # ... dimensions existantes ...
    "Traverse_retenue": {"Length": 764, "Width": 44, "Height": 44},
}
```

> **Pourquoi deux fichiers ?**  
> `pieces.py` contient les données de commande (dimensions telles qu'on les commande en
> magasin). `modele.py` contient le positionnement dans l'assemblage — une même pièce peut
> être orientée différemment selon sa position dans le ratelier.

**Étape 3** — Régénérer :

```bash
.venv/bin/pytest tests/ -v
freecad.cmd modele.py
python3 bom.py
```

---

## 3. Supprimer une pièce

Supprimer la ligne dans `PIECES` (pieces.py) **et** les entrées correspondantes dans
`POSITIONS` et `DIMENSIONS_FREECAD` (modele.py). Puis régénérer.

---

## 4. Changer une matière

Modifier uniquement le champ `matiere` dans `pieces.py` — aucun impact sur le modèle 3D,
seulement sur la BOM :

```python
# Avant
Piece("Traverse_basse", "Pin massif 44×44", 764.0, 44.0, 44.0, 1),
# Après : utiliser du chêne
Piece("Traverse_basse", "Chêne massif 44×44", 764.0, 44.0, 44.0, 1),
```

---

## 5. Comprendre le repère 3D FreeCAD

```
       Z (hauteur)
       ↑
       │
       │
       └──────→ X (largeur, gauche→droite)
      /
     /
    ↙ Y (profondeur, avant→arrière)
```

Dans `modele.py`, `POSITIONS[nom]` = `(x, y, z)` du coin avant-bas-gauche de la pièce.

**Exemple** : `Montant_D` à `(782, 0, 0)` signifie :

- 782mm depuis la gauche (= 800mm total − 18mm d'épaisseur du montant)
- 0mm de profondeur (aligné sur la face avant)
- 0mm de hauteur (posé au sol)

---

## 6. Vérifier le modèle dans FreeCAD

```bash
# Ouvrir FreeCAD avec le modèle généré
freecad ratelier.FCStd
```

Dans FreeCAD GUI :

- `Vue → Vue standard → Isométrique` pour voir en 3D
- Cliquer sur une pièce dans l'arbre pour voir ses dimensions
- `Ctrl+0` pour centrer la vue

---

## 7. Lire la BOM générée

```bash
python3 bom.py
cat bom.csv
```

Exemple de sortie :

```
nom,matiere,longueur_mm,largeur_mm,epaisseur_mm,quantite
Montant_G,Contreplaqué 18mm,800.0,250.0,18.0,1
Montant_D,Contreplaqué 18mm,800.0,250.0,18.0,1
Traverse_basse,Pin massif 44×44,764.0,44.0,44.0,1
Traverse_milieu,Pin massif 44×44,764.0,44.0,44.0,1
Traverse_haute,Pin massif 44×44,764.0,44.0,44.0,1
Fond,Contreplaqué 9mm,764.0,800.0,9.0,1
```

Importez `bom.csv` dans un tableur pour calculer les longueurs de débit et les coûts.

---

## 8. Workflow git recommandé

```bash
# Une modification = un commit
git add pieces.py modele.py
git commit -m "feat: ajouter traverse_retenue"

# Ne jamais committer les fichiers générés (déjà dans .gitignore)
# ratelier.FCStd et bom.csv se régénèrent à la demande
```

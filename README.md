# CadIA — Ratelier planche à voile en FreeCAD Python

Modélisation d'un ratelier mural pour 2 planches à voile, entièrement en code Python.  
Objectif : garder le modèle 3D et la liste d'approvisionnement (BOM) toujours synchronisés.

---

## Vue d'ensemble

```
pieces.py  ──→  modele.py  ──→  ratelier.FCStd   (modèle 3D FreeCAD)
    └──────────→  bom.py   ──→  bom.csv           (liste matière)
```

**`pieces.py` est la seule source de vérité.** Toute modification de dimension ou ajout de
pièce se fait ici — le modèle 3D et la BOM se régénèrent automatiquement.

---

## Prérequis

| Outil        | Installation                                            |
| ------------ | ------------------------------------------------------- |
| FreeCAD 1.1+ | `sudo snap install freecad`                             |
| Python 3.10+ | fourni avec Ubuntu                                      |
| pytest       | `python3 -m venv .venv && .venv/bin/pip install pytest` |

---

## Démarrage rapide

```bash
# 1. Générer le modèle 3D
freecad.cmd modele.py
# → crée ratelier.FCStd (ouvrez-le dans FreeCAD pour visualiser)

# 2. Générer la liste d'approvisionnement
python3 bom.py
# → crée bom.csv (ouvrez-le dans LibreOffice Calc ou Excel)

# 3. Lancer les tests
.venv/bin/pytest tests/ -v
```

---

## Design du ratelier

```
  ←————————————— 800mm ——————————————→
  ┌──┬──────────────────────────────┬──┐  ↑
  │  │                              │  │  │
  │  │       Traverse_haute         │  │  │ ← planche 2 repose ici
  │  │                              │  │  │
  │  │       Traverse_milieu        │  │ 800mm
  │  │                              │  │  │ ← planche 1 repose ici
  │  │       Traverse_basse         │  │  │
  │  │                              │  │  │
  └──┴──────────────────────────────┴──┘  ↓
 Montant_G    Fond (dos, 9mm)     Montant_D

  Vue de côté :
  ←— 250mm —→
  ┌──────────┐  ↑
  │ Montant  │  │ 800mm
  │          │  │
  │ Traverse │  │  (saillie de 147mm vers l'avant)
  │          │  ↓
  └──────────┘
```

### Liste des pièces (version de base)

| Pièce           | Matière           | Dimensions (mm) | Qté |
| --------------- | ----------------- | --------------- | --- |
| Montant_G       | Contreplaqué 18mm | 800 × 250 × 18  | 1   |
| Montant_D       | Contreplaqué 18mm | 800 × 250 × 18  | 1   |
| Traverse_basse  | Pin massif 44×44  | 764 × 44 × 44   | 1   |
| Traverse_milieu | Pin massif 44×44  | 764 × 44 × 44   | 1   |
| Traverse_haute  | Pin massif 44×44  | 764 × 44 × 44   | 1   |
| Fond            | Contreplaqué 9mm  | 764 × 800 × 9   | 1   |

---

## Structure des fichiers

```
CadIA/
├── pieces.py           ← SEUL FICHIER À MODIFIER pour adapter le ratelier
├── modele.py           ← génère ratelier.FCStd (via freecad.cmd)
├── bom.py              ← génère bom.csv
├── tests/
│   └── test_modele.py  ← tests automatiques
├── docs/
│   └── GUIDE.md        ← guide de personnalisation
├── .gitignore
└── README.md
```

Fichiers générés (non versionnés) :

- `ratelier.FCStd` — modèle FreeCAD
- `bom.csv` — liste d'approvisionnement

---

## Flux de travail type

```
1. Ouvrir pieces.py
2. Modifier une dimension ou ajouter une pièce
3. .venv/bin/pytest tests/ -v         ← vérifier la cohérence
4. freecad.cmd modele.py               ← régénérer le modèle
5. python3 bom.py                      ← régénérer la BOM
6. git commit
```

Voir `docs/GUIDE.md` pour un guide détaillé.



from pathlib import Path

FIGURES = Path(__file__).resolve().parent.parent / "figures"
GRAINE = 42

COULEURS = ["lightgray", "red", "orange", "green", "purple"]
# 0 ignorant, 1 propagateur, 2 sature, 3 dementi, 4 dementi sature


def dossier(nom):
    d = FIGURES / nom
    d.mkdir(parents=True, exist_ok=True)
    for ancien in d.glob("*"):
        if ancien.is_file():
            ancien.unlink()
    return d


def fichier(nom):
    FIGURES.mkdir(parents=True, exist_ok=True)
    return FIGURES / nom






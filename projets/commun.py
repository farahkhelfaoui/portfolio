"""Fonctions partagées par les trois projets."""
import re
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BORDEAUX, OLIVE, GRIS = "#4a1d36", "#8d9262", "#c9c8bd"


def base_sql(**tables: pd.DataFrame) -> sqlite3.Connection:
    """Charge des DataFrames dans une base SQLite en mémoire."""
    con = sqlite3.connect(":memory:")
    for nom, df in tables.items():
        df.to_sql(nom, con, index=False)
    return con


def requetes(fichier: Path) -> dict[str, str]:
    """Lit un fichier SQL découpé en blocs `-- name: ...`."""
    blocs = re.split(r"^-- name: (\w+)\s*$", fichier.read_text(encoding="utf-8"), flags=re.M)
    return {blocs[i]: blocs[i + 1].strip() for i in range(1, len(blocs), 2)}


def graphique(libelles, valeurs, titre, fichier: Path, mis_en_avant: int = 0, format_valeur="{:.1f}"):
    """Barres horizontales avec une seule barre mise en avant."""
    fig, ax = plt.subplots(figsize=(8, 0.6 * len(libelles) + 1.4), dpi=150)
    couleurs = [BORDEAUX if i == mis_en_avant else OLIVE for i in range(len(libelles))]
    barres = ax.barh(list(libelles), list(valeurs), color=couleurs, height=0.62)
    ax.bar_label(barres, labels=[format_valeur.format(v) for v in valeurs], padding=5)
    ax.invert_yaxis()
    ax.set_title(titre, loc="left", fontweight="bold")
    ax.set_xticks([])
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.margins(x=0.12)
    fig.tight_layout()
    fig.savefig(fichier)
    plt.close(fig)

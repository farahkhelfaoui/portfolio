# Projets data marketing — Farah Khelfaoui

Trois projets personnels. **Toutes les données sont simulées** (graine fixe) : les chiffres montrent la méthode, pas les résultats d'une entreprise réelle.

| Dossier | Question | Outils |
|---|---|---|
| `1-segmentation-rfm` | Quels clients faut-il garder, faire grandir ou reconquérir ? | SQL, Python |
| `2-performance-campagnes` | Quel canal rapporte pour chaque euro dépensé ? | SQL, Python |
| `3-tunnel-ab-test` | Où perd-on les visiteurs, et la nouvelle page vend-elle mieux ? | Python, statistiques |

## Lancer

```
python -m pip install -r requirements.txt
python tout_lancer.py
```

Chaque dossier produit `data/` (données simulées) et `resultats/` (tableaux et graphique).
`tout_lancer.py` met aussi à jour les chiffres du portfolio (`../assets/resultats.js`).

Après `tout_lancer.py`, lancer `python outils/etudes.py` (depuis la racine) pour régénérer les études de cas.

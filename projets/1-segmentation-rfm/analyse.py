"""Segmentation RFM sur des commandes e-commerce SIMULÉES (graine fixe)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ICI = Path(__file__).parent
sys.path.insert(0, str(ICI.parent))
from commun import base_sql, graphique, requetes  # noqa: E402

ACTIONS = {
    "Champions": "Accès anticipé et programme de parrainage",
    "Fidèles": "Ventes croisées sur les catégories déjà achetées",
    "Récents": "Séquence de bienvenue pour déclencher le 2e achat",
    "À réactiver": "E-mail de reconquête avec offre limitée dans le temps",
    "Occasionnels": "Campagnes saisonnières à faible coût",
}


def simuler(n_clients=2000, graine=42) -> pd.DataFrame:
    rng = np.random.default_rng(graine)
    # profils cachés : (part, commandes moyennes, panier moyen, ancienneté max du dernier achat)
    profils = [(0.12, 8, 75, 90), (0.23, 4, 60, 180), (0.40, 1.4, 45, 365), (0.25, 3, 55, 365)]
    lignes = []
    choix = rng.choice(len(profils), n_clients, p=[p[0] for p in profils])
    fin = pd.Timestamp("2026-10-31")
    for client, k in enumerate(choix, start=1):
        _, freq, panier, anciennete = profils[k]
        n = 1 + rng.poisson(freq - 1)
        dernier = int(rng.integers(0, anciennete))
        if k == 3:  # anciens bons clients devenus inactifs
            dernier = int(rng.integers(130, 365))
        jours = [dernier] + list(rng.integers(dernier, 366, n - 1))
        for j in jours:
            lignes.append((client, (fin - pd.Timedelta(days=int(j))).date().isoformat(),
                           round(float(rng.lognormal(np.log(panier), 0.35)), 2)))
    return pd.DataFrame(lignes, columns=["client_id", "date_commande", "montant"])


def main() -> dict:
    commandes = simuler()
    assert commandes.montant.gt(0).all() and not commandes.isna().any().any()

    con = base_sql(commandes=commandes)
    seg = pd.read_sql(requetes(ICI / "requetes.sql")["rfm_segments"], con)
    seg["action"] = seg.segment.map(ACTIONS)

    # contrôles : aucun client ni euro perdu
    assert seg.clients.sum() == commandes.client_id.nunique()
    assert abs(seg.chiffre_affaires.sum() - commandes.montant.sum()) < len(seg)

    (ICI / "data").mkdir(exist_ok=True)
    (ICI / "resultats").mkdir(exist_ok=True)
    commandes.to_csv(ICI / "data" / "commandes.csv", index=False)
    seg.to_csv(ICI / "resultats" / "segments.csv", index=False)
    graphique(seg.segment, seg.part_ca, "Part du chiffre d'affaires par segment (%)",
              ICI / "resultats" / "segments.png", format_valeur="{:.1f} %")
    print(seg.to_string(index=False))
    return {"clients": int(commandes.client_id.nunique()), "commandes": len(commandes),
            "segments": seg.to_dict("records")}


if __name__ == "__main__":
    main()

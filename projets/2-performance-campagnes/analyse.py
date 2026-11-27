"""Performance de campagnes multicanal sur des données SIMULÉES (graine fixe)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ICI = Path(__file__).parent
sys.path.insert(0, str(ICI.parent))
from commun import base_sql, graphique, requetes  # noqa: E402


def simuler(graine=7) -> pd.DataFrame:
    rng = np.random.default_rng(graine)
    # canal : (dépense/jour, CPM, CTR, taux de conversion, panier)
    canaux = {
        "E-mail": (25, 2.0, 0.030, 0.035, 55),
        "Search": (220, 18.0, 0.045, 0.040, 60),
        "Réseaux sociaux": (180, 7.0, 0.012, 0.022, 52),
        "Display": (90, 3.5, 0.004, 0.010, 50),
    }
    lignes = []
    for date in pd.date_range("2026-05-01", "2026-10-31"):
        for canal, (budget, cpm, ctr, cvr, panier) in canaux.items():
            depense = budget * rng.uniform(0.75, 1.25)
            impressions = int(depense / cpm * 1000)
            clics = rng.binomial(impressions, ctr)
            conversions = rng.binomial(clics, cvr)
            revenu = float(rng.normal(panier, 6, conversions).sum())
            lignes.append((date.date().isoformat(), canal, round(float(depense), 2),
                           impressions, int(clics), int(conversions), round(revenu, 2)))
    df = pd.DataFrame(lignes, columns=["date", "canal", "depense", "impressions",
                                       "clics", "conversions", "revenu"])
    # défauts volontaires, comme dans un vrai export : doublons, valeurs manquantes ou négatives
    doublons = df.sample(12, random_state=graine)
    defauts = df.sample(8, random_state=graine + 1).index
    df.loc[defauts[:4], "depense"] = np.nan
    df.loc[defauts[4:], "depense"] = -1.0
    return pd.concat([df, doublons], ignore_index=True)


def main() -> dict:
    brut = simuler()
    sql = requetes(ICI / "requetes.sql")
    con = base_sql(campagnes_brutes=brut)
    propre = pd.read_sql(sql["nettoyage"], con)
    propre.to_sql("campagnes", con, index=False)
    perf = pd.read_sql(sql["performance_canal"], con)
    tendance = pd.read_sql(sql["tendance_mensuelle"], con)

    assert not propre.duplicated(["date", "canal"]).any()
    assert abs(perf.depense.sum() - propre.depense.sum()) < len(perf)

    (ICI / "data").mkdir(exist_ok=True)
    (ICI / "resultats").mkdir(exist_ok=True)
    brut.to_csv(ICI / "data" / "campagnes_brutes.csv", index=False)
    perf.to_csv(ICI / "resultats" / "performance_canal.csv", index=False)
    tendance.to_csv(ICI / "resultats" / "tendance_mensuelle.csv", index=False)
    graphique(perf.canal, perf.roas, "Revenu attribué pour 1 € dépensé (ROAS)",
              ICI / "resultats" / "roas.png", format_valeur="{:.2f}")
    print(f"Lignes brutes : {len(brut)} | conservées : {len(propre)}")
    print(perf.to_string(index=False))
    return {"lignes_brutes": len(brut), "lignes_propres": len(propre),
            "canaux": perf.to_dict("records")}


if __name__ == "__main__":
    main()

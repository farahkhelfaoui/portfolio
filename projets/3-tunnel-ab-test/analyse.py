"""Tunnel de conversion et test A/B sur des sessions SIMULÉES (graine fixe)."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ICI = Path(__file__).parent
sys.path.insert(0, str(ICI.parent))
from commun import graphique  # noqa: E402

ETAPES = ["Visite", "Fiche produit", "Panier", "Paiement", "Achat"]


def simuler(n=40000, graine=11) -> pd.DataFrame:
    rng = np.random.default_rng(graine)
    df = pd.DataFrame({
        "session_id": np.arange(1, n + 1),
        "variante": rng.choice(["A", "B"], n),
        "appareil": rng.choice(["Mobile", "Ordinateur"], n, p=[0.68, 0.32]),
    })
    atteint = np.ones(n, dtype=bool)
    df["etape_max"] = 0
    for i, taux in enumerate([0.55, 0.28, 0.55, 0.62], start=1):
        p = np.full(n, taux)
        if i == 1:  # la variante B change la page d'arrivée
            p += np.where(df.variante == "B", 0.05, 0.0)
        if i == 4:  # le paiement est plus difficile sur mobile
            p -= np.where(df.appareil == "Mobile", 0.14, 0.0)
        atteint &= rng.random(n) < p
        df.loc[atteint, "etape_max"] = i
    return df


def test_proportions(x_a, n_a, x_b, n_b):
    """Test z bilatéral de deux proportions et intervalle de confiance à 95 %."""
    p_a, p_b = x_a / n_a, x_b / n_b
    p = (x_a + x_b) / (n_a + n_b)
    z = (p_b - p_a) / math.sqrt(p * (1 - p) * (1 / n_a + 1 / n_b))
    es = math.sqrt(p_a * (1 - p_a) / n_a + p_b * (1 - p_b) / n_b)
    return math.erfc(abs(z) / math.sqrt(2)), (p_b - p_a - 1.96 * es, p_b - p_a + 1.96 * es)


def main() -> dict:
    df = simuler()
    n = df.groupby("variante").size()

    # répartition du trafic : un déséquilibre anormal invaliderait le test
    ecart = abs(n["A"] - n["B"]) / math.sqrt(len(df))
    p_repartition = math.erfc(ecart / math.sqrt(2))
    assert p_repartition > 0.001, "Répartition A/B déséquilibrée"

    tunnel = pd.DataFrame({"etape": ETAPES,
                           "sessions": [int((df.etape_max >= i).sum()) for i in range(5)]})
    tunnel["part_des_visites"] = (100 * tunnel.sessions / len(df)).round(1)
    tunnel["passage"] = (100 * tunnel.sessions / tunnel.sessions.shift()).round(1)

    tests = []
    for nom, seuil in [("Passage à la fiche produit", 1), ("Achat", 4)]:
        x = df.etape_max.ge(seuil).groupby(df.variante).sum()
        p_val, ic = test_proportions(x["A"], n["A"], x["B"], n["B"])
        tests.append({"mesure": nom, "n_a": int(n["A"]), "x_a": int(x["A"]), "n_b": int(n["B"]), "x_b": int(x["B"]),
                      "taux_a": round(100 * x["A"] / n["A"], 2),
                      "taux_b": round(100 * x["B"] / n["B"], 2),
                      "ic_bas": round(100 * ic[0], 2), "ic_haut": round(100 * ic[1], 2),
                      "p_value": float(f"{p_val:.2g}")})

    paiement = df[df.etape_max >= 3]
    appareils = (100 * paiement.etape_max.eq(4).groupby(paiement.appareil).mean()).round(1)

    (ICI / "data").mkdir(exist_ok=True)
    (ICI / "resultats").mkdir(exist_ok=True)
    df.to_csv(ICI / "data" / "sessions.csv", index=False)
    tunnel.to_csv(ICI / "resultats" / "tunnel.csv", index=False)
    pd.DataFrame(tests).to_csv(ICI / "resultats" / "test_ab.csv", index=False)
    graphique(tunnel.etape, tunnel.part_des_visites, "Sessions restantes à chaque étape (%)",
              ICI / "resultats" / "tunnel.png", mis_en_avant=4, format_valeur="{:.1f} %")
    print(tunnel.to_string(index=False))
    print(pd.DataFrame(tests).to_string(index=False))
    print("Paiement validé par appareil (%) :", appareils.to_dict())
    return {"sessions": len(df), "tunnel": tunnel.fillna(100).to_dict("records"),
            "tests": tests, "paiement_par_appareil": appareils.to_dict()}


if __name__ == "__main__":
    main()

"""Génère les trois études de cas (etudes/*.html) à partir des résultats des projets.

À relancer après `python projets/tout_lancer.py` :  python outils/etudes.py
Les chiffres viennent des fichiers CSV ; les phrases d'interprétation sont à relire s'ils changent.
"""
import csv
import html
import math
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
PROJETS = RACINE / "projets"
SORTIE = RACINE / "etudes"


def lire(chemin):
    with open(PROJETS / chemin, encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------- textes bilingues et nombres ----------
def t(balise, fr, en, attrs=""):
    """Élément avec son texte français et sa version anglaise."""
    return f'<{balise}{" " + attrs if attrs else ""} data-en="{html.escape(en)}">{html.escape(fr)}</{balise}>'


def nombre(v, d=1):
    """Renvoie (français, anglais)."""
    en = f"{float(v):,.{d}f}"
    return en.replace(",", " ").replace(".", ","), en


def pc(v, d=1):
    fr, en = nombre(v, d)
    return fr + " %", en + "%"


def euro(v, d=0):
    fr, en = nombre(v, d)
    return fr + " €", "€" + en


SEGMENTS = {"Champions": "Champions", "À réactiver": "To win back", "Fidèles": "Loyal",
            "Occasionnels": "Occasional", "Récents": "Recent"}
CANAUX = {"E-mail": "Email", "Search": "Search", "Réseaux sociaux": "Social ads", "Display": "Display"}
ETAPES = {"Visite": "Visit", "Fiche produit": "Product page", "Panier": "Cart", "Paiement": "Checkout", "Achat": "Purchase"}


def cellule(v):
    return t("td", *v) if isinstance(v, tuple) else f"<td>{html.escape(str(v))}</td>"


def tableau(entetes, lignes):
    tete = "".join(t("th", *e) for e in entetes)
    corps = "".join("<tr>" + "".join(cellule(v) for v in ligne) + "</tr>" for ligne in lignes)
    return f'<div class="defile"><table><tr>{tete}</tr>{corps}</table></div>'


def barres(titre, lignes, maximum=None):
    """lignes : (libellé, valeur, texte, mise en avant)."""
    maximum = maximum or max(v for _, v, _, _ in lignes)
    rangs = "".join(
        f'<div class="ligne{" fort" if fort else ""}">{t("span", *lib)}<span class="piste">'
        f'<span class="barre" style="width:{100 * v / maximum:.2f}%"></span></span>{t("span", *texte, "class=\"valeur\"")}</div>'
        for lib, v, texte, fort in lignes)
    return (f'<figure>{t("figcaption", *titre)}{t("p", "Données simulées.", "Simulated data.", "class=\"note\"")}'
            f'<div class="barres">{rangs}</div></figure>')


def liste(elements, balise="ul"):
    return f"<{balise}>" + "".join(t("li", *e) for e in elements) + f"</{balise}>"


def code(titre, texte, chemin):
    return (f'<details class="code">{t("summary", *titre)}<pre><code>{html.escape(texte.strip())}</code></pre></details>'
            f'<p class="liens">{t("a", "Voir le fichier complet", "View the full file", f"href=\"../projets/{chemin}\" data-code")}</p>')


def partie(titre, *contenu):
    return f'<section class="partie">{t("h2", *titre)}<div>{"".join(contenu)}</div></section>'


def p(fr, en):
    return t("p", fr, en)


# ---------- contenu des trois études ----------
def etude_rfm():
    seg = lire("1-segmentation-rfm/resultats/segments.csv")
    s = {x["segment"]: x for x in seg}
    clients = sum(int(x["clients"]) for x in seg)
    ca = sum(float(x["chiffre_affaires"]) for x in seg)
    ch, ar = s["Champions"], s["À réactiver"]
    sql = (PROJETS / "1-segmentation-rfm/requetes.sql").read_text(encoding="utf-8")
    graphique = barres(("Part du chiffre d'affaires par segment", "Share of revenue by segment"),
                       [((x["segment"], SEGMENTS[x["segment"]]), float(x["part_ca"]), pc(x["part_ca"]),
                         x["segment"] == "À réactiver") for x in seg])
    return dict(
        fichier="segmentation.html",
        sujet=("Segmentation client", "Customer segmentation"),
        question=("Quels clients faut-il garder ou reconquérir ?", "Which customers should we keep or win back?"),
        decision=("Commencer par reconquérir les clients inactifs qui achetaient souvent, et mesurer l'effet avec un groupe témoin.",
                  "Start by winning back lapsed customers who used to buy often, and measure the effect with a control group."),
        chiffres=[(pc(ar["part_ca"]), ("du chiffre d'affaires vient du segment à réactiver", "of revenue comes from the win-back segment")),
                  (nombre(ar["clients"], 0), ("clients concernés", "customers concerned")),
                  (nombre(ar["recence_moyenne"], 0), ("jours en moyenne depuis leur dernier achat", "days on average since their last purchase"))],
        corps=[
            partie(("Le contexte", "Context"),
                   p("Cas d'école : une boutique en ligne dispose d'un budget de fidélisation limité et doit choisir à qui s'adresser en premier.",
                     "Practice case: an online shop has a limited retention budget and must choose whom to contact first.")),
            partie(("Les données et les contrôles", "Data and checks"),
                   liste([(f"{nombre(clients, 0)[0]} clients et {nombre(ca, 0)[0]} € de commandes sur 12 mois, simulés.",
                           f"{nombre(clients, 0)[1]} customers and €{nombre(ca, 0)[1]} of orders over 12 months, simulated."),
                          ("Aucune valeur manquante, aucun montant nul ou négatif.", "No missing values, no zero or negative amounts."),
                          ("Les totaux par segment sont rapprochés des commandes : aucun client ni euro perdu.",
                           "Segment totals are reconciled with the orders: no customer or euro lost.")])),
            partie(("L'analyse", "Analysis"),
                   p("Chaque client est décrit par la récence, la fréquence et le montant de ses achats, puis classé avec des règles lisibles par une équipe marketing.",
                     "Each customer is described by recency, frequency and monetary value, then classified with rules a marketing team can read."),
                   graphique,
                   tableau([("Segment", "Segment"), ("Clients", "Customers"), ("Part des clients", "Share of customers"),
                            ("Part du CA", "Share of revenue"), ("Récence (j)", "Recency (days)"), ("Commandes", "Orders")],
                           [[(x["segment"], SEGMENTS[x["segment"]]), nombre(x["clients"], 0), pc(x["part_clients"]), pc(x["part_ca"]),
                             nombre(x["recence_moyenne"], 0), nombre(x["frequence_moyenne"])] for x in seg])),
            partie(("Le plan d'action proposé", "Proposed action plan"),
                   liste([("Envoyer au segment à réactiver une offre limitée dans le temps.", "Send the win-back segment a time-limited offer."),
                          ("Garder au hasard une partie du segment sans offre, comme groupe témoin.", "Randomly hold out part of the segment with no offer, as a control group."),
                          ("Comparer le taux de réachat et la marge entre les deux groupes avant d'étendre.", "Compare repurchase rate and margin between both groups before scaling."),
                          (f"En parallèle, soigner les Champions : {pc(ch['part_clients'])[0]} des clients pour {pc(ch['part_ca'])[0]} du chiffre d'affaires.",
                           f"Meanwhile, look after Champions: {pc(ch['part_clients'])[1]} of customers for {pc(ch['part_ca'])[1]} of revenue.")], "ol")),
            partie(("Les limites", "Limits"),
                   liste([("Les données sont simulées : les résultats illustrent la méthode.", "The data is simulated: results illustrate the method."),
                          ("Les seuils (60 et 120 jours, 3 et 5 commandes) sont à adapter au cycle d'achat réel.", "Thresholds (60 and 120 days, 3 and 5 orders) must fit the real buying cycle."),
                          ("Le chiffre d'affaires passé ne dit pas combien de clients reviendront.", "Past revenue does not say how many customers will come back.")])),
            partie(("Le code", "Code"), code(("Afficher la requête SQL", "Show the SQL query"), sql, "1-segmentation-rfm/requetes.sql")),
        ])


def etude_campagnes():
    perf = lire("2-performance-campagnes/resultats/performance_canal.csv")
    c = {x["canal"]: x for x in perf}
    tendance = lire("2-performance-campagnes/resultats/tendance_mensuelle.csv")
    mois = sorted({x["mois"] for x in tendance})
    r = {(x["canal"], x["mois"]): x["roas"] for x in tendance}
    noms_mois = {"05": ("mai", "May"), "06": ("juin", "Jun"), "07": ("juil.", "Jul"),
                 "08": ("août", "Aug"), "09": ("sept.", "Sep"), "10": ("oct.", "Oct")}
    sql = (PROJETS / "2-performance-campagnes/requetes.sql").read_text(encoding="utf-8")
    search, display = c["Search"], c["Display"]
    transfert = 0.2 * float(display["depense"]) / len(mois)
    graphique = barres(("Revenu attribué pour 1 € dépensé (ROAS)", "Attributed revenue per €1 spent (ROAS)"),
                       [((x["canal"], CANAUX[x["canal"]]), float(x["roas"]), nombre(x["roas"], 2), x["canal"] == "Search") for x in perf])
    return dict(
        fichier="campagnes.html",
        sujet=("Performance média", "Media performance"),
        question=("Quel canal rapporte pour chaque euro dépensé ?", "What does each channel return per euro spent?"),
        decision=("Tester par paliers un transfert de budget du Display vers Search, avec une règle d'arrêt sur le coût par acquisition.",
                  "Test moving budget from Display to Search in steps, with a stop rule on cost per acquisition."),
        chiffres=[(euro(search["roas"], 2), ("de revenu attribué par euro sur Search", "attributed revenue per euro on Search")),
                  (euro(display["roas"], 2), ("par euro sur le Display", "per euro on Display")),
                  (euro(display["cpa"], 2), (f"par acquisition en Display, contre {euro(search['cpa'], 2)[0]} sur Search",
                                             f"per acquisition on Display, vs {euro(search['cpa'], 2)[1]} on Search"))],
        corps=[
            partie(("Le contexte", "Context"),
                   p("Cas d'école : une équipe marketing répartit son budget entre quatre canaux et veut savoir lequel renforcer.",
                     "Practice case: a marketing team splits its budget across four channels and wants to know which to strengthen.")),
            partie(("Les données et les contrôles", "Data and checks"),
                   liste([("Six mois de statistiques quotidiennes sur quatre canaux, simulées, avec des défauts volontaires.",
                           "Six months of daily statistics on four channels, simulated, with deliberate defects."),
                          ("748 lignes brutes, 728 conservées : 12 doublons et 8 dépenses manquantes ou négatives écartés.",
                           "748 raw rows, 728 kept: 12 duplicates and 8 missing or negative spend values removed."),
                          ("Les divisions par zéro sont neutralisées dans les requêtes.", "Divisions by zero are neutralised in the queries.")])),
            partie(("L'analyse", "Analysis"), graphique,
                   tableau([("Canal", "Channel"), ("Dépense", "Spend"), ("Revenu attribué", "Attributed revenue"), ("CTR", "CTR"),
                            ("Conversion", "Conversion"), ("CPA", "CPA"), ("ROAS", "ROAS")],
                           [[(x["canal"], CANAUX[x["canal"]]), euro(x["depense"]), euro(x["revenu_attribue"]), pc(x["ctr_pct"], 2),
                             pc(x["conversion_pct"], 2), euro(x["cpa"], 2), nombre(x["roas"], 2)] for x in perf]),
                   t("h3", "ROAS mois par mois", "ROAS month by month"),
                   tableau([("Canal", "Channel")] + [noms_mois[m[-2:]] for m in mois],
                           [[(x["canal"], CANAUX[x["canal"]])] + [nombre(r[(x["canal"], m)], 2) for m in mois] for x in perf])),
            partie(("Le plan d'action proposé", "Proposed action plan"),
                   liste([(f"Déplacer 20 % du budget Display vers Search, soit environ {euro(transfert)[0]} par mois, pendant quatre semaines.",
                           f"Move 20% of the Display budget to Search, about {euro(transfert)[1]} a month, for four weeks."),
                          ("Fixer avant le test le coût par acquisition maximal accepté sur Search, et revenir en arrière s'il est dépassé.",
                           "Set the highest acceptable Search cost per acquisition before the test, and roll back if it is exceeded."),
                          ("Vérifier avec un test d'incrémentalité ce que le Display apporte réellement avant toute coupe plus forte.",
                           "Run an incrementality test on what Display really adds before any deeper cut.")], "ol")),
            partie(("Les limites", "Limits"),
                   liste([("Le revenu attribué n'est pas le revenu incrémental.", "Attributed revenue is not incremental revenue."),
                          ("Le rendement d'un canal baisse souvent quand on augmente son budget : le ROAS actuel ne se prolonge pas en ligne droite.",
                           "A channel's return often falls as its budget grows: current ROAS does not extend in a straight line."),
                          ("L'e-mail touche des clients déjà acquis et son volume est limité par la liste.",
                           "Email reaches existing customers and its volume is capped by the list."),
                          ("Le ROAS ne tient pas compte de la marge.", "ROAS ignores margin.")])),
            partie(("Le code", "Code"), code(("Afficher les requêtes SQL", "Show the SQL queries"), sql, "2-performance-campagnes/requetes.sql")),
        ])


def etude_ab():
    tunnel = lire("3-tunnel-ab-test/resultats/tunnel.csv")
    tests = lire("3-tunnel-ab-test/resultats/test_ab.csv")
    fiche, achat = tests
    source = (PROJETS / "3-tunnel-ab-test/analyse.py").read_text(encoding="utf-8")
    fonction = re.search(r"def test_proportions.*?(?=\n\ndef )", source, re.S).group(0)
    pa, pb = int(achat["x_a"]) / int(achat["n_a"]), int(achat["x_b"]) / int(achat["n_b"])
    besoin = (1.959964 + 0.841621) ** 2 * (pa * (1 - pa) + pb * (1 - pb)) / (pb - pa) ** 2
    besoin = round(besoin, -3)
    n_a, n_b = int(achat["n_a"]), int(achat["n_b"])
    p_split = math.erfc(abs(n_a - n_b) / math.sqrt(n_a + n_b) / math.sqrt(2))
    graphique = barres(("Sessions restantes à chaque étape", "Sessions remaining at each step"),
                       [((x["etape"], ETAPES[x["etape"]]), float(x["part_des_visites"]), pc(x["part_des_visites"]),
                         x["etape"] == "Achat") for x in tunnel], maximum=100)
    mesures = {"Passage à la fiche produit": "Reached product page", "Achat": "Purchase"}

    def valeur_p(v):
        return ("< 0,001", "< 0.001") if float(v) < 0.001 else nombre(v, 2)

    return dict(
        fichier="ab-test.html",
        sujet=("Conversion et expérimentation", "Conversion and experimentation"),
        question=("La nouvelle page d'arrivée vend-elle vraiment mieux ?", "Does the new landing page really sell more?"),
        decision=("Ne pas annoncer de ventes en plus pour la page B, et traiter d'abord le paiement sur mobile.",
                  "Do not claim extra sales for page B, and fix mobile checkout first."),
        chiffres=[(pc(fiche["taux_b"]), (f"passent à la fiche produit avec B, contre {pc(fiche['taux_a'])[0]} avec A",
                                         f"reach a product page with B, vs {pc(fiche['taux_a'])[1]} with A")),
                  (valeur_p(achat["p_value"]), ("valeur p sur les achats : écart non significatif", "p-value on purchases: not significant")),
                  (("47,7 %", "47.7%"), ("de paiements réussis sur mobile, contre 64,2 % sur ordinateur", "successful checkouts on mobile, vs 64.2% on desktop"))],
        corps=[
            partie(("Le contexte", "Context"),
                   p("Cas d'école : une boutique en ligne compare sa page d'arrivée actuelle (A) à une nouvelle version (B).",
                     "Practice case: an online shop compares its current landing page (A) with a new version (B).")),
            partie(("Les données et les contrôles", "Data and checks"),
                   liste([(f"{nombre(n_a + n_b, 0)[0]} sessions simulées, réparties au hasard.", f"{nombre(n_a + n_b, 0)[1]} simulated sessions, randomly split."),
                          (f"Répartition A/B : {nombre(n_a, 0)[0]} et {nombre(n_b, 0)[0]} (p = {nombre(p_split, 2)[0]}), pas de déséquilibre anormal.",
                           f"A/B split: {nombre(n_a, 0)[1]} and {nombre(n_b, 0)[1]} (p = {nombre(p_split, 2)[1]}), no abnormal imbalance.")])),
            partie(("L'analyse", "Analysis"), graphique,
                   tableau([("Mesure", "Metric"), ("Page A", "Page A"), ("Page B", "Page B"), ("IC 95 % de l'écart (points)", "95% CI of difference (points)"), ("p", "p")],
                           [[(x["mesure"], mesures[x["mesure"]]), pc(x["taux_a"], 2), pc(x["taux_b"], 2),
                             (f"{nombre(x['ic_bas'], 2)[0]} à {nombre(x['ic_haut'], 2)[0]}", f"{nombre(x['ic_bas'], 2)[1]} to {nombre(x['ic_haut'], 2)[1]}"),
                             valeur_p(x["p_value"])] for x in tests]),
                   p(f"Pour détecter avec 80 % de puissance un écart d'achat de la taille observée, il faudrait environ {nombre(besoin, 0)[0]} sessions par version, contre {nombre(n_a, 0)[0]} ici. Ce calcul sert à préparer un prochain test, pas à relire celui-ci.",
                     f"To detect a purchase difference of the observed size with 80% power, about {nombre(besoin, 0)[1]} sessions per version would be needed, against {nombre(n_a, 0)[1]} here. This is for planning a next test, not for re-reading this one.")),
            partie(("Le plan d'action proposé", "Proposed action plan"),
                   liste([("Ne pas promettre de gain de ventes à partir de ce test.", "Do not promise a sales gain from this test."),
                          ("Analyser l'étape de paiement sur mobile : erreurs, champs, moyens de paiement.", "Investigate mobile checkout: errors, form fields, payment methods."),
                          ("Pour un nouveau test sur les achats, fixer la taille d'échantillon avant de commencer.", "For a new purchase test, set the sample size before starting.")], "ol")),
            partie(("Les limites", "Limits"),
                   liste([("Les données sont simulées.", "The data is simulated."),
                          ("Deux mesures sont testées : plus on en ajoute, plus le risque de faux positif augmente.", "Two metrics are tested: the more are added, the higher the false-positive risk."),
                          ("L'écart entre mobile et ordinateur est une observation, pas le résultat d'une expérience.", "The mobile versus desktop gap is an observation, not an experimental result.")])),
            partie(("Le code", "Code"), code(("Afficher le test statistique en Python", "Show the statistical test in Python"), fonction, "3-tunnel-ab-test/analyse.py")),
        ])


# ---------- mise en page ----------
def page(e, precedente, suivante):
    q_fr, q_en = e["question"]
    chiffres = "".join(f"<li>{t('strong', *v)}{t('span', *lib)}</li>" for v, lib in e["chiffres"])
    voisins = "".join(
        f'<a href="{v["fichier"]}">{t("span", quoi[0], quoi[1])}{t("strong", *v["question"])}</a>'
        for v, quoi in ((precedente, ("Étude précédente", "Previous case study")), (suivante, ("Étude suivante", "Next case study"))))
    return f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title data-en="{html.escape(q_en)} | Farah Khelfaoui">{html.escape(q_fr)} | Farah Khelfaoui</title>
<meta name="description" content="{html.escape(e['decision'][0])}">
<meta name="theme-color" content="#333a1e">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=Newsreader:opsz,wght@6..72,500;6..72,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/style.css">
</head>
<body class="etude">
<div class="haut">
  <nav class="cadre" aria-label="Navigation">
    <a class="marque" href="../index.html">Farah Khelfaoui</a>
    {t("a", "Tous les projets", "All projects", 'class="retour" href="../index.html#projets"')}
    <span class="langues" role="group" aria-label="Langue / Language"><button type="button" data-lang="fr">FR</button><button type="button" data-lang="en">EN</button></span>
  </nav>
</div>
<header class="tete">
  <div class="cadre">
    {t("p", *e["sujet"], 'class="sujet"')}
    {t("h1", q_fr, q_en)}
    <div class="decision">{t("h2", "La recommandation", "Recommendation")}{t("p", *e["decision"])}</div>
    <ul class="cles">{chiffres}</ul>
    {t("p", "Projet personnel sur données simulées.", "Personal project on simulated data.", 'class="avis"')}
  </div>
</header>
<main class="cadre">{"".join(e["corps"])}
<nav class="voisins" aria-label="Autres études">{voisins}</nav>
</main>
<footer class="bas"><div class="cadre">{t("a", "Retour au portfolio", "Back to the portfolio", 'href="../index.html"')}<a href="https://github.com/farahkhelfaoui">GitHub</a></div></footer>
<script src="../assets/etude.js"></script>
</body>
</html>
'''


def main():
    etudes = [etude_rfm(), etude_campagnes(), etude_ab()]
    SORTIE.mkdir(exist_ok=True)
    for i, e in enumerate(etudes):
        (SORTIE / e["fichier"]).write_text(page(e, etudes[i - 1], etudes[(i + 1) % len(etudes)]), encoding="utf-8", newline="\n")
        print("écrit", e["fichier"])


if __name__ == "__main__":
    main()

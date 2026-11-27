# Segmentation RFM

**Question.** Quels clients faut-il garder, faire grandir ou reconquérir ?

**Données.** 2 000 clients et leurs commandes sur 12 mois, simulés.

**Méthode.** Récence, fréquence et montant calculés en SQL, puis règles de segmentation lisibles (`requetes.sql`). Contrôle : aucun client ni euro perdu entre les commandes et les segments.

**Résultat.** Les Champions représentent 9,5 % des clients et 28,2 % du chiffre d'affaires. Le segment « À réactiver » pèse presque autant (27,6 %) alors qu'il n'a plus commandé depuis 223 jours en moyenne.

**Décision proposée.** Lancer d'abord la reconquête du segment « À réactiver », avec un groupe témoin pour mesurer l'effet réel.

**Limites.** Données simulées ; les seuils (60 et 120 jours, 3 et 5 commandes) sont à adapter au cycle d'achat réel.

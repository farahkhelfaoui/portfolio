-- name: rfm_segments
-- Récence, fréquence et montant par client, puis attribution d'un segment.
WITH client AS (
    SELECT
        client_id,
        CAST(julianday('2026-11-01') - julianday(MAX(date_commande)) AS INTEGER) AS recence_jours,
        COUNT(*)     AS frequence,
        SUM(montant) AS montant
    FROM commandes
    GROUP BY client_id
),
segmente AS (
    SELECT
        *,
        CASE
            WHEN recence_jours <= 60  AND frequence >= 5 THEN 'Champions'
            WHEN recence_jours <= 120 AND frequence >= 3 THEN 'Fidèles'
            WHEN recence_jours <= 60                     THEN 'Récents'
            WHEN recence_jours >  120 AND frequence >= 3 THEN 'À réactiver'
            ELSE 'Occasionnels'
        END AS segment
    FROM client
)
SELECT
    segment,
    COUNT(*)                                                      AS clients,
    ROUND(100.0 * COUNT(*)     / SUM(COUNT(*))     OVER (), 1)    AS part_clients,
    ROUND(SUM(montant), 0)                                        AS chiffre_affaires,
    ROUND(100.0 * SUM(montant) / SUM(SUM(montant)) OVER (), 1)    AS part_ca,
    ROUND(AVG(recence_jours), 0)                                  AS recence_moyenne,
    ROUND(AVG(frequence), 1)                                      AS frequence_moyenne
FROM segmente
GROUP BY segment
ORDER BY part_ca DESC;

-- name: nettoyage
-- Supprime les doublons exacts et écarte les lignes incohérentes.
SELECT DISTINCT *
FROM campagnes_brutes
WHERE depense IS NOT NULL
  AND depense >= 0
  AND clics <= impressions;

-- name: performance_canal
-- NULLIF évite les divisions par zéro.
SELECT
    canal,
    ROUND(SUM(depense), 0)                                   AS depense,
    ROUND(SUM(revenu), 0)                                    AS revenu_attribue,
    ROUND(100.0 * SUM(clics)       / NULLIF(SUM(impressions), 0), 2) AS ctr_pct,
    ROUND(100.0 * SUM(conversions) / NULLIF(SUM(clics), 0), 2)       AS conversion_pct,
    ROUND(SUM(depense) / NULLIF(SUM(clics), 0), 2)           AS cpc,
    ROUND(SUM(depense) / NULLIF(SUM(conversions), 0), 2)     AS cpa,
    ROUND(SUM(revenu)  / NULLIF(SUM(depense), 0), 2)         AS roas
FROM campagnes
GROUP BY canal
ORDER BY roas DESC;

-- name: tendance_mensuelle
WITH mois AS (
    SELECT substr(date, 1, 7) AS mois, canal,
           SUM(revenu) / NULLIF(SUM(depense), 0) AS roas
    FROM campagnes
    GROUP BY 1, 2
)
SELECT mois, canal,
       ROUND(roas, 2) AS roas,
       ROUND(roas - LAG(roas) OVER (PARTITION BY canal ORDER BY mois), 2) AS variation
FROM mois
ORDER BY canal, mois;

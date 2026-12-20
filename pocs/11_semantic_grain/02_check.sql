-- Stop if this returns any row. Do not rely on logical keys to clean data.
SELECT 'duplicate_contract' AS problem, contract_id AS bad_id
FROM lab11_contracts GROUP BY contract_id HAVING COUNT(*) > 1
UNION ALL
SELECT 'duplicate_payment', payment_id FROM lab11_payments GROUP BY payment_id HAVING COUNT(*) > 1
UNION ALL
SELECT 'orphan', p.payment_id FROM lab11_payments p LEFT JOIN lab11_contracts c
  ON p.contract_id=c.contract_id WHERE c.contract_id IS NULL;

-- Negative controls: A -> 400 / 100, B -> 700 / 500.
SELECT c.segment, SUM(c.premium) AS inflated, SUM(DISTINCT c.premium) AS dedup_amount
FROM lab11_contracts c LEFT JOIN lab11_payments p ON c.contract_id=p.contract_id
GROUP BY c.segment ORDER BY c.segment;

-- Reference SQL begins
WITH per_contract AS (
  SELECT contract_id, SUM(paid) AS paid_sum FROM lab11_payments GROUP BY contract_id
)
SELECT c.segment, SUM(c.premium) AS premium_sum, SUM(COALESCE(p.paid_sum,0)) AS payment_sum
FROM lab11_contracts c LEFT JOIN per_contract p ON c.contract_id=p.contract_id
GROUP BY c.segment ORDER BY c.segment;
-- Reference SQL ends

-- Grouped and global regression checks. All three rows must pass.
WITH expected AS (
 SELECT 'A' AS grp, 200 AS expected_premium, 60 AS expected_paid
 UNION ALL SELECT 'B',500,90 UNION ALL SELECT 'ALL',700,150
), observed AS (
 SELECT contract_group AS grp, premium_total, paid_total
 FROM SEMANTIC_VIEW(lab11_sv DIMENSIONS c.contract_group METRICS c.premium_total, p.paid_total)
 UNION ALL
 SELECT 'ALL',premium_total,paid_total
 FROM SEMANTIC_VIEW(lab11_sv METRICS c.premium_total, p.paid_total)
)
SELECT COALESCE(e.grp,o.grp) AS grp, expected_premium, premium_total, expected_paid, paid_total,
 IFF(COUNT(*) OVER (PARTITION BY COALESCE(e.grp,o.grp))=1 AND expected_premium=premium_total AND expected_paid=paid_total,'PASS','FAIL') AS verdict
FROM expected e FULL OUTER JOIN observed o ON e.grp=o.grp ORDER BY 1;

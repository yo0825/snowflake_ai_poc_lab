-- OPTIONAL: only where IMPORTS is available. First run the base case.
CREATE SEMANTIC VIEW lab11_imported
  IMPORTS (lab11_sv DIMENSIONS (c.contract_group) METRICS (c.premium_total,p.paid_total));
SELECT * FROM SEMANTIC_VIEW(lab11_imported
 DIMENSIONS c.contract_group METRICS c.premium_total,p.paid_total) ORDER BY contract_group;
-- After recording the result, remove only this newly created object.
DROP SEMANTIC VIEW lab11_imported;

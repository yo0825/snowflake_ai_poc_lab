-- Run one statement at a time in a dedicated EMPTY schema. Stop on errors.
CREATE TRANSIENT TABLE lab11_contracts (contract_id INT NOT NULL, segment VARCHAR NOT NULL, premium INT NOT NULL);
CREATE TRANSIENT TABLE lab11_payments (payment_id INT NOT NULL, contract_id INT NOT NULL, paid INT NOT NULL);
INSERT INTO lab11_contracts VALUES (1,'A',100),(2,'A',100),(3,'B',200),(4,'B',300);
INSERT INTO lab11_payments VALUES (11,1,10),(12,1,20),(13,1,30),(14,2,0),(15,3,40),(16,3,50);
-- A zero payment and a contract with no payment are separate cases.
CREATE SEMANTIC VIEW lab11_sv
  TABLES (
    c AS lab11_contracts PRIMARY KEY (contract_id),
    p AS lab11_payments PRIMARY KEY (payment_id)
  )
  RELATIONSHIPS (payment_contract AS p (contract_id) REFERENCES c)
  DIMENSIONS (c.contract_group AS c.segment)
  METRICS (c.premium_total AS SUM(c.premium), p.paid_total AS SUM(p.paid));

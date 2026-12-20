-- Run once, statement by statement in a NEW, EMPTY, dedicated test schema.
-- Stop on any error. Replace LAB15_APPROVED_WH with the approved warehouse.
create table lab15_raw (
  seq integer not null, item_id varchar not null,
  rev integer not null, amount integer not null
) change_tracking = true;
insert into lab15_raw values
(1,'A',1,100),(2,'B',2,220),(3,'C',1,300),(4,'A',2,110);
create dynamic table lab15_dt
  target_lag = downstream
  warehouse = LAB15_APPROVED_WH
  refresh_mode = incremental
  initialize = on_create
as
select item_id, rev, amount, seq as winning_seq,
       max(seq) over (partition by item_id) as seen_seq
from lab15_raw
qualify row_number() over (partition by item_id order by rev desc, seq desc) = 1;

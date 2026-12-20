-- Run after each phase. Both output rows must have mismatches = 0.
with expected as (
 select column1 as n, column2 as item_id, column3 as rev, column4 as amount,
        column5 as winning_seq, column6 as seen_seq
 from values
 (4,'A',2,110,4,4),(4,'B',2,220,2,2),(4,'C',1,300,3,3),
 (10,'A',3,120,5,10),(10,'B',2,220,2,6),(10,'C',1,300,7,7),(10,'D',1,410,9,9)
), sizes as (
 select count(*) as n, count(distinct seq) as nd from lab15_raw
), methods as (
 select 'dbt' as method union all select 'dt'
), actual as (
 select 'dbt' as method, item_id, rev, amount, winning_seq, seen_seq from lab15_latest
 union all
 select 'dt', item_id, rev, amount, winning_seq, seen_seq from lab15_dt
), balance as (
 select m.method, x.item_id, x.rev, x.amount, x.winning_seq, x.seen_seq, 1 as signum
 from expected x join sizes s on x.n = s.n cross join methods m
 union all
 select a.*, -1 from actual a
), diffs as (
 select method, item_id, rev, amount, winning_seq, seen_seq, abs(sum(signum)) as gap
 from balance group by method, item_id, rev, amount, winning_seq, seen_seq
)
select m.method, s.n as input_rows,
       case when s.n in (4,10) and s.n=s.nd then coalesce(sum(d.gap),0) else -1 end as mismatches
from methods m cross join sizes s left join diffs d on d.method=m.method
group by m.method, s.n, s.nd order by m.method;

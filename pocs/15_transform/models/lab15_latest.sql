{{ config(materialized='incremental', incremental_strategy='merge', unique_key='item_id') }}
with events as (
  select * from {{ target.database }}.{{ target.schema }}.lab15_raw
), ranked as (
  select e.item_id, e.rev, e.amount, e.seq as winning_seq,
         max(e.seq) over (partition by e.item_id) as seen_seq,
         row_number() over (partition by e.item_id order by e.rev desc, e.seq desc) as rn
  from events e
  {% if is_incremental() %}
  where e.item_id in (
    select item_id from events
    where seq > (select coalesce(max(seen_seq),0) from {{ this }})
  )
  {% endif %}
)
select item_id, rev, amount, winning_seq, seen_seq from ranked where rn = 1

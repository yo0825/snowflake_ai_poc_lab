"""Offline SQL logic check. No dbt compile, Snowflake connection or billing."""
from pathlib import Path
import re
import sqlite3

root = Path(__file__).resolve().parent
read = lambda name: (root / name).read_text(encoding="utf-8")
db = sqlite3.connect(":memory:")
db.execute("create table lab15_raw(seq integer primary key,item_id text,rev int,amount int)")
db.execute("create table lab15_latest(item_id text primary key,rev int,amount int,winning_seq int,seen_seq int)")
sql = read("models/lab15_latest.sql").split('\n',1)[1]
sql = sql.replace("{{ target.database }}.{{ target.schema }}.","").replace("{{ this }}","lab15_latest")
dt = read("01_init.sql").split("as\nselect item_id",1)[1]
fields, ordering = dt.split("from lab15_raw\nqualify ")
dt_logic = "select item_id,rev,amount,winning_seq,seen_seq from (select item_id"+fields+", "+ordering.split(" = 1;")[0]+" as rn from lab15_raw) where rn=1"
db.execute("create view lab15_dt as "+dt_logic)
check = read("03_check.sql").replace("select column1 as n, column2 as item_id, column3 as rev, column4 as amount,\n        column5 as winning_seq, column6 as seen_seq\n from values","values").replace("expected as (","expected(n,item_id,rev,amount,winning_seq,seen_seq) as (")
for name, n, changed in [("01_init.sql",4,3),("02_delta.sql",10,4),(None,10,0)]:
    if name:
        db.execute(re.search("insert into lab15_raw values[^;]*",read(name)).group())
    query = re.sub(r"{% if is_incremental\(\) %}(.*?){% endif %}",lambda m:m[1] if n>4 else "",sql,flags=re.S)
    rows = db.execute(query).fetchall()
    assert len(rows)==changed
    db.executemany("insert or replace into lab15_latest values (?,?,?,?,?)",rows)
    assert db.execute(check).fetchall()==[("dbt",n,0),("dt",n,0)]
db.execute("update lab15_latest set amount=200 where item_id='B'")
assert db.execute(check).fetchall()==[("dbt",10,2),("dt",10,0)]
print("PASS initial / delta / replay / stale overwrite detection")

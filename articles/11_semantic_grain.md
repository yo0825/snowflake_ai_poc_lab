# Snowflake Semantic Viewsで契約額を集計するとき、二重計上をどう見つけるか

支払いの明細を加えたら、契約額の合計が増えた。こんなとき、金額の重複を消すと、今度は別の契約まで集計から消えることがあります。

そこで、指標を共有する前に、同額の契約が2件あるケースと、支払いが一度もない契約をテストデータに入れてみます。この記事では、正解をどう決め、Snowflakeのセマンティックビューと照合するかを扱います。基準SQLはローカルのSQLiteで確認し、Snowflakeでの照合はこれからです。

## 100円の契約が2件あるとき

架空のグループAには、契約額が100円の契約が2件あります。一方には支払い明細が3件、もう一方には金額0円の明細が1件あります。契約を明細に結合してから合計すると、100円が4行に現れます。

| 集計方法 | A | B |
|---|---:|---:|
| 明細に左結合してSUM | 400円 | 700円 |
| 金額にSUM(DISTINCT …) | 100円 | 500円 |
| 明細を契約単位にまとめて左結合 | 200円 | 500円 |

上表は合成データでのSQLiteの結果です。Bには200円の契約に明細が2件、300円の契約には明細がありません。BだけならDISTINCTでも正しく見えるところが落とし穴です。さらに内部結合では、明細のない300円の契約を落とします。

## 正解を先に固定する

今回は契約が集計の母集団です。支払いを契約ごとにまとめてから契約に左結合し、支払いがない場合は合計に0円を加えます。

```sql
WITH paid AS (
  SELECT contract_id, SUM(paid) AS amount
  FROM lab11_payments GROUP BY contract_id
)
SELECT c.segment, SUM(c.premium), SUM(COALESCE(p.amount, 0))
FROM lab11_contracts c LEFT JOIN paid p ON c.contract_id = p.contract_id
GROUP BY c.segment;
```

この基準では全体の契約額は700円、支払額は150円です。支払いの有無そのものを数える場合、0円明細と明細なしは区別する必要があります。

## セマンティックビューに同じ問いを投げる

[CREATE SEMANTIC VIEW](https://docs.snowflake.com/en/sql-reference/sql/create-semantic-view) で契約と支払いを別の論理テーブルとして定義し、支払いから契約への参照関係を指定します。各指標を元のテーブルに置き、[SEMANTIC_VIEW句](https://docs.snowflake.com/en/sql-reference/constructs/semantic_view) で同時に呼び出します。

```sql
SELECT * FROM SEMANTIC_VIEW(lab11_sv
  DIMENSIONS c.contract_group
  METRICS c.premium_total, p.paid_total
);
```

[検証用SQL一式](../pocs/11_semantic_grain/README.md)では、グループ別と全体を独立に照合します。例えば契約1の所属をAからBへ変えると、全体は700円のまま、Aは100円、Bは600円に変わります。全体だけを監視すると、この差を検知できません。

| Snowflakeの検証項目 | 期待する契約額／支払額 | 実測 |
|---|---|---|
| A | 200円／60円 | 未実行 |
| B | 500円／90円 | 未実行 |
| 全体 | 700円／150円 | 未実行 |
| IMPORTSで指標を再利用した場合 | A・Bが元と一致 | 未実行 |

## どこまで共通化するか

契約単位の集計だけで足りるなら、事前集計したSQLビューでも要件を満たせます。複数の利用者が同じ指標を別の切り口で参照する場合には、セマンティックビューで定義を共有する価値があります。採用時は、各利用者が参照できる範囲と、定義変更後のグループ別集計を確かめたいところです。

[セマンティックビューへの問い合わせはGA](https://docs.snowflake.com/en/release-notes/2025/9_25)です。IMPORTSの利用可否は検証環境で別途確認します。速度、[ウェアハウス費用](https://docs.snowflake.com/en/user-guide/warehouses-considerations)、東京リージョンでの動作、BIやエージェント経由の結果は未確認です。

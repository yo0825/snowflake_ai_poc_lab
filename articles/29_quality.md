# dbtのテストに通った翌朝、SnowflakeでNULLが見つかったら

夜の変換ジョブは成功したのに、朝のレポートに担当部署のない行がある。担当者がまず知りたいのは、夜の検査で見逃したのか、その後にデータが変わったのかです。この二つを分けるには、検査対象と検査時刻を記録する必要があります。

## 同じ欠損を行と件数で見る

[dbtのデータテスト](https://docs.getdbt.com/docs/build/data-tests) では、条件に違反した行を返すSQLを書けます。[SnowflakeのNULL_COUNT](https://docs.snowflake.com/en/sql-reference/functions/dmf_null_count) は、対象列のNULL数を返すシステムデータメトリック関数（DMF）です。測定結果を業務上の合否に変えるため、ここでは許容件数を0件と決めます。

既存の検証用dbtプロジェクトで、次を `models/lab29.sql` に置きます。

```sql
select column1 as ticket_id, column2::varchar as team
from values (1,'東'),(2,NULL),(3,''),(4,'西'),(5,NULL)
```

`tests/lab29_missing.sql` は次の1行です。

```sql
select ticket_id from {{ ref('lab29') }} where team is null
```

専用の検証先で `dbt run --select lab29` の後、`dbt test --select lab29_missing` を実行します。続いて同じモデルの実際のリレーション名を確認し、同一データに次を実行します。以下は現在のスキーマで名前がLAB29の場合です。

```sql
SELECT SNOWFLAKE.CORE.NULL_COUNT(SELECT team FROM LAB29);
```

期待値は違反IDが2と5、DMFが2件です。ID 3の空文字も業務上の欠損なら3件になるはずです。両方に同じ変換 `NULLIF(TRIM(team), '')` を適用し、再度結果を照合します。ここで差が出れば、検査の定義か参照先を先に確認します。

## 夜と朝の差をどう検出するか

次に全件を有効にした版でテストを通し、その後1件だけNULLに変えてモデルを再作成します。DMFを呼ぶと期待値は1件です。dbtを再実行しても同じ1件を検出できるはずです。この例で検出時刻を決めるのは、いつ検査を実行するかです。

リリースを止める工程にはdbtの失敗判定、稼働中の推移を見る工程には[定期測定](https://docs.snowflake.com/en/user-guide/data-quality-working)を検討します。二重運用の費用と障害対応者が決まらなければ、先に一つの経路で違反行から原因にたどれるか確認します。

実機未測定です。Data Quality MonitoringにはEnterprise Edition以上が必要です。専用環境で権限と費用を確認し、定期測定はこの例では設定しません。試験後は今回作ったモデルだけを種別と所在を確認して片付けます。

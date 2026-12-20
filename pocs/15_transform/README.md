# 15 | 遅延イベントの増分変換

Snowflake・dbt は実機未実行。専用環境で人が順に実行する。合成10行のみ。追加投入は承認後。

## 前提

- dbt Core と互換性のある dbt-snowflake、承認済みの外部管理プロファイル lab15（ターゲット lab）、既存の専用ウェアハウス、空の検証スキーマを用意。認証情報やログは登録しない。識別子は引用不要の標準名を使う。
- SQLとdbtで同じDB・スキーマ・ロール・ウェアハウスを指定する。既存の利用権限、専用スキーマでのテーブル、ビュー、動的テーブル作成権限と自身の作成物に対する操作権限を確認。権限不足なら停止。権限変更、越境設定変更はしない。実施日、東京での提供条件、クラウド、エディション、バージョン、ウェアハウスサイズをローカルに記録。対象環境の可用性は未確認。
- 最新版の判断は rev 降順、同じ版の訂正は seq 降順。seq は到着時に確定する正の一意な通番。過去の通番の追加や行削除、上書きは対象外。実運用でこの条件が崩れる場合は再走査や変更履歴が必要。

## 手順

1. ローカルのみならこのディレクトリで `python test_local.py`。標準ライブラリでSQLの一部をSQLite向けに置換し、増分対象と正解、意図的な旧版上書きの検知を確認。dbtのコンパイル、MERGEやSnowflakeの更新動作は検証外。
2. 承認後、01_init.sql のウェアハウス名を実行時だけ置換。新規の空スキーマで一文ずつ実行。エラー時は中止。後続テーブルは作らず DOWNSTREAM で手動更新。初期化の成功を確認。
3. このディレクトリで `dbt run --target lab --select lab15_latest` を実行し、03_check.sql で両方式の input_rows が4、mismatches が0であることを確認。
4. 02_delta.sql を一度だけ実行し、更新履歴で成功を確認。同じdbtコマンドと03_check.sqlを繰り返す。期待は10行、差分0。次にINSERTをせず `alter dynamic table lab15_dt refresh;` とdbtを再実行して同じ結果を確認する。差分は欠落行数と余分な行数の合計。入力件数・通番の異常は -1。正解は03_check.sqlに固定。異常時は両出力を item_id 順で確認する。
5. results.csv のコピーに初期・増分・再実行ごとの結果を記載。クエリ履歴と動的テーブルの更新履歴から実際の更新方式、投入完了から反映までと処理時間を分けて記録。手作業の待ち時間を性能差に含めない。実行順とキャッシュを記録。識別子や未承認の結果は公開しない。
6. 失敗時も作成できたものを照合し、専用スキーマで今回作成したものに限り04_cleanup.sqlの該当文を順に実行。残存オブジェクトと課金状況を確認する。

## 費用・仕様

初期化1回と手動更新2回、dbt 3回、照合3回が目安。専用ウェアハウスの時間単価（クレジット/時）×課金対象秒数÷3600に、該当するクラウドサービス分と保存費を加える。再開時の最低課金を含む。単価・稼働時間は環境依存で未取得。共有分を按分できない場合は未取得と記録する。

[dbt増分モデル](https://docs.getdbt.com/docs/build/incremental-models) / [作成](https://docs.snowflake.com/en/sql-reference/sql/create-dynamic-table) / [手動更新](https://docs.snowflake.com/en/sql-reference/sql/alter-dynamic-table) / [対応SQL](https://docs.snowflake.com/en/user-guide/dynamic-tables/supported-queries) / [動的テーブルの費用](https://docs.snowflake.com/en/user-guide/dynamic-tables/cost)

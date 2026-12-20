# Snowflakeの技術選定を、失敗例から考える

[全30テーマのロードマップ案](https://github.com/yo0825/snowflake_ai_poc_lab/pull/1)と記事をつなぐ索引。番号はPoC ID。各記事は検証前の原稿で、リンク先のPRは別々にレビューできる。実機の結果や費用は承認後に追記する。

## 最初の3本と実行資材

| ID | 問い | ローカルで確認したこと |
|---|---|---|
| [11](https://github.com/yo0825/snowflake_ai_poc_lab/pull/4) | 同額の別契約を残して二重計上を防げるか | SQLiteでグループ別の誤集計と正解を比較 |
| [15](https://github.com/yo0825/snowflake_ai_poc_lab/pull/2) | 古い版が後から届くと最新版が消えるか | SQLiteで初期・追加・再処理・誤更新を確認 |
| [25](https://github.com/yo0825/snowflake_ai_poc_lab/pull/3) | 否定表現と言い換えをどう採点するか | 合成10件のルール判定と模擬応答の採点 |

各PRのFiles changedから記事と同じ番号のREADMEを参照。実機での合格条件、費用の見積もり、後処理を確認し、承認済みの専用環境のみで実行する。追加データや反復は承認後に扱う。

## 続編12本

ここからは設計の下書き。実行資材は未整備。各行の右端は次に集めたい証拠。

| ID | 原稿 | 確かめること |
|---|---|---|
| 12 | [SnowflakeのIMPORTSで共通指標を再利用すると、定義変更はどこまで届くか](../articles/12_imports.md) | 元の定義を変えた前後の再集計 |
| 05 | [Snowflake Cortex SenseとBusiness Ontologyで「顧客」の意味をどう揃えるか](../articles/05_ontology.md) | 曖昧な質問に対する聞き返しと採用定義 |
| 17 | [Snowflakeへの取り込みで更新が巻き戻る？ OpenflowとSnowpipeで確認する順序と削除](../articles/17_ingestion.md) | 遅延・再送・削除後の最終状態。16・18と連携 |
| 29 | [dbtのテストに通った翌朝、SnowflakeでNULLが見つかったら](../articles/29_quality.md) | 同じデータ・同じ時点の検査結果。19と連携 |
| 10 | [Snowflake PostgresとIcebergの「ゼロコピー」はどこからどこまでか](../articles/10_postgres.md) | 更新元、公開先、参照先の変更時刻 |
| 23 | [Snowflakeで問い合わせを分類する。従来型MLに任せる範囲をどう決めるか](../articles/23_ml.md) | 未知の言い換えに対するクラス別誤り |
| 26 | [SnowflakeのFAQ検索で、欲しい文書は何位に出たか。Recall@3とMRRを使い分ける](../articles/26_retrieval.md) | 正解文書の順位と検索漏れ |
| 06 | [Snowflake CoWorkのユーザーメモリを試す。次の会話に残したいのはどの条件か](../articles/06_memory.md) | CoWorkの明示記憶と一時条件の切り分け。Agent APIは別途確認 |
| 13 | [Snowflake Cortex Agentsで利用者の回答範囲と監査ログの閲覧範囲を切り分ける](../articles/13_access.md) | 回答範囲と監査権限の違い。20と連携 |
| 21 | [Snowflakeのウェアハウスを大きくして処理が半分になったら、費用も下がる？](../articles/21_warehouse.md) | キャッシュ条件と課金秒数を揃えた比較 |
| 22 | [SnowflakeのSQLテストで重複を検知したら、CIをどう止めるか](../articles/22_ci.md) | 異常データのときに後続処理が止まるか |
| 14 | [Snowflakeに取り込んだ10行が、Cortex Agentsの回答では6件になるまで](../articles/14_pipeline.md) | 入力から最終回答まで各段階の件数 |

## 残る15テーマ

- 03 は[既存の行単位処理の記事](../articles/03_ai_complete.md)と[検証資材](../pocs/03_ai_complete/README.md)を継続利用。実機検証待ち。
- 16・18・19・20 は続編と接点がある。各テーマの独立した実装・記事は設計待ち。
- 01・02・04・07・08・09・24・27・28・30 は設計待ち。既存の検証結果を流用できるか着手前に確認する。

次の実装候補は12・17・23。指標共有、取り込み、従来型MLをそれぞれ進める。モデルや機能が使えないときは、設定を変更せず理由を記録する。実測値、ログ、画面の掲載は公開承認の範囲に限る。

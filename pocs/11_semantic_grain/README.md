# 11｜契約と支払いの粒度を分ける

架空の契約4件と支払い6件。LLMは呼ばない。Snowflake実機は未実行。

## 実行順

1. Python 3の標準ライブラリだけで `python3 test_local.py` を実行する。SQLiteで基準SQL、誤集計、分類変更、キー重複・参照先欠落を確認する。Snowflake固有構文は対象外。
2. 承認済みの隔離環境で、空の専用スキーマと既存の許可済みウェアハウスを選択。DB、スキーマ、ウェアハウスの利用、CREATE TABLE、CREATE SEMANTIC VIEWおよび作成対象の所有・参照権限を確認する。権限不足や同名オブジェクトがあれば中断。権限変更や上書きはしない。
3. 同じセッションで 01_setup.sql → 02_check.sql を文ごとに実行し、エラー時は停止。最初の照合が0行、誤集計がA=400/100・B=700/500、基準SQLがA=200/60・B=500/90、最後はA・B・ALLの各1行がすべてPASSなら合格。グループ欠落・重複・NULLは不合格。差異があれば指標を別々に問い合わせ、支払いなしの契約4が残るか確認する。
4. 任意で 03_optional.sql を利用可能な環境のみで実行し、取り込んだ指標のA・Bが基準SQLと一致するか確認する。利用不可なら保留。定義変更時の再解決、権限差、BIやAnalyst経由の照合は別の検証条件として扱う。
5. results.csv の私用コピーに実測を記録。実行日、リージョン、エディション、バージョン、ロール種別、WHサイズ、キャッシュ条件、各照合の行数を併記する。経過時間はQuery History、計算費用は専用WHの計測値から取得。未取得は空欄。公開前に識別子を除去し、承認を得る。
6. 作成に成功したものだけを削除する。03のビューが残れば先にそのDROP文を実行し、04_cleanup.sql の対象を個別に照合してから実行する。

## 費用と条件

起動1回あたりのWH計算分の目安は「時間単価（credits/h）× max(60, 稼働秒数) ÷ 3600」。停止・再起動ごとに計算する。例えば1 credit/hを60秒なら約0.0167 credits（試算）。ストレージ、クラウドサービス等は別途。少量データで性能の優劣を結論づけない。東京での利用条件・単価・IMPORTSの提供状況は実行前に再確認する。

[CREATE SEMANTIC VIEW](https://docs.snowflake.com/en/sql-reference/sql/create-semantic-view) ・ [SEMANTIC_VIEW](https://docs.snowflake.com/en/sql-reference/constructs/semantic_view) ・ [WH課金](https://docs.snowflake.com/en/user-guide/warehouses-considerations) ・ [記事案](../../articles/11_semantic_grain.md)

# AI_COMPLETE 行単位処理
実機未実行。承認済み専用スキーマとWHを選択し、同一セッションで experiment.sql を文単位で実行。モデル名は地域・許可リストを確認して設定。トークン見積もりを確認してから有料処理を実行。10件の結果確認後、100/1000件への拡大は別途承認。固定指示400文字、入力5000文字。合成データは性能測定用で実業務精度を代表しない。SQL本文サイズとモデル入力制限は別の制約。
公式仕様: https://docs.snowflake.com/en/sql-reference/functions/ai_complete-single-string

# 25｜日本語の問い合わせ分類を同じ10件で比べる

初回は言い換え・否定・複数意図を含む合成10件で動作確認する。Python 3.10以降の標準ライブラリのみ。実機未検証。手元の採点プログラムは外部接続しない。

## ローカルでの準備

このフォルダで以下を実行。正解は cases.csv の gold。申し出が複数、または具体性が低い場合は REVIEW を正解とする。ルールは複数カテゴリに一致すれば REVIEW、単一ならそのカテゴリを返す。

```sh
python -B -m unittest -v
python benchmark.py --rule
python benchmark.py --sql APPROVED_MODEL_ID > "$HOME/lab25_run.sql"
```

APPROVED_MODEL_ID は実際に承認されたモデルIDに置き換える。生成SQLは合成文だけを送り、正解を渡さない。生成ファイル、回答、ログはリポジトリ外に保管。モデルごとに同じ手順でSQLを生成する。

## 手動実行前の確認

1. 承認済みの隔離環境で東京リージョン、モデルの域内提供、モデル利用許可、USE AI FUNCTIONS と CORTEX_USER または AI_FUNCTIONS_USER、既存ウェアハウスの利用可否を確認。越境が必要な候補や設定非対応モデルは保留。設定変更や権限昇格は行わない。
2. 料金表の単位が100万トークンの場合、推論費の目安は（見積入力総数 × 入力単価 ＋ 320 × 出力単価）÷ 100万。320は10件×出力上限32の想定で、請求上限の保証ではない。推論用トークン、キャッシュ、追加料金の条件を個別確認。ウェアハウス費は別計上。費用承認後に人間が1モデル10件のSELECTを1回だけ実行する。追加のモデル・反復・増量は人間の承認後。
3. クエリの結果をヘッダー id,response のUTF-8 CSVで保存。response は詳細JSON文字列。クエリ全体が失敗したら実行不可として理由を控える。失敗を無断再試行しない。結果行の不足・不正JSON・余分な説明は不正出力とし正答に含めない。重複IDやモデル混在は採点中止。

```sh
python benchmark.py --csv /path/to/response.csv
```

推論費の確定値があれば上記に --cost 金額 を加える。未取得は空欄のままにする。10件の出力と実測時間を results.csv の複製に記録。モデル版・時刻・エディション・設定・価格確認日・使用量根拠は notes に書く。batch_ms はクエリ履歴のバッチ経過時間。反復承認後のみモデルごとに順序を入れ替え、バッチ時間の中央値・p95を反復数と併記。個々の推論時間とは区別する。正答ゼロの費用単価は未定義。レビュー対象の見落としがあれば自動振り分けを保留し、人手で原因を調べる。

## 後処理と参照資料

SQLは永続オブジェクトを作らない。検証終了後はセッションを閉じ、結果CSVと手元の作業用SQLを組織の保管規定に沿って取り扱う。公開は承認済みの匿名集計のみ。

[AI_COMPLETE](https://docs.snowflake.com/en/sql-reference/functions/ai_complete-single-string) · [権限](https://docs.snowflake.com/en/user-guide/snowflake-cortex/aisql) · [リージョン](https://docs.snowflake.com/en/user-guide/snowflake-cortex/aisql-regional-availability) · [料金](https://docs.snowflake.com/en/user-guide/snowflake-cortex/pricing) · [記事案](../../articles/25_model_benchmark.md)

# Snowflakeに取り込んだ10行が、Cortex Agentsの回答では6件になるまで

「今月受け付けた申請は何件？」と聞いて、8件と返ってきたら正しいでしょうか。受付後の取消を含めるなら8件、取り消された申請を除くなら6件ということがあります。対話画面だけを見ていても、原因が質問の曖昧さか、変換処理の誤りかを判別できません。

この記事では「12月中に受け付け、同月末時点で取消になっていない申請数」を追います。取り込み、変換、指標定義、回答の各段階で照合できる小さな例を作ります。

## 10行の出どころ

合成CSVの先頭8行には申請A〜Hの受付を1行ずつ入れます。9行目はAの取消、10行目はBの取消です。全イベントは12月中に発生し、各取消は受付より後です。1申請に複数の履歴が存在するのがポイントです。

| 確認地点 | 合成データから導いた期待値 |
|---|---|
| [COPY INTO](https://docs.snowflake.com/en/sql-reference/sql/copy-into-table)直後 | 履歴10行、申請IDは8種類 |
| dbtで月末時点の最新状態を選択 | 8行。受付中6件、取消2件 |
| Semantic Viewで有効申請数を集計 | C〜Hの6件 |
| [Cortex Agentsの分析ツール](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-manage) | 対象月・取消除外を明示して6件と回答 |

変換の比較基準は、月末までの履歴から最新行を選び、その後で取消を除くSQLです。時刻列は日本時間に揃えたTIMESTAMP_NTZ、同時刻なら大きいイベント番号を優先する前提です。

```sql
WITH latest AS (
  SELECT application_id, status
  FROM lab_events
  WHERE event_at < '2027-01-01'::TIMESTAMP_NTZ
    AND accepted_at >= '2026-12-01'::TIMESTAMP_NTZ
    AND accepted_at < '2027-01-01'::TIMESTAMP_NTZ
  QUALIFY ROW_NUMBER() OVER (
    PARTITION BY application_id ORDER BY event_at DESC, event_no DESC
  ) = 1
)
SELECT COUNT(*) FROM latest WHERE status = 'OPEN';
```

各履歴行に最初の受付時刻を保持します。試しに最新行の選択前にOPENへ絞ると、取消の履歴が消え、AとBも集計されるため期待値は8件に変わります。この誤りをテストで検知できるかが最初の確認項目です。

## 同じ質問を、データ更新の前後で試す

最後の取消だけ到着を遅らせます。9行到着時点の暫定値は7件、10行が揃ってから再集計した値は6件です。データの到着時刻、変換完了時刻、指標の照合時刻、回答時刻を残せば、7件と返ったときにどこまで更新されていたかが分かります。

本番候補にする条件は、集計値の一致に加え、未確定期間を明示できることと、許可された範囲外のデータが回答に出ないことです。権限検証はPoC 13と連携します。[エージェントの準備](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-get-started)と利用条件を確認後、専用環境で取り込み・変換・推論の費用を分けて記録します。ここまでの数値は全て期待値で、実機は未検証です。

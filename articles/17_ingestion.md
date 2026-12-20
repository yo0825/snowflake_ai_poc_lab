# Snowflakeへの取り込みで更新が巻き戻る？ OpenflowとSnowpipeで確認する順序と削除

同じ注文の金額を100円から130円に訂正した。分析画面にはいったん130円と出たのに、翌朝には100円に戻っていた。こんな架空の障害を使い、取り込みの責任範囲を考えます。

## どこで最新の状態を決めるか

CDCは変更を捉える手法です。[Openflow Connector for PostgreSQL](https://docs.snowflake.com/en/user-guide/data-integration/openflow/connectors/postgres/about) は複製キーをもとに変更を反映し、変更履歴も保持します。一方、[ファイル版のSnowpipe](https://docs.snowflake.com/en/user-guide/data-load-snowpipe-intro) はステージに置いた順でのロードを保証していません。後者で変更イベントを運ぶなら、送信側が発行する順序と削除の表現を、ファイル仕様に含めます。

## 逆順に届けて、削除した注文が復活しないか見る

合成データは注文Aの初版100円と訂正版130円、注文Bの初版70円と削除の計4イベントです。PostgreSQL側は業務順に操作します。ファイル側では訂正・削除を先に届け、初版を遅らせ、さらにAの訂正版を別ファイルでもう一度届けます。両経路で比較するのは最後に有効な注文と金額です。

次のSQLはファイル側の再現用です。revは注文内で単調増加し、同じ版の再送は同一内容とします。

```sql
WITH events AS (
  SELECT column1 AS id, column2 AS rev, column3 AS op, column4 AS yen
  FROM VALUES ('A',2,'U',130),('B',2,'D',NULL),('A',1,'I',100),
              ('B',1,'I',70),('A',2,'U',130)
), latest AS (
  SELECT * FROM events
  QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY rev DESC) = 1
)
SELECT id, yen FROM latest WHERE op <> 'D';
```

期待値はAの130円だけです。削除行を先に除くと、Bの初版も残り、合計が200円になります。同じ版に異なる金額が届いた場合はこのSQLの前提が崩れるため、競合を別途検出して保留にします。

## 選定の前に測ること

DBの変更履歴まで必要なら、接続・複製権限を確保できるかを最初に確認します。ファイル契約がすでにある場合は、再送時の復元処理も含めて工数を見積もります。両者で欠落件数、確定までの時間、再処理費用を記録します。Openflowの稼働費、ファイル生成・保管、Snowpipeと下流SQLの費用も分けます。

検証前の設計です。SQLは入力を内包し、永続オブジェクトを作成しません。コネクタやパイプの構築は含みません。承認済み環境で利用条件を確認し、既設経路がなければ経路比較は保留します。

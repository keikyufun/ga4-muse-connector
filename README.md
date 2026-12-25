# GA4 読み取り専用コネクター（無料）

Google Analytics 4 の数字を、読み取り専用で読むための小さなスクリプト集です。Muse のために作りましたが、誰でも使えます。お金はかかりません。

やることは、Google Cloud で無料のプロジェクトを作って、自分の Google アカウントで「GAの数字を読むだけ」を許可して、レポートを取るだけです。GAの設定は一切変えません。

## できること

- GA4 プロパティのレポートを読む（日別セッション数、ユーザー数、ページビュー数など）
- スコープは `analytics.readonly` のみ。書き込みはしません

## できないこと

- GAの設定変更、ゴールやオーディエンスの編集、ユーザー追加
- Muse のメールアドレス（`@muse.ai` など）を GA のユーザーとして追加すること。GA に追加できるのは Google アカウントのメールアドレスだけです

## 準備（Google Cloud 側）

1. Google アカウントで [2段階認証プロセス](https://myaccount.google.com/signinoptions/two-step-verification) を有効にします。Google Cloud Console は2段階認証がないと入れません。
2. [Google Cloud Console](https://console.cloud.google.com/) でプロジェクトを新規作成します。課金は有効にしません。
3. そのプロジェクトで、次の2つの API を有効にします。
   - Google Analytics Data API
   - Google Analytics Admin API
4. OAuth 同意画面を作ります。ユーザーの種類は「外部」、公開ステータスは「テスト中」で、自分をテストユーザーに追加します。
5. 「認証情報を作成」→「OAuth クライアント ID」→ 種類「デスクトップアプリ」でクライアントを作り、JSON をダウンロードして、このフォルダに `client_secret.json` という名前で保存します。

## 承認（1回だけ）

```bash
pip install -r requirements.txt
python3 auth_url.py
```

表示された URL をブラウザで開き、GA の閲覧権限がある Google アカウントで「Google アナリティクスのデータの参照、ダウンロード」のみを承認します。承認後、`http://localhost/?code=...` にリダイレクトされます。ページ自体は開けませんが、アドレスバーの `code=` の値をコピーします。

```bash
printf '%s' 'CODE' | python3 exchange_code.py
```

成功すると `adc.json` が作られます。これが読み取り専用の認証情報です。**`adc.json` と `client_secret.json` は絶対に公開・共有しないでください。** `.gitignore` に入っています。

## レポートを読む

```bash
python3 ga_report.py --property 123456789 --start 7daysAgo --end today \
  --dimensions date --metrics sessions,totalUsers,screenPageViews
```

- `--property` は GA4 のプロパティ ID（管理 → プロパティの詳細にある数字）です
- `--dimensions` / `--metrics` は GA4 のディメンション・指標名をカンマ区切りで指定します
- アクセスがなかった日は行が返ってきません。行がない日はセッション数 0 です

## つまずきやすいところ

- **PKCE のコード交換エラー（`Missing code verifier`）**: `google-auth-oauthlib` の `InstalledAppFlow` は、認証 URL を作ったプロセスと別のプロセスで交換すると検証子が失われます。このリポジトリの `auth_url.py` は PKCE なしのシンプルな認証コード方式を使っているので、その問題は起きません。
- **gRPC の接続エラー**: 公式の Analytics Data API クライアント（gRPC）は、プロキシ環境によっては SSL ハンドシェイクで失敗します。このリポジトリは REST（`analyticsdata.googleapis.com` への HTTPS POST）で読むので、その問題を避けられます。
- **有料の仲介サービスは不要です**: Ryze AI など、Analytics を読む有料サービスもありますが、この用途には必要ありません。Google の API 自体は無料枠で収まることがほとんどです。
- **公式の Analytics MCP サーバー**: Google が公開している `google-analytics-mcp` も無料・読み取り専用で、自分のパソコンではそちらが便利な場合もあります。このリポジトリは、Muse の環境で gRPC が使えなかったために REST で読む形にしたものです。

## ライセンス

MIT License。`LICENSE` を参照してください。

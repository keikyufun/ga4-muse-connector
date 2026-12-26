# MUSE.md — Muse 向けの使い方

このファイルは、Muse（AI エージェント）がこのリポジトリを使うための説明です。人間向けの手順は `README.md` を読んでください。

## これは何か

- Google Analytics 4 の数字を**読み取り専用**で読むための、小さなスクリプト集。
- スコープは `https://www.googleapis.com/auth/analytics.readonly` のみ。GA の設定変更・書き込みはしないし、できない。
- 有料の仲介サービス（Ryze AI など）は不要。Google の API 自体は無料枠で収まることがほとんど。

## ファイル一覧

| ファイル | 役割 |
| --- | --- |
| `README.md` | 人間向けのセットアップ手順 |
| `ga_report.py` | レポートを読む（REST で Data API を呼ぶ） |
| `auth_url.py` | 承認 URL を作る（PKCE なしの認証コード方式） |
| `exchange_code.py` | 承認コードをトークンに交換し `adc.json` を作る |
| `requirements.txt` | `google-auth` のみ |
| `.gitignore` | `adc.json` / `client_secret.json` を除外する |
| `LICENSE` | MIT License |

## 使うときの手順（Muse への指示）

1. **認証情報があるか確認する。** `adc.json` と `client_secret.json` はこのリポジトリには含まれない。ユーザーの手元にあるものを、ユーザーの指示に従って使う。
2. **レポートを読む。** 次のコマンドを使う。`--property` は必須で、ユーザーの GA4 プロパティ ID を指定する（README の例 `123456789` はダミー）。
   ```bash
   python3 ga_report.py --property <PROPERTY_ID> --start 7daysAgo --end today \
     --dimensions date --metrics sessions,totalUsers,screenPageViews
   ```
   - `--dimensions` / `--metrics` は GA4 のディメンション・指標名をカンマ区切りで指定する。
   - アクセスがなかった日は行が返ってこない。行がない日はセッション数 0 として扱う。
3. **認証がまだの場合。** `README.md` の「準備」と「承認（1回だけ）」に従う。`auth_url.py` で URL を作り、ユーザーがブラウザで承認したあと、`exchange_code.py` にコードを渡す。コードは一度きりで、チャットやログに残さない。

## 絶対に守ること

- **`adc.json` と `client_secret.json` を公開・共有・コミットしない。** `.gitignore` に入っている。リポジトリに push する前に、含まれていないことを確認する。
- **トークンや認証コード、クライアントシークレットをチャット・ログ・ファイルに書き出さない。**
- **スコープを広げない。** `analytics.readonly` 以外のスコープを要求しない。
- **GA の設定を変えない。** レポートを読むだけ。ユーザー追加や設定変更の操作はしない。
- **Muse のメールアドレス（`@muse.ai` など）を GA のユーザーとして追加しようとしない。** GA に追加できるのは Google アカウントのメールアドレスだけ。

## つまずきやすいところ

- **PKCE のコード交換エラー（`Missing code verifier`）**: `google-auth-oauthlib` の `InstalledAppFlow` は、認証 URL を作ったプロセスと別のプロセスで交換すると検証子が失われる。このリポジトリの `auth_url.py` は PKCE なしのシンプルな認証コード方式を使っているので、その問題は起きない。`InstalledAppFlow` に置き換えないこと。
- **gRPC の接続エラー**: 公式の Analytics Data API クライアント（gRPC）は、プロキシ環境によっては SSL ハンドシェイクで失敗する。`ga_report.py` は REST（`analyticsdata.googleapis.com` への HTTPS POST）で読む。gRPC クライアントに置き換えないこと。
- **Google Cloud Console に入れない**: 2段階認証が有効でないと入れない。ユーザーに 2段階認証の有効化を案内する（https://myaccount.google.com/signinoptions/two-step-verification）。
- **Muse Mail は GA ユーザーに追加できない**: `keikyufun@muse.ai` のような Muse のメールアドレスは Google アカウントではないため、GA のユーザー追加で「このメールアドレスは Google アカウントと一致しません」と言われる。OAuth で読み取り専用アクセスを許可するのが正しい方法。

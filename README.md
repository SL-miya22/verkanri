# PC GEAR STORE

Python / Flask / SQLite で作成したPC・周辺機器の学習用ECサイトです。

## 起動方法（Windows）
1. Python 3.10以上をインストール
2. このフォルダでターミナルを開く
3. `py -m venv .venv`
4. `.venv\Scripts\activate`
5. `pip install -r requirements.txt`
6. `py app.py`
7. ブラウザで http://127.0.0.1:5000 を開く

初回起動時にSQLiteデータベースとサンプル商品10件が自動作成されます。

## 管理者アカウント
初期設定では `admin@example.com` で会員登録したユーザーが管理者になります。
登録前に `ADMIN_EMAIL` 環境変数を設定すると、管理者メールアドレスを変更できます。
例（PowerShell）: `$env:ADMIN_EMAIL="自分のメールアドレス"`

## 主な機能
- 商品一覧・カテゴリ絞り込み・キーワード検索
- 商品詳細
- カート追加・数量変更
- 会員登録・ログイン（パスワードハッシュ化）
- 注文確定・在庫更新・注文履歴
- 管理者の商品登録・削除・注文確認

## 注意
これは学習・提出用のデモです。実際の決済、配送、メール送信、CSRF対策、本番用の秘密鍵・HTTPS設定は含みません。
公開運用する場合は、セキュリティ対策と決済サービスの導入が必要です。

## GitHub：コミット10回の例
各段階で変更を保存して、以下の順番でコミットしてください。
1. `chore: initialize Flask project`
2. `feat: add SQLite database and sample products`
3. `feat: build product listing page`
4. `feat: add product search and category filter`
5. `feat: add product detail page`
6. `feat: implement shopping cart`
7. `feat: add user registration and login`
8. `feat: add checkout and order history`
9. `feat: add admin product management`
10. `style: polish responsive storefront`

## Gitタグ10個
タグは各マイルストーンのコミットに付けます。タグ名は例として以下を使用します。
`v0.1`, `v0.2`, `v0.3`, `v0.4`, `v0.5`, `v0.6`, `v0.7`, `v0.8`, `v0.9`, `v1.0`

タグ作成例：
`git tag -a v1.0 -m "EC site version 1.0"`
`git push origin v1.0`

※この完成版ZIPには10回分の履歴やタグそのものは含まれません。GitHub上で段階的にコミット・タグを作成してください。

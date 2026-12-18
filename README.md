# funcra.github.io（www.funcra.app）

Funcra の公式サイトです。App Store で公開中のアプリを紹介するページで、日本語を主とし、英語にも切り替えられます（ヘッダーの「EN」または `?lang=en`）。

## 構成

- `index.html`：トップページ（アプリ紹介カード・大切にしていること・私たちの想いへの案内）
- `about.html`：私たちの想い（アプリが生まれるまで・よくある質問・Funcraについて）
- `<アプリ>/index.html`：各アプリの紹介ページ
- `<アプリ>/support.html`、`<アプリ>/privacy.html`：App Store に登録しているサポートページとプライバシーポリシー
- `assets/apps/<アプリ>/`：アイコン（256px の PNG）とスクリーンショット（iPhone 6.9インチ用を高さ1000pxの JPEG に縮小）
- `styles.css`、`script.js`：全ページ共通。`data-l="ja"` / `data-l="en"` の要素を、選んだ言語に応じて表示します
- `tools/build.py`：共通の head（canonical・OGP・Twitterカードを含む）・ヘッダー・フッターを全ページに書き込み、更新日つきの `sitemap.xml` を作ります。`<!-- @head -->` などの目印の間はスクリプトが生成するため、直接編集しないでください
- `tools/structured_data.py`：トップ・私たちの想い・各アプリのページに構造化データ（JSON-LD）を書き込みます
- `tools/icons.swift`：`favicon.svg` と同じマークで `apple-touch-icon.png`・`icon-192.png`・`favicon.ico` を作ります（`swift tools/icons.swift`）。使い方は `logo-guidelines.md`
- `tools/og/make.sh`：SNS などで共有したときに表示される画像（1200×630px の `og.png`）を作ります
- `llms.txt`：AI 向けのサイトの概要

## 新しいアプリを公開したとき

1. `assets/apps/<slug>/` に `icon.png` とスクリーンショットを置く（例：`sips -s format jpeg -s formatOptions 80 -Z 1000 in.png --out out.jpg`）
2. `wayleaf/index.html` を `<slug>/index.html` にコピーし、内容・App Store のリンク・`apple-itunes-app` をそのアプリに合わせて書き換える
3. `index.html` の `#apps` にアプリ紹介カードを追加する
4. `tools/build.py` の `APPS` にアプリを追加し、`HIDDEN_DIRS` から外す（未公開アプリのページは noindex で、サイトマップにも載せません）
5. `tools/structured_data.py` にアプリの情報を、`tools/og/make.sh` に共有画像の行を、`llms.txt` にアプリの紹介を追加し、`python3 tools/structured_data.py` と `sh tools/og/make.sh` を実行する
6. `python3 tools/build.py` を実行し、ブラウザで確認してから main にプッシュする（GitHub Pages で自動的に公開されます）

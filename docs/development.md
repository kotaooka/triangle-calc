# 開発者向け情報（triangle-calc）

利用者向けの説明は [README.md](../README.md) にあります。

## ファイル構成

```
index.html             画面（スタイルを含む）
en/index.html          英語版の画面。tools/make-en.js が index.html と i18n/en.json から作る（手で直さない）
i18n/en.json           英語の訳（日本語の文 → 英語の文の辞書）
js/i18n.js             画面の文を <html lang> に合わせて訳す I18N.t()。{0} などに値を差し込む
js/i18n-en.js          英語の辞書（window.I18N_EN）。tools/make-en.js が作る（手で直さない）
js/geometry.js         三角形の計算（一般三角形・直角三角形・テーパー・座標、角度の読み取りと度分秒）。Node でも読み込み可
js/app.js              画面処理（作図、ドラッグ、結果の表示、テーマ、入力の保存、Service Worker の登録）
sw.js                  オフライン用のキャッシュ処理（Service Worker）
manifest.webmanifest   アプリとして追加するための設定
en/manifest.webmanifest 英語版をアプリとして追加するための設定。tools/make-en.js が manifest.webmanifest と i18n/en.json から作る（手で直さない）
icons/                 アプリアイコン（tools/make_icons.py で作る）
docs/screenshots/      README 用のスクリーンショット（tools/screenshots.py で撮る）
og.png / og-en.png     SNS 共有用の画像（tools/make_og.py で作る。英語は --en）
README.en.md           英語の README
tools/make-en.js       英語版を作る。tools/i18n-scan.js は JS の文字列を調べる
tools/check-en.js      英語版の画面の確認（Playwright）
tools/check-cls.js     開いた直後の画面のずれ（CLS）の確認（Playwright）
tests/test.js          検算テスト
.github/workflows/     push 時の自動テスト
docs/development.md    この文書
```

## 更新して公開するとき

- GitHub Pages は main ブランチのルートを公開しています
- 公開しているファイルを変えたら `sw.js` の `VERSION` を上げる。新しいファイルは `ASSETS` に足す

## 英語版

- 英語版は `en/`（https://kotaooka.github.io/triangle-calc/en/）。ブラウザの言語で自動に切り替えず、ヘッダーの言語のリンクで行き来する。入力の保存のキーは日本語版と共通
- 画面の文を変えたら、`i18n/en.json` に訳を足して `node tools/make-en.js` を実行する。訳が無い文があると、一覧を出して終了コード 1 で止まる
- `manifest.webmanifest` の name・short_name・description を変えたときも `node tools/make-en.js` を実行する。英語版の `en/manifest.webmanifest`（`lang` は `en`、`id`・`start_url`・`scope` は `./`、アイコンは `../icons/…`）を作り直し、英語版の `<link rel="manifest">` はそれを指す
- `js/` の画面の文は `t('日本語の文')` で囲む。値は `t('辺{0}', x)` のように `{0}` で差し込む（テンプレート文字列に日本語を直接書かない）。`js/geometry.js` のエラーの文は `tr()` で囲む（Node のテストでは日本語のまま）
- 英語は数値と単位の間を空け、生成のときに改行しない空白（U+00A0）に置き換える
- `node tests/test.js` が、訳の漏れ・使っていない訳・生成したファイルの食い違い・英語版に残った日本語・`{0}` の不一致・title の長さを確かめる
- 画面の動作は `node tools/check-en.js`（Playwright）で確かめる。日本語版と英語版に同じ入力（解が 2 つ・不正な入力・度分秒の書き方を含む 10 例 × タブ 3 つ）を入れて数値が一致すること、解・点の数の切り替え・ボタン・ドラッグ・桁数・表示切替のあとで英語版に日本語が残らないこと、言語のリンク

## 開いた直後の画面のずれ（CLS）

- 「一般三角形」の結果の表（`#g-res`）は、例の入力（b=120、c=85、A=35°、桁数 4）での中身を index.html に書いてあり、スクリプトが同じ形で置き換える。例の入力・桁数の既定・表の行や文言を変えたら index.html の中身も合わせる（英語は `i18n/en.json` に訳を足す）
- 図の入れ物（`.figure`）は、中身が空のあいだ図と同じ比（560 : 320、高さは 360px まで）の場所を取っておく（index.html の CSS）。図の大きさ（js/app.js の `svgOpen` に渡す 560・320）を変えたら、この比も合わせる
- `node tools/check-cls.js`（Playwright）で、スクリプトを 400 ms 遅らせて配り、日英 × 390・1280px の CLS が 0.02 以下であることと、HTML に書いた中身がスクリプトの結果と同じであることを確かめる

## テスト

```
node tests/test.js    # 不一致があれば終了コード 1
```

## 実装のメモ

- **一般三角形**（`solveTriangle`）：辺 `s[i]` と、その向かいの角 `g[i]`（度）。未知は null。戻り値は解の配列（0〜2 個）か `{ error }`。3 辺から角を出すときは acos の引数を [−1, 1] に収めてから計算します
- **2 辺と挟まない角**：sin が 1 との差 1e-12 以内なら直角の 1 解として扱います
- **作図**：一般三角形は B を原点、C を +X 方向に置きます。`frame` が図全体を余白つきで 560×320 に収め、逆変換（`inv`）も返します
- **ドラッグ**：つまみ（`.hd`）の pointerdown で拡大率を固定（`frozen`）し、指を離すまで図が動かないようにします。ポインタの位置は SVG の `getScreenCTM` で図の座標に直し、`inv` で長さの座標に戻します。値の刻みは図の大きさの 1/300 以下で最大の 10 のべき（`stepOf`）
- **入力の保存**：localStorage のキー `sankaku-inputs`（入力欄・点の数・表示桁）と `sankaku-tab`。読み書きはすべて try/catch で囲み、保存できない環境でも動きます
- **テーマ**：QC Workbench の全ツールで共通のキー `qc-workbench-theme`

## ツールの使い方

### `tools/screenshots.py`

- README 用のスクリーンショットを撮り直す（docs/screenshots/ に保存）

```
pip install playwright pillow && python -m playwright install chromium
npm pack @fontsource/biz-udpgothic @fontsource/ibm-plex-mono  → 展開したフォルダを FONT_DIR に置く
python tools/screenshots.py [FONT_DIR]    # 英語版の en-*.png も撮る
```

- Python は 3.11 以上
- スクリプトが一時的な HTTP サーバーを自分で立ててページを開く（`http.server` を別に起動しなくてよい）
- 画面と同じ字体（BIZ UDPGothic・IBM Plex Mono）で撮るため、Google Fonts への要求を FONT_DIR のフォントで返す
- og.png はこのスクリプトでは作らない（下の `tools/make_og.py`）

### `tools/make_og.py`

- SNS 共有用の og.png（1200×630、地の色 #1d5c96）をリポジトリのルートに作る。左にツール名・説明・規格や手法の札、右にツールの中身が分かる図を描く（画面のスクリーンショットは使わない）
- ツール名・説明・札を変えたら作り直す。変えるのはファイルの上の「ツールごとに変えるところ」だけ

```
python tools/make_og.py [TTF のフォルダ]
python tools/make_og.py --en [TTF のフォルダ]    # og-en.png
```

- 字体は BIZ UDPゴシックの TTF（`BIZUDPGothic-Regular.ttf`・`BIZUDPGothic-Bold.ttf`、Google Fonts の `ofl/bizudpgothic`）。置いたフォルダを引数で指定する。Windows に入っていれば指定は要らない

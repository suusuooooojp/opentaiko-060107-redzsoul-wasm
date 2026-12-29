# Prebuilt WebAssembly Bundle (`docs/`)

このディレクトリには、**CP13 (`afb2f7f`)** でヘッドレスChrome検証済みの **OpenTaiko 0.6.0.107 + RedzSoul スキン** WebAssembly ビルド済み成果物（`index.html`, `main.js`, `style.css`, `webaudio-bridge.js`, `_framework/` のアクティブな 231 ファイル / 61.51 MB）を格納しています。

> **注意**: RedzSoul スキン・楽曲アセット（`assets/`、約 178.84 MB / 1,975 ファイル）は外部リポジトリ由来のため、このディレクトリには同梱していません。

## ローカルで起動する手順

1. リポジトリ直下でアセットを準備します：
   ```bash
   ./scripts/prepare-assets.sh --profile play
   cp -a dist/wwwroot/assets docs/assets
   ```
2. `docs/` を HTTP サーバーで配信します（例）：
   ```bash
   python3 -m http.server 8080 -d docs
   ```
3. ブラウザで `http://localhost:8080/` を開いてください。
   - 操作例：`KeyF`（決定/ドン）、`ArrowLeft` + `Enter`（プレイヤー選択）、`KeyK` / `KeyD`（移動/カッ）、`KeyF` / `KeyJ`（ドン）、`Shift+F1`（設定画面）

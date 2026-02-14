# 🐍 Python Background Remover

U²Net の ONNX モデルを使って静止画の背景を透過 PNG に変換する Python 向けツール群です。単一ファイルの CLI と、フォルダ内の画像をまとめて変換するバッチスクリプトを同梱しています。

## 主な特徴

- **ローカル推論のみ**: ONNX Runtime で CPU/GPU を自動判定せず、既定では CPU 実行
- **OpenCV ベースの前処理**: 320×320 へリサイズし RGB 正規化後に U²Net へ入力
- **フリンジ除去**: マスクを収縮（Erosion）させ、エッジの白いノイズを自動低減
- **透過 PNG で保存**: 元ファイル名に `_no_bg` を付与して 32bit PNG を出力
- **フォルダ一括処理**: `r.py` でディレクトリ内の画像を再帰なしで一括処理

## 動作環境

- Python 3.10 以上を想定（3.8 以降で動作確認済み）
- `pip` または互換パッケージマネージャー
- 約 200MB の空き容量（U²Net モデル + 依存パッケージ）

## セットアップ

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### モデルについて

リポジトリ直下に `u2net.onnx` を配置しています。別モデルを使用したい場合は `-m/--model` オプションでパスを渡すか、同名ファイルを置き換えてください。ファイルサイズが大きいため、Git 管理には含めない運用を推奨します。

## 使い方

### 基本的な使用例

```bash
# 必要なライブラリをインストール（まだの場合）
pip install -r requirements.txt

# 単一画像の処理
python background_remover.py products/sample0.png -o sample0_no_bg.png

# 複数一括実行
# productsフォルダ内のすべての画像を処理
python r.py products

# 出力先を指定
python r.py products -o processed_images

# カスタムモデルを使用
python r.py products -m custom_model.onnx
```

### 単体画像の背景除去

```bash
python background_remover.py input.jpg
```

オプション:

- `-o, --output`: 出力先パスを明示的に指定（未指定の場合は `input_no_bg.png` が同じディレクトリに生成されます）
- `-m, --model`: 使用する ONNX モデルパス（既定: `u2net.onnx`）

処理の流れ:

1. OpenCV で画像を読み込み 320×320 にリサイズ
2. RGB 正規化後、NCHW へ並び替えて U²Net へ入力
3. 推論結果を 0.5 で二値化し、元画像サイズにリサイズ
4. マスクを収縮させ、エッジのノイズを除去（9x9カーネルで約4px縮小）
5. マスクをアルファチャンネルとして結合した PNG を保存

### フォルダ内の画像をまとめて処理 (r.py)

```bash
python r.py path/to/images \
  -o path/to/output_dir \
  -m path/to/custom_model.onnx
```

- 入力ディレクトリ直下のファイルのみを対象（再帰処理なし）
- `-o` を省略すると `input_dir_no_bg/` が兄弟ディレクトリとして自動生成
- 失敗したファイルはリスト化され、処理統計が標準出力に表示されます

### アイコン作成 (c.py)

指定した画像を `.ico` (Windows用アイコン) と `.icns` (Mac用アイコン) 形式に変換・保存します。

```bash
# 画像を指定して変換
python c.py input.png

# 引数なしの場合（カレントディレクトリの c.png 等を自動検索して変換）
python c.py
```

- 生成されるファイル: `<元のファイル名>.ico`, `<元のファイル名>.icns`
- 対応フォーマット: `.png`, `.jpg` など PIL が読み込める形式

### 簡易テスト

`test_remover.py` を使うと最小限の E2E テストができます。

```bash
python test_remover.py
```

- `test_image.jpg` をリポジトリ直下に用意してから実行してください
- 成功すると `_no_bg.png` が生成され、終了コード 0 を返します

### 画像リサイズ (resize.py)

指定した幅と高さに画像をリサイズします（アスペクト比は無視され、指定サイズに変形されます）。

```bash
# 基本的な使い方
python resize.py <入力画像パス> <出力画像パス> <幅(px)> <高さ(px)>

# 具体例: input.jpg を 800x600 にリサイズして output.jpg に保存
python resize.py input.jpg output.jpg 800 600
```

## プロジェクト構成

```
background_remover.py  # 単体画像用 CLI + BackgroundRemover クラス
r.py                   # ディレクトリ一括処理用 CLI (旧 batch_remover.py)
c.py                   # アイコン作成用スクリプト (.ico, .icns)
resize.py              # アスペクト比無視で指定サイズへリサイズ
requirements.txt       # 推論・画像処理に必要な依存関係
products/              # (任意) 処理前サンプル
products_no_bg/        # (任意) 処理済み出力の例
test_remover.py        # 簡易テストスクリプト
u2net.onnx             # U²Net モデル (Git 管理対象から除外推奨)
```

## よくある質問 / トラブルシューティング

- **ImportError: onnxruntime が見つからない** → `pip install -r requirements.txt` の実行を再確認してください。
- **モデルの読み込みに失敗する** → パスの誤りや破損が考えられます。`--model` オプションで明示し、`onnxruntime.InferenceSession` がサポートする環境か確認してください。
- **エッジが削れすぎる/残る** → `BackgroundRemover.postprocess_mask` 内の `kernel` サイズを変更してください。（例: `(9, 9)` は約4px縮小、`(5, 5)` は約2px縮小）
- **背景が完全に抜けない** → 0.5 閾値の固定実装です。微調整したい場合は `BackgroundRemover.postprocess_mask` 内の閾値 (`> 0.5`) を編集し、再実行してください。
- **大量のファイルを処理したい** → `batch_remover.py` はフォルダ直下のみ対応です。サブディレクトリも含めたい場合は `Path.rglob` を使うなどの改変を行ってください。

## ライセンスと謝辞

- ライセンス: MIT（必要に応じてプロジェクトに合わせて更新してください）
- モデル: [U²Net (Qin et al.)](https://github.com/xuebinqin/U-2-Net)
- 推論エンジン: [ONNX Runtime](https://onnxruntime.ai/)
- 画像処理: [OpenCV](https://opencv.org/), [Pillow](https://python-pillow.org/)

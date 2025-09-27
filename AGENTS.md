# Agent Notes

このリポジトリで自動化エージェントが作業する際の要点をまとめています。README とソースを合わせて参照してください。

## コアスクリプト
- `background_remover.py`
  - `BackgroundRemover` クラスが単体画像処理の中核
  - OpenCV で 320×320 にリサイズし、RGB 正規化 → NCHW 変換して U²Net を実行
  - `postprocess_mask` の閾値 (0.5) と二値化ロジックを調整するとマスク品質を変更可能
- `batch_remover.py`
  - フォルダ直下の画像を列挙して `BackgroundRemover.remove_background` を呼び出し
  - デフォルト出力は `input_dir_no_bg/`。サブディレクトリ走査は未実装
- `test_remover.py`
  - リポジトリ直下の `test_image.jpg` を前提にした簡易 E2E テスト

## 依存関係
`requirements.txt` で管理 (onnxruntime, opencv-python, Pillow, numpy)。`pip install -r requirements.txt` が基本。GPU Provider などの高度設定は行っていない。

## モデル運用
- 既定モデルはルートに置いた `u2net.onnx`
- 大容量のため Git 追跡から外す想定。別モデルを扱う際は CLI の `-m/--model` オプションを利用
- `BackgroundRemover` は `onnxruntime.InferenceSession` を即時生成する構造なので、遅延読み込みに変更する際はエラーハンドリングにも注意

## 代表的なタスク
- 閾値や後処理の調整 → `postprocess_mask`
- 画像フォーマット追加 → `get_image_files` の拡張子セットを更新
- サブディレクトリ対応 → `Path.iterdir()` を `rglob` などに置き換え
- バッチ処理の並列化 → `concurrent.futures` 等で `BackgroundRemover` を共有する実装を検討

## 品質チェック
- 単体での動作確認は手元の画像 + `background_remover.py`
- まとめての検証は `batch_remover.py` を用いる
- 自動テストは `test_remover.py` の実行で簡単な E2E のみ（テスト画像は手動配置）

## 注意点
- OpenCV (`cv2`) は BGR を前提にしているため、RGB/BGR の変換忘れに注意
- 出力は `cv2.imwrite` で PNG 固定。別フォーマットが必要なら `Pillow` で保存し直すなどの改修が必要
- モデル読み込みに失敗すると即例外を送出するため、CLI 側で適切なメッセージを表示するように維持

## 参考リンク
- U²Net: https://github.com/xuebinqin/U-2-Net
- ONNX Runtime docs: https://onnxruntime.ai/docs/
- OpenCV Python docs: https://docs.opencv.org/

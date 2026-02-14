#!/usr/bin/env python3
"""
U2Net背景除去ツールのテストスクリプト
"""

import os
import sys

from background_remover import BackgroundRemover


def test_background_removal():
    """背景除去のテストを実行"""
    
    # テスト用の画像パス（実際の画像に置き換えてください）
    test_image = "Gemini_Generated_Image_8kn3zx8kn3zx8kn3.png"
    
    # 画像ファイルの存在確認
    if not os.path.exists(test_image):
        print(f"テスト画像が見つかりません: {test_image}")
        print("テスト用の画像ファイルを配置してから再実行してください。")
        return False
    
    # モデルファイルの存在確認
    model_path = "u2net.onnx"
    if not os.path.exists(model_path):
        print(f"モデルファイルが見つかりません: {model_path}")
        return False
    
    try:
        print("背景除去テストを開始します...")
        
        # 背景除去器を初期化
        remover = BackgroundRemover(model_path)
        
        # 背景除去を実行
        output_path = remover.remove_background(test_image)
        
        print(f"テストが完了しました！")
        print(f"出力ファイル: {output_path}")
        
        return True
        
    except Exception as e:
        print(f"テスト中にエラーが発生しました: {e}")
        return False

if __name__ == "__main__":
    print("U2Net背景除去ツール - テストスクリプト")
    print("=" * 50)
    
    success = test_background_removal()
    
    if success:
        print("\n✅ テストが正常に完了しました！")
    else:
        print("\n❌ テストが失敗しました。")
        sys.exit(1)

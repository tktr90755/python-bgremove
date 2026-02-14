#!/usr/bin/env python3
"""
U2Netを使用したバッチ背景除去ツール
指定されたフォルダ内のすべての画像の背景を一括で除去します。
"""

import argparse
import os
import sys
from pathlib import Path

from background_remover import BackgroundRemover


def get_image_files(input_dir):
    """
    指定されたディレクトリから画像ファイルのリストを取得
    
    Args:
        input_dir (str): 入力ディレクトリのパス
        
    Returns:
        list: 画像ファイルのパスのリスト
    """
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.webp'}
    image_files = []
    
    input_path = Path(input_dir)
    
    if not input_path.exists():
        raise FileNotFoundError(f"入力ディレクトリが見つかりません: {input_dir}")
    
    for file_path in input_path.iterdir():
        if file_path.is_file() and file_path.suffix.lower() in image_extensions:
            image_files.append(str(file_path))
    
    return sorted(image_files)

def create_output_dir(input_dir, output_dir=None):
    """
    出力ディレクトリを作成
    
    Args:
        input_dir (str): 入力ディレクトリのパス
        output_dir (str): 出力ディレクトリのパス（Noneの場合は自動生成）
        
    Returns:
        str: 出力ディレクトリのパス
    """
    if output_dir is None:
        input_path = Path(input_dir)
        output_dir = input_path.parent / f"{input_path.name}_no_bg"
    
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    return str(output_path)

def batch_remove_background(input_dir, output_dir=None, model_path="u2net.onnx"):
    """
    バッチで背景除去を実行
    
    Args:
        input_dir (str): 入力ディレクトリのパス
        output_dir (str): 出力ディレクトリのパス（Noneの場合は自動生成）
        model_path (str): ONNXモデルファイルのパス
        
    Returns:
        dict: 処理結果の統計
    """
    # モデルファイルの存在確認
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"モデルファイルが見つかりません: {model_path}")
    
    # 画像ファイルを取得
    try:
        image_files = get_image_files(input_dir)
    except FileNotFoundError as e:
        print(f"エラー: {e}")
        return None
    
    if not image_files:
        print(f"入力ディレクトリに画像ファイルが見つかりません: {input_dir}")
        return None
    
    # 出力ディレクトリを作成
    output_dir = create_output_dir(input_dir, output_dir)
    
    print(f"入力ディレクトリ: {input_dir}")
    print(f"出力ディレクトリ: {output_dir}")
    print(f"処理対象ファイル数: {len(image_files)}")
    print("-" * 50)
    
    # 背景除去器を初期化
    try:
        remover = BackgroundRemover(model_path)
    except Exception as e:
        print(f"モデルの初期化に失敗しました: {e}")
        return None
    
    # 統計情報
    stats = {
        'total': len(image_files),
        'success': 0,
        'failed': 0,
        'failed_files': []
    }
    
    # 各画像を処理
    for i, image_path in enumerate(image_files, 1):
        try:
            # 出力ファイル名を生成
            input_path = Path(image_path)
            output_filename = f"{input_path.stem}_no_bg.png"
            output_path = os.path.join(output_dir, output_filename)
            
            print(f"[{i}/{len(image_files)}] 処理中: {input_path.name}")
            
            # 背景除去を実行
            remover.remove_background(image_path, output_path)
            
            stats['success'] += 1
            print(f"✅ 完了: {output_filename}")
            
        except Exception as e:
            stats['failed'] += 1
            stats['failed_files'].append(image_path)
            print(f"❌ 失敗: {input_path.name} - {e}")
        
        print()
    
    return stats

def main():
    parser = argparse.ArgumentParser(description="U2Netを使用したバッチ背景除去")
    parser.add_argument("input_dir", help="入力ディレクトリのパス")
    parser.add_argument("-o", "--output", help="出力ディレクトリのパス")
    parser.add_argument("-m", "--model", default="u2net.onnx", help="ONNXモデルファイルのパス")
    
    args = parser.parse_args()
    
    try:
        # バッチ処理を実行
        stats = batch_remove_background(args.input_dir, args.output, args.model)
        
        if stats is None:
            sys.exit(1)
        
        # 結果を表示
        print("=" * 50)
        print("処理結果:")
        print(f"総ファイル数: {stats['total']}")
        print(f"成功: {stats['success']}")
        print(f"失敗: {stats['failed']}")
        
        if stats['failed'] > 0:
            print("\n失敗したファイル:")
            for failed_file in stats['failed_files']:
                print(f"  - {failed_file}")
        
        if stats['success'] > 0:
            print(f"\n✅ バッチ処理が完了しました！")
            print(f"出力ディレクトリ: {create_output_dir(args.input_dir, args.output)}")
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
画像ファイルを .ico および .icns 形式のアイコンに変換するスクリプト
"""

import argparse
import os
import sys
from PIL import Image

def create_icons(input_path):
    """
    指定された画像から .ico と .icns ファイルを生成します。
    """
    if not os.path.exists(input_path):
        print(f"エラー: 入力ファイル '{input_path}' が見つかりません。")
        return False

    try:
        # 画像を開く
        img = Image.open(input_path)
        
        # ファイル名のベース部分を取得 (拡張子なし)
        base_name = os.path.splitext(input_path)[0]
        
        # .ico ファイルの作成
        ico_path = f"{base_name}.ico"
        # 一般的なアイコンサイズ
        icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
        img.save(ico_path, format='ICO', sizes=icon_sizes)
        print(f"✅ 作成完了: {ico_path}")
        
        # .icns ファイルの作成 (Mac用)
        # .icns は通常 16, 32, 64, 128, 256, 512, 1024 などのサイズを含みます
        icns_path = f"{base_name}.icns"
        
        # PillowでのICNS保存は一部の環境やバージョンで制限がある場合がありますが、
        # 一般的に標準的なサイズであれば保存可能です。
        # 大きいサイズも含めてリサイズして保存を試みます。
        img.save(icns_path, format='ICNS')
        print(f"✅ 作成完了: {icns_path}")
        
        return True

    except Exception as e:
        print(f"エラーが発生しました: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="画像を .ico と .icns 形式に変換するツール")
    parser.add_argument("input_file", nargs='?', help="入力画像のパス")
    
    args = parser.parse_args()
    
    input_file = args.input_file
    
    # 引数が指定されていない場合、カレントディレクトリの 'c.png' を探す
    # ユーザーが "c.pyという画像を..." と言及していたため、
    # もし 'c.py' という名前の画像ファイルがある場合や、
    # 単に 'c.png' の間違いであった可能性を考慮。
    if not input_file:
        potential_files = ['c.png', 'c.jpg', 'c.jpeg', 'logo.png', 'icon.png']
        for f in potential_files:
            if os.path.exists(f):
                input_file = f
                print(f"入力ファイルが指定されていないため、'{input_file}' を使用します。")
                break
    
    if not input_file:
        print("エラー: 入力ファイルが指定されておらず、デフォルトの画像ファイルも見つかりませんでした。")
        print("使用法: python c.py <画像ファイルパス>")
        sys.exit(1)
        
    create_icons(input_file)

if __name__ == "__main__":
    main()

import argparse
import os
from PIL import Image

def resize_image(input_path, output_path, width, height):
    """
    指定されたサイズに画像をリサイズし、保存します。
    """
    try:
        # 画像を開く
        with Image.open(input_path) as img:
            # 高品質なリサイズを行うためにLANCZOSフィルターを使用
            resized_img = img.resize((width, height), Image.Resampling.LANCZOS)
            
            # 画像を保存
            resized_img.save(output_path)
            print(f"成功: '{input_path}' を {width}x{height} にリサイズし、'{output_path}' に保存しました。")
            
    except FileNotFoundError:
        print(f"エラー: 入力ファイル '{input_path}' が見つかりませんでした。")
    except Exception as e:
        print(f"エラーが発生しました: {e}")

def main():
    parser = argparse.ArgumentParser(description="画像を任意のサイズにリサイズするスクリプト")
    
    parser.add_argument("input_file", help="入力画像のパス")
    parser.add_argument("output_file", help="出力画像のパス")
    parser.add_argument("width", type=int, help="リサイズ後の幅 (px)")
    parser.add_argument("height", type=int, help="リサイズ後の高さ (px)")

    args = parser.parse_args()

    if not os.path.exists(args.input_file):
        print(f"エラー: 入力ファイル '{args.input_file}' は存在しません。")
        return

    resize_image(args.input_file, args.output_file, args.width, args.height)

if __name__ == "__main__":
    main()

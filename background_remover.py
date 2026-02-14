import argparse
import os

import cv2
import numpy as np
import onnxruntime as ort
from PIL import Image


class BackgroundRemover:
    def __init__(self, model_path="u2net.onnx"):
        """
        U2Netモデルを使用した背景除去クラス
        
        Args:
            model_path (str): ONNXモデルファイルのパス
        """
        self.model_path = model_path
        self.session = None
        self.input_name = None
        self.output_name = None
        self.load_model()
    
    def load_model(self):
        """ONNXモデルを読み込む"""
        try:
            # ONNX Runtimeセッションを作成
            self.session = ort.InferenceSession(self.model_path)
            
            # 入力と出力の名前を取得
            self.input_name = self.session.get_inputs()[0].name
            self.output_name = self.session.get_outputs()[0].name
            
            print(f"モデルが正常に読み込まれました: {self.model_path}")
            print(f"入力名: {self.input_name}")
            print(f"出力名: {self.output_name}")
            
        except Exception as e:
            raise Exception(f"モデルの読み込みに失敗しました: {e}")
    
    def preprocess_image(self, image_path):
        """
        画像を前処理する（リサイズ、正規化）
        
        Args:
            image_path (str): 入力画像のパス
            
        Returns:
            tuple: (前処理済み画像, 元の画像サイズ)
        """
        # 画像を読み込み
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"画像を読み込めませんでした: {image_path}")
        
        # 元のサイズを保存
        original_size = image.shape[:2]
        
        # 320x320にリサイズ（U2Netの標準入力サイズ）
        resized_image = cv2.resize(image, (320, 320))
        
        # BGRからRGBに変換
        rgb_image = cv2.cvtColor(resized_image, cv2.COLOR_BGR2RGB)
        
        # 正規化（0-1の範囲に）
        normalized_image = rgb_image.astype(np.float32) / 255.0
        
        # NHWCからNCHWに変換 (1, 320, 320, 3) -> (1, 3, 320, 320)
        input_tensor = np.transpose(normalized_image, (2, 0, 1))  # (H, W, C) -> (C, H, W)
        input_tensor = np.expand_dims(input_tensor, axis=0)  # (C, H, W) -> (1, C, H, W)
        
        return input_tensor, original_size
    
    def predict_mask(self, input_tensor):
        """
        マスクを予測する
        
        Args:
            input_tensor: 前処理済みの入力テンソル
            
        Returns:
            numpy.ndarray: 予測されたマスク
        """
        try:
            # モデルで推論実行
            outputs = self.session.run([self.output_name], {self.input_name: input_tensor})
            mask = outputs[0]
            
            # マスクを0-1の範囲に正規化
            mask = (mask - mask.min()) / (mask.max() - mask.min())
            
            return mask[0, 0]  # バッチ次元とチャンネル次元を除去
            
        except Exception as e:
            raise Exception(f"予測に失敗しました: {e}")
    
    def postprocess_mask(self, mask, original_size):
        """
        マスクを後処理する（リサイズ、二値化）
        
        Args:
            mask (numpy.ndarray): 予測されたマスク
            original_size (tuple): 元の画像サイズ
            
        Returns:
            numpy.ndarray: 後処理済みマスク
        """
        # 元のサイズにリサイズ
        resized_mask = cv2.resize(mask, (original_size[1], original_size[0]))
        
        # 二値化（閾値0.5）
        binary_mask = (resized_mask > 0.5).astype(np.uint8) * 255
        
        # マスクの収縮処理（エッジの削除）
        # カーネルサイズ (9, 9) で 1回 収縮を行うことで、エッジの白いノイズを4px除去する
        kernel = np.ones((9, 9), np.uint8)
        eroded_mask = cv2.erode(binary_mask, kernel, iterations=1)
        
        return eroded_mask
    
    def remove_background(self, image_path, output_path=None):
        """
        背景を除去する
        
        Args:
            image_path (str): 入力画像のパス
            output_path (str): 出力画像のパス（Noneの場合は自動生成）
            
        Returns:
            str: 出力画像のパス
        """
        # 前処理
        input_tensor, original_size = self.preprocess_image(image_path)
        
        # マスク予測
        mask = self.predict_mask(input_tensor)
        
        # 後処理
        binary_mask = self.postprocess_mask(mask, original_size)
        
        # 元の画像を読み込み
        original_image = cv2.imread(image_path)
        
        # アルファチャンネルを追加
        result_image = cv2.cvtColor(original_image, cv2.COLOR_BGR2BGRA)
        
        # マスクをアルファチャンネルに適用
        result_image[:, :, 3] = binary_mask
        
        # 透過部分をトリミング（非ゼロのアルファチャンネルのバウンディングボックスを取得）
        coords = cv2.findNonZero(binary_mask)
        if coords is not None:
            x, y, w, h = cv2.boundingRect(coords)
            result_image = result_image[y:y+h, x:x+w]
        
        # 出力パスを決定
        if output_path is None:
            base_name = os.path.splitext(os.path.basename(image_path))[0]
            output_path = f"{base_name}_no_bg.png"
        
        # 画像を保存
        cv2.imwrite(output_path, result_image)
        
        print(f"背景除去完了: {output_path}")
        return output_path

def main():
    parser = argparse.ArgumentParser(description="U2Netを使用した背景除去")
    parser.add_argument("input_image", help="入力画像のパス")
    parser.add_argument("-o", "--output", help="出力画像のパス")
    parser.add_argument("-m", "--model", default="u2net.onnx", help="ONNXモデルファイルのパス")
    
    args = parser.parse_args()
    
    # 入力画像の存在確認
    if not os.path.exists(args.input_image):
        print(f"エラー: 入力画像が見つかりません: {args.input_image}")
        return
    
    # モデルファイルの存在確認
    if not os.path.exists(args.model):
        print(f"エラー: モデルファイルが見つかりません: {args.model}")
        return
    
    try:
        # 背景除去器を初期化
        remover = BackgroundRemover(args.model)
        
        # 背景除去を実行
        output_path = remover.remove_background(args.input_image, args.output)
        
        print(f"処理が完了しました: {output_path}")
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")

if __name__ == "__main__":
    main()

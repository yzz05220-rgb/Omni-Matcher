import os
import shutil
import numpy as np
import cv2
from pathlib import Path
from sklearn.cluster import KMeans

class ImageClassifier:
    def __init__(self, mixed_dir):
        self.mixed_dir = Path(mixed_dir)
        self.source_dir = Path(mixed_dir).parent / '处理后原图'
        self.target_dir = Path(mixed_dir).parent / '处理后效果图'
        
    def extract_style_features(self, image_path):
        """提取用于风格分类的特征"""
        try:
            # 读取图片
            img = cv2.imdecode(np.fromfile(str(image_path), dtype=np.uint8), cv2.IMREAD_COLOR)
            if img is None:
                return None
            
            img_small = cv2.resize(img, (256, 256))
            
            features = []
            
            # 1. 色彩饱和度特征 (HSV中的S通道)
            # 二次元通常饱和度更高，颜色更鲜艳
            hsv = cv2.cvtColor(img_small, cv2.COLOR_BGR2HSV)
            mean_saturation = np.mean(hsv[:, :, 1])
            features.append(mean_saturation)
            
            # 2. 边缘强度特征 (Laplacian)
            # 二次元通常线条更明显，锐利度高
            gray = cv2.cvtColor(img_small, cv2.COLOR_BGR2GRAY)
            edges = cv2.Laplacian(gray, cv2.CV_64F).var()
            features.append(edges)
            
            # 3. 色块数量 (简单版)
            # 二次元通常有大块纯色，三次元纹理更复杂
            # 使用Canny边缘检测计数，越少说明色块越大
            canny = cv2.Canny(gray, 100, 200)
            edge_ratio = np.count_nonzero(canny) / canny.size
            features.append(edge_ratio)
            
            return np.array(features)
            
        except Exception as e:
            print(f"提取特征失败 {image_path}: {e}")
            return None

    def classify_and_move(self):
        """执行分类并移动文件"""
        print("正在分析图片风格...")
        
        # 1. 扫描文件
        files = [f for f in self.mixed_dir.iterdir() 
                 if f.suffix.lower() in {'.jpg', '.jpeg', '.png', '.webp'}]
        
        if len(files) < 2:
            print("图片数量太少，无需分类")
            return
            
        # 2. 提取特征
        feature_list = []
        valid_files = []
        
        for i, f in enumerate(files):
            print(f"\r[{i+1}/{len(files)}] 提取特征: {f.name}", end='')
            feat = self.extract_style_features(f)
            if feat is not None:
                feature_list.append(feat)
                valid_files.append(f)
        print("\n特征提取完成")
        
        if not feature_list:
            return

        X = np.array(feature_list)
        
        # 3. 归一化
        X_norm = (X - X.mean(axis=0)) / (X.std(axis=0) + 1e-5)
        
        # 4. K-Means 聚类 (K=2)
        kmeans = KMeans(n_clusters=2, random_state=42, n_init=10)
        labels = kmeans.fit_predict(X_norm)
        
        # 5. 判断哪一类是"原图"（二次元）
        # 假设二次元图片：饱和度更高(feat[0]大)，边缘更清晰(feat[1]大)，线条比例适中
        
        center0 = kmeans.cluster_centers_[0]
        center1 = kmeans.cluster_centers_[1]
        
        # 简单评分：饱和度 + 边缘强度
        score0 = center0[0] + center0[1] # 饱和度+锐度
        score1 = center1[0] + center1[1]
        
        # 分数高的是二次元(Source)，低的是三次元(Target)
        source_label = 0 if score0 > score1 else 1
        
        print(f"\n分类结果:")
        print(f"类别 A (标签{source_label}): 判定为 原图/二次元")
        print(f"类别 B (标签{1-source_label}): 判定为 效果图/三次元")
        
        # 6. 清空并创建目标目录（避免旧数据残留）
        for d in [self.source_dir, self.target_dir]:
            if d.exists():
                for f in d.iterdir():
                    if f.is_file():
                        f.unlink()
            d.mkdir(exist_ok=True)
        
        count_source = 0
        count_target = 0
        
        for f, label in zip(valid_files, labels):
            try:
                if label == source_label:
                    target_path = self.source_dir / f.name
                    shutil.move(str(f), str(target_path))
                    count_source += 1
                else:
                    target_path = self.target_dir / f.name
                    shutil.move(str(f), str(target_path))
                    count_target += 1
            except Exception as e:
                print(f"移动文件失败 {f.name}: {e}")
                
        print(f"\n分类完成！")
        print(f"原图: {count_source} 张 -> {self.source_dir}")
        print(f"效果图: {count_target} 张 -> {self.target_dir}")
        
        # 清理空目录
        try:
            self.mixed_dir.rmdir()
        except:
            pass

if __name__ == '__main__':
    # 测试代码
    base = Path(__file__).parent
    mixed = base / 'mixed_uploads'
    if mixed.exists():
        classifier = ImageClassifier(mixed)
        classifier.classify_and_move()

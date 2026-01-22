#!/usr/bin/env python3
"""
自动图片配对工具
使用图像相似度算法自动匹配原图和效果图
"""
import os
import json
import numpy as np
from pathlib import Path
from PIL import Image
import cv2
from collections import defaultdict

class ImageMatcher:
    def __init__(self, source_dir, target_dir):
        self.source_dir = Path(source_dir)
        self.target_dir = Path(target_dir)

    def extract_features(self, image_path):
        """提取图片特征"""
        try:
            # 使用PIL读取（支持中文路径）
            from PIL import Image
            pil_img = Image.open(str(image_path))

            # 转换为numpy数组
            img = np.array(pil_img)

            # 如果是RGBA，转换为RGB
            if len(img.shape) == 3 and img.shape[2] == 4:
                img = img[:, :, :3]

            # 如果是RGB，转换为BGR（OpenCV格式）
            if len(img.shape) == 3 and img.shape[2] == 3:
                img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

            features = {}

            # 1. 调整到统一尺寸进行比较
            img_resized = cv2.resize(img, (256, 256))

            # 2. 颜色直方图 (HSV空间)
            hsv = cv2.cvtColor(img_resized, cv2.COLOR_BGR2HSV)
            hist_h = cv2.calcHist([hsv], [0], None, [32], [0, 180])
            hist_s = cv2.calcHist([hsv], [1], None, [32], [0, 256])
            hist_v = cv2.calcHist([hsv], [2], None, [32], [0, 256])
            hist_h = cv2.normalize(hist_h, hist_h).flatten()
            hist_s = cv2.normalize(hist_s, hist_s).flatten()
            hist_v = cv2.normalize(hist_v, hist_v).flatten()
            features['histogram'] = np.concatenate([hist_h, hist_s, hist_v])

            # 3. 结构特征 - 使用Laplacian边缘检测
            gray = cv2.cvtColor(img_resized, cv2.COLOR_BGR2GRAY)
            edges = cv2.Laplacian(gray, cv2.CV_64F)
            features['edges'] = edges.flatten()

            # 4. 图像尺寸和长宽比
            h, w = img.shape[:2]
            features['aspect_ratio'] = w / h if h > 0 else 1.0
            features['size'] = w * h

            # 5. 主要颜色区域分布（通过k-means简化）
            small_img = cv2.resize(img, (64, 64))
            features['color_layout'] = small_img.reshape(-1, 3).astype(np.float32)

            return features

        except Exception as e:
            print(f"错误: 无法处理 {image_path}: {e}")
            return None

    def calculate_similarity(self, features1, features2):
        """计算两个图片特征的相似度"""
        if features1 is None or features2 is None:
            return 0.0, {}

        try:
            scores = []

            # 1. 颜色直方图相似度 (相关性)
            hist_sim = np.corrcoef(features1['histogram'], features2['histogram'])[0, 1]
            if not np.isnan(hist_sim):
                scores.append(('histogram', hist_sim))

            # 2. 边缘结构相似度
            edge_sim = np.corrcoef(features1['edges'], features2['edges'])[0, 1]
            if not np.isnan(edge_sim):
                scores.append(('edges', edge_sim))

            # 3. 长宽比相似度（越接近越好）
            ar_diff = abs(features1['aspect_ratio'] - features2['aspect_ratio'])
            ar_sim = max(0, 1 - ar_diff)
            scores.append(('aspect_ratio', ar_sim))

            # 4. 尺寸相似度（比例越接近越好）
            if features1['size'] > 0 and features2['size'] > 0:
                size_ratio = min(features1['size'], features2['size']) / max(features1['size'], features2['size'])
                scores.append(('size', size_ratio))

            # 5. 颜色布局相似度
            try:
                from scipy.spatial.distance import cosine
                layout_sim = 1 - cosine(features1['color_layout'].mean(axis=0),
                                        features2['color_layout'].mean(axis=0))
                if not np.isnan(layout_sim):
                    scores.append(('layout', layout_sim))
            except:
                pass

            # 加权总分（颜色和结构更重要）
            weights = {
                'histogram': 0.3,
                'edges': 0.25,
                'aspect_ratio': 0.15,
                'size': 0.15,
                'layout': 0.15
            }

            total_score = sum(score * weights.get(name, 0.1) for name, score in scores)

            return total_score, dict(scores)

        except Exception as e:
            print(f"错误: 计算相似度失败 - {e}")
            return 0.0, {}

    def find_matches(self):
        """自动匹配所有图片"""
        print("=" * 60)
        print("自动图片配对工具")
        print("=" * 60)
        print()

        # 扫描原图
        source_files = sorted([f for f in self.source_dir.iterdir()
                              if f.suffix.lower() in {'.png', '.jpg', '.jpeg', '.webp'}])

        # 扫描效果图
        target_files = sorted([f for f in self.target_dir.iterdir()
                              if f.suffix.lower() in {'.png', '.jpg', '.jpeg', '.webp'}])

        print(f"原图数量: {len(source_files)}")
        print(f"效果图数量: {len(target_files)}")
        print()

        # 提取所有特征
        print("正在提取原图特征...")
        source_features = {}
        for i, f in enumerate(source_files, 1):
            print(f"\r[{i}/{len(source_files)}] {f.name[:40]}", end='')
            source_features[f] = self.extract_features(f)
        print()

        print("\n正在提取效果图特征...")
        target_features = {}
        for i, f in enumerate(target_files, 1):
            print(f"\r[{i}/{len(target_files)}] {f.name[:40]}", end='')
            target_features[f] = self.extract_features(f)
        print("\n")

        # 计算相似度矩阵
        print("正在计算相似度...")
        similarity_matrix = {}

        for source_file in source_files:
            similarities = []
            for target_file in target_files:
                total_score, detail_scores = self.calculate_similarity(
                    source_features[source_file],
                    target_features[target_file]
                )
                similarities.append((target_file, total_score, detail_scores))

            # 按相似度排序
            similarities.sort(key=lambda x: x[1], reverse=True)
            similarity_matrix[source_file] = similarities

        # 使用贪心算法找最佳匹配
        print("\n正在寻找最佳匹配...")
        matches = []
        used_targets = set()

        # 按最佳相似度排序原图
        source_with_best_score = [
            (source, scores[0][1] if scores else 0)
            for source, scores in similarity_matrix.items()
        ]
        source_with_best_score.sort(key=lambda x: x[1], reverse=True)

        for source_file, _ in source_with_best_score:
            # 找到未使用的最佳匹配
            for target_file, score, details in similarity_matrix[source_file]:
                if target_file not in used_targets:
                    matches.append({
                        'source': source_file,
                        'target': target_file,
                        'score': score,
                        'details': details
                    })
                    used_targets.add(target_file)
                    break

        return matches

def main():
    base_path = Path(__file__).parent

    source_dir = base_path / '处理后原图'
    target_dir = base_path / '处理后效果图'

    # 创建匹配器
    matcher = ImageMatcher(source_dir, target_dir)

    # 执行匹配
    matches = matcher.find_matches()

    # 显示结果
    print()
    print("=" * 60)
    print("匹配结果:")
    print("=" * 60)
    print()

    match_number = 51  # 从51开始编号

    output_pairs = []

    for i, match in enumerate(matches, 1):
        number = match_number + i - 1
        print(f"\n[#{number}] 相似度: {match['score']:.3f}")
        print(f"  原图: {match['source'].name}")
        print(f"  效果: {match['target'].name}")
        print(f"  详情:")
        for key, value in match['details'].items():
            print(f"    {key}: {value:.3f}")

        output_pairs.append({
            'number': number,
            'start': f'./处理后原图/{match["source"].name}',
            'end': f'./处理后效果图/{match["target"].name}',
            'annotation': '二次元动漫角色转三次元现实真实人像',
            'similarity_score': match['score']
        })

    # 保存结果
    output_file = base_path / f'matched_pairs_auto_{len(matches)}_pairs.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_pairs, f, ensure_ascii=False, indent=2)

    print()
    print("=" * 60)
    print(f"完成！共匹配 {len(matches)} 对图片")
    print(f"结果已保存到: {output_file.name}")
    print()
    print("下一步:")
    print(f"  1. 查看匹配结果，检查是否满意")
    print(f"  2. 如满意，运行: python rename_matched.py {output_file.name}")
    print(f"  3. 如不满意，可手动调整 JSON 文件后重试")
    print("=" * 60)

    # 显示相似度统计
    scores = [m['score'] for m in matches]
    print(f"\n相似度统计:")
    print(f"  平均: {np.mean(scores):.3f}")
    print(f"  最高: {np.max(scores):.3f}")
    print(f"  最低: {np.min(scores):.3f}")
    print(f"  中位数: {np.median(scores):.3f}")

    # 警告低相似度匹配
    low_confidence = [m for m in matches if m['score'] < 0.3]
    if low_confidence:
        print(f"\n⚠️  警告: {len(low_confidence)} 对图片相似度较低，建议人工检查:")
        for match in low_confidence[:5]:
            idx = matches.index(match) + match_number
            print(f"     #{idx}: {match['score']:.3f} - {match['source'].name}")

if __name__ == '__main__':
    main()


import os
import sys
import json
import shutil
import argparse
import time
import math
import numpy as np
from pathlib import Path
from PIL import Image

# 尝试导入必要的库
try:
    import torch
    import cv2
    from transformers import CLIPProcessor, CLIPModel, CLIPTokenizer
    from skimage.metrics import structural_similarity as ssim
    HAS_DEPS = True
except ImportError as e:
    HAS_DEPS = False
    print(f"❌ 缺少依赖库: {e}")
    # 尝试降级运行不用 transformers 的部分？不，必须有 CLIP
    sys.exit(1)

class OmniMatcher:
    def __init__(self, source_dir, target_dir, output_dir):
        self.source_dir = Path(source_dir)
        self.target_dir = Path(target_dir)
        self.output_dir = Path(output_dir)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        print(f"🚀 初始化 V8 Omni-Matcher (复合匹配算法)")
        print(f"⚙️ 设备: {self.device}")
        
        # 加载 CLIP 模型 (沿用 V4 的路径)
        self.model_path = Path("./models/clip-vit-large-patch14")
        if not self.model_path.exists():
            # Fallback to online or smaller model if local not found
            self.model_name = "openai/clip-vit-large-patch14"
            print(f"⚠️ 本地模型未找到，尝试从 HuggingFace 加载: {self.model_name}")
        else:
            self.model_name = str(self.model_path)
            print(f"📂 加载本地模型: {self.model_name}")
            
        try:
            self.model = CLIPModel.from_pretrained(self.model_name).to(self.device)
            self.processor = CLIPProcessor.from_pretrained(self.model_name)
            print("✅ 模型加载成功")
        except Exception as e:
            print(f"❌ 模型加载失败: {e}")
            sys.exit(1)

    def get_image_embedding(self, image_path):
        try:
            image = Image.open(image_path).convert("RGB")
            inputs = self.processor(images=image, return_tensors="pt", padding=True)
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            with torch.no_grad():
                features = self.model.get_image_features(**inputs)
            
            # Normalize
            features = features / features.norm(p=2, dim=-1, keepdim=True)
            return features.cpu().numpy().flatten()
        except Exception as e:
            print(f"⚠️ Error processing {image_path}: {e}")
            return None

    def get_edge_map(self, image_path, size=(300, 300)):
        """
        提取图片的边缘特征图，用于结构对比
        """
        try:
            # 读取并转为灰度
            # OpenCV不支持中文路径，先读取字节再decode
            with open(image_path, 'rb') as f:
                bytes_img = bytearray(f.read())
                nparr = np.frombuffer(bytes_img, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
            
            if img is None: return None
            
            # Resize 统一尺寸
            img = cv2.resize(img, size)
            
            # 高斯模糊去噪
            blurred = cv2.GaussianBlur(img, (5, 5), 0)
            
            # Canny 边缘检测
            # 自动调整阈值
            v = np.median(blurred)
            sigma = 0.33
            lower = int(max(0, (1.0 - sigma) * v))
            upper = int(min(255, (1.0 + sigma) * v))
            
            edges = cv2.Canny(blurred, lower, upper)
            
            # 膨胀边缘，允许轻微的不对齐
            kernel = np.ones((3,3), np.uint8)
            edges_dilated = cv2.dilate(edges, kernel, iterations=1)
            
            return edges_dilated
        except Exception as e:
            print(f"⚠️ Edge detection failed for {image_path}: {e}")
            return None

    def compute_structure_similarity(self, edge1, edge2):
        """
        计算两个边缘图的结构相似度 (SSIM)
        """
        if edge1 is None or edge2 is None: return 0.0
        
        try:
            # win_size 必须小于图像尺寸的奇数
            score, _ = ssim(edge1, edge2, full=True, win_size=7) 
            return max(0.0, score) # SSIM range -1 to 1, clamp to 0-1
        except Exception as e:
            # Fallback to simple IoU style match
            # 计算重叠像素
            intersection = np.logical_and(edge1 > 0, edge2 > 0)
            union = np.logical_or(edge1 > 0, edge2 > 0)
            iou = np.sum(intersection) / (np.sum(union) + 1e-6)
            return iou

    def run(self):
        source_files = sorted([f for f in self.source_dir.iterdir() if f.suffix.lower() in ['.png', '.jpg', '.jpeg', '.webp']])
        target_files = sorted([f for f in self.target_dir.iterdir() if f.suffix.lower() in ['.png', '.jpg', '.jpeg', '.webp']])
        
        if not source_files:
            print("❌ 没有原图")
            return
            
        print(f"📊 准备处理: {len(source_files)} 原图 vs {len(target_files)} 效果图")
        
        # 1. 预计算所有特征 (CLIP + Edge)
        source_features = [] # List of {'path', 'emb', 'edge'}
        target_features = []
        
        print("📥 [1/4] 提取原图特征...")
        for i, p in enumerate(source_files):
            print(f"   - Processing Source {i+1}/{len(source_files)}: {p.name}")
            source_features.append({
                'path': p,
                'emb': self.get_image_embedding(p),
                'edge': self.get_edge_map(p)
            })
            
        print("📥 [2/4] 提取效果图特征...")
        for i, p in enumerate(target_files):
            # Show progress every 5 files
            if i % 5 == 0:
                print(f"   - Processing Target {i+1}/{len(target_files)}")
            target_features.append({
                'path': p,
                'emb': self.get_image_embedding(p),
                'edge': self.get_edge_map(p)
            })
            
        print("🧮 [3/4] 计算复合相似度矩阵 (CLIP + Structure)...")
        
        matches = []
        matched_targets = set()
        
        # 权重设置
        W_CLIP = 0.6
        W_STRUCT = 0.4
        
        for s_idx, s_feat in enumerate(source_features):
            best_score = -1
            best_target_idx = -1
            best_details = {}
            
            if s_feat['emb'] is None: continue
            
            for t_idx, t_feat in enumerate(target_features):
                if t_idx in matched_targets: continue # Greedy matching? No, calculate all first
                if t_feat['emb'] is None: continue
                
                # CLIP Similarity (Cosine)
                sim_clip = float(np.dot(s_feat['emb'], t_feat['emb']))
                
                # Structure Similarity
                sim_struct = self.compute_structure_similarity(s_feat['edge'], t_feat['edge'])
                
                # Color Similarity? (Optional, skip for now as sketch->color is tricky)
                
                # Final Score
                final_score = (sim_clip * W_CLIP) + (sim_struct * W_STRUCT)
                
                if final_score > best_score:
                    best_score = final_score
                    best_target_idx = t_idx
                    best_details = {'clip': sim_clip, 'struct': sim_struct}
            
            # Threshold?
            if best_target_idx != -1 and best_score > 0.4: # 阈值稍微降低，因为结构分可能偏低
                matches.append({
                    'source': s_feat['path'],
                    'target': target_features[best_target_idx]['path'],
                    'score': best_score,
                    'details': best_details
                })
                matched_targets.add(best_target_idx)
                print(f"✅ 配对成功: {s_feat['path'].name} <==> {target_features[best_target_idx]['path'].name} (分: {best_score:.3f} C:{best_details['clip']:.2f} S:{best_details['struct']:.2f})")
            else:
                print(f"⚪ 无法匹配: {s_feat['path'].name} (最高分: {best_score:.3f})")

        # 4. 保存结果
        print("💾 [4/4] 保存结果...")
        out_source = self.output_dir / 'source'
        out_target = self.output_dir / 'target'
        out_source.mkdir(parents=True, exist_ok=True)
        out_target.mkdir(parents=True, exist_ok=True)
        
        output_pairs = []
        for i, match in enumerate(matches, 1):
            s_new = out_source / match['source'].name
            t_new = out_target / match['target'].name
            shutil.copy2(match['source'], s_new)
            shutil.copy2(match['target'], t_new)
            
            output_pairs.append({
                'number': i,
                'start': f'./source/{match["source"].name}',
                'end': f'./target/{match["target"].name}',
                'annotation': '无我',
                'similarity_score': float(match['score']),
                'debug_info': match['details']
            })
            
        # Unmatched
        unmatched_s_count = 0
        unmatched_t_count = 0
        
        matched_s_names = set(m['source'].name for m in matches)
        matched_t_names = set(m['target'].name for m in matches)

        unmatched_sources_list = []
        unmatched_targets_list = []

        for f in source_files:
            if f.name not in matched_s_names:
                shutil.copy2(f, out_source / f.name)
                unmatched_sources_list.append(f.name)
                unmatched_s_count += 1
                
        for f in target_files:
            if f.name not in matched_t_names:
                shutil.copy2(f, out_target / f.name)
                unmatched_targets_list.append(f.name)
                unmatched_t_count += 1
                
        result_data = {
            'matched_pairs': output_pairs,
            'unmatched_sources': unmatched_sources_list,
            'unmatched_targets': unmatched_targets_list,
            'algorithm': 'V8-OmniMatcher',
            'stats': {
                'total_sources': len(source_files),
                'total_targets': len(target_files),
                'matched_count': len(matches)
            }
        }
        
        json_file = self.output_dir / 'matched_pairs.json'
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(result_data, f, ensure_ascii=False, indent=2)
            
        print(f"\n🎉 V8 匹配完成!")
        print(f"   匹配: {len(matches)}")
        print(f"   未配对原图: {unmatched_s_count}")
        print(f"   未配对效果图: {unmatched_t_count}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-dir', type=str, required=True)
    args = parser.parse_args()
    
    base_path = Path(__file__).parent
    source_dir = base_path / '处理后原图'
    target_dir = base_path / '处理后效果图'
    
    matcher = OmniMatcher(source_dir, target_dir, args.output_dir)
    matcher.run()

if __name__ == '__main__':
    main()

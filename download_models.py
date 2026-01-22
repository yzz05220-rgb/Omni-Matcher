
import os
from pathlib import Path
from transformers import CLIPModel, CLIPProcessor

# 设置镜像
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

def download_clip():
    # 升级到更强的 Large 模型
    model_name = "openai/clip-vit-large-patch14"
    base_path = Path(__file__).parent
    save_path = base_path / 'models' / 'clip-vit-large-patch14'
    
    print(f"开始下载 {model_name} 到 {save_path} ...")
    print("这可能需要几分钟，请耐心等待...")
    
    try:
        # 下载并加载
        model = CLIPModel.from_pretrained(model_name)
        processor = CLIPProcessor.from_pretrained(model_name)
        
        # 保存到本地
        save_path.mkdir(parents=True, exist_ok=True)
        model.save_pretrained(save_path)
        processor.save_pretrained(save_path)
        
        print(f"✅ 模型下载并保存成功！路径: {save_path}")
    except Exception as e:
        print(f"❌ 下载失败: {e}")

if __name__ == "__main__":
    download_clip()

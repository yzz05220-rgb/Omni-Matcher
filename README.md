# 魔搭对齐 (Omni-Matcher) 🚀

**魔搭对齐** 是一款基于深度学习的智能图像配对与标注微调工具。它结合了语义特征（CLIP）与结构逻辑（Edge-SSIM），专为需要快速对齐“原始输入-效果输出”成对素材的开发者与创作者设计。

![魔搭对齐界面展示](https://via.placeholder.com/800x400.png?text=Omni-Matcher+Preview)

## ✨ 核心特性

- **🧠 V8 复合算法**：深度融合 OpenAI CLIP (ViT-B/32) 的语义理解能力与 Laplacian Edge SSIM 的空间定位逻辑，实现高鲁棒性配对。
- **🖱️ 沉浸式 UI**：实时回显上传素材，支持拖拽手动校准，所见即所得。
- **📂 灵活上传**：支持原图/效果图分类上传，或使用 AI 自动分类。
- **📑 结果管理**：内置历史记录管理，支持批量删除与一键清空重置。
- **📦 导出便捷**：一键生成标注好的成对压缩文件包，无缝对接数据训练流。

## 🛠️ 环境准备

建议使用 Python 3.9+。

```bash
# 核心依赖
pip install flask pillow numpy scikit-image scipy

# CLIP 算法
pip install torch torchvision
pip install git+https://github.com/openai/CLIP.git
```

## 🚀 快速启动

1.  **运行服务端**：
    ```bash
    python app_server.py
    ```
2.  **访问地址**：
    在浏览器中打开 `http://127.0.0.1:8080/drag_match_v8.html`

## 📦 模型安装说明

本项默认使用 **OpenAI CLIP (ViT-B/32)** 权重。
- **自动完成**：首次运行时，系统会自动尝试从 HuggingFace 镜像源下载权重。
- **手动安装**：若处于离线环境，请将模型放置于 CLIP 默认的 `.cache/clip` 路径下。

## 📂 项目结构

- `app_server.py`: 后端 Web 服务
- `auto_match_v8.py`: 核心对齐算法引擎
- `auto_classify.py`: 图像自动分类器
- `drag_match_v8.html`: 沉浸式前端界面
- `requirements.txt`: 依赖清单

## 🤝 协作建议

1. **清理**：首次使用或上传新素材前，建议点击“清空并重置”。
2. **分类**：推荐使用分类上传以获得最佳准确率。
3. **微调**：算法完成后形成的“低相似度”对，可通过 UI 拖拽手动修正。

# Omni-Matcher | V8 复合图像配对 Skill 部署指南

本指南旨在帮助您快速部署和启动 V8 级别的图像配对服务器。它能够处理原图与效果图的复杂语义及结构配对，支持 UI 交互微调。

## 1. 核心依赖安装 (Environment)

建议使用 Python 3.9+ 环境。

```bash
# 基础 Web 与 图像处理
pip install flask pillow numpy scikit-image scipy

# CLIP 算法支持
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118  # 根据显卡版本调整
pip install ftfy regex tqdm
pip install git+https://github.com/openai/CLIP.git
```

> [!TIP]
> 如果国内下载 CLIP 权重慢，请提前设置环境变量：
> `export HF_ENDPOINT=https://hf-mirror.com` (Linux/Mac)
> `$env:HF_ENDPOINT='https://hf-mirror.com'` (PowerShell)

## 2. 算法模型 (Models)

V8 算法依赖于 **OpenAI CLIP (ViT-B/32)** 进行语义对齐。

*   **自动下载**：首次运行 `auto_match_v8.py` 时，脚本会自动尝试从 HuggingFace 下载。
*   **离线部署**：若需要离线使用，需将模型文件放置在本地 `.cache/clip` 目录（CLIP 默认位置）。

## 3. 项目结构说明

请确保以下核心脚本位于同一目录下：

- `app_server.py`: Flask 后端服务器
- `auto_match_v8.py`: V8 复合匹配核心逻辑（Semantic + Edge Structure）
- `drag_match_v8.html`: 沉浸式 UI 前端
- `auto_classify.py`: 混杂图片自动分类预处理脚本

## 4. 启动服务 (Launch)

在项目根目录下运行：

```bash
python app_server.py
```

启动后，访问浏览器地址：
`http://127.0.0.1:8080/drag_match_v8.html`

## 5. 使用核心逻辑

1. **环境准备**：按照本指南安装依赖。
2. **清理**：先进入页面执行“清空并重置”以确保环境干净。
3. **上传**：分别上传原图和效果图。
4. **匹配**：点击运行 V8 匹配。
5. **导回**：匹配完成后点击“下载文件包”获取标注好的成对素材。

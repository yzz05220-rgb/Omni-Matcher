# 配对编辑器 - 使用指南

## 功能概述

这是一个功能完整的图片配对编辑工具，支持：
- ✅ **加载自动匹配结果** - 导入auto_match.py的匹配结果
- ✅ **手动修改配对** - 调整错误的效果图配对
- ✅ **编辑标注内容** - 修改每对图片的txt标注（默认"无我"）
- ✅ **一键打包下载** - 生成start+end+txt格式的ZIP文件
- ✅ **输出目录管理** - 自动整理到output文件夹

---

## 快速开始

### 1. 启动服务器

双击运行 **start_editor.bat**，会自动：
- 检查并安装Flask
- 生成图片文件列表
- 启动Web服务器

或者手动运行：
```bash
pip install flask
python app_server.py
```

### 2. 访问编辑器

浏览器打开：**http://127.0.0.1:8080/match_editor.html**

### 3. 开始使用

1. **点击"加载自动匹配结果"**
   - 自动读取 `matched_pairs_auto_50_pairs.json`

2. **选择配对进行编辑**
   - 点击左侧列表中的配对
   - 查看原图和效果图对比

3. **修改配对**（如果配对错误）
   - 在"重新配对效果图"下拉框选择正确的效果图
   - 点击"应用"

4. **修改标注**
   - 在文本框中编辑标注内容
   - 点击快捷按钮："设为'无我'"、"设为默认"、"清空"

5. **保存更改**
   - 点击"保存更改"按钮
   - 数据保存到 `matched_pairs_edited_日期时间.json`

6. **下载文件包**
   - 点击"下载配对文件包"
   - 自动生成ZIP文件，包含所有配对

---

## 输出格式

下载的ZIP文件包含：

```
paired_images_50_pairs.zip
├── 51_start.png    # 原始图片
├── 51_end.png      # 效果图片
├── 51.txt          # 标注文件（内容：无我 或自定义内容）
├── 52_start.png
├── 52_end.png
├── 52.txt
├── ...
└── 100_end.png
```

所有文件都重命名为标准格式，可以直接使用！

---

## 界面说明

### 左侧边栏 - 配对列表
- 显示所有配对
- 相似度标识（绿/橙/红）
- 点击选择要编辑的配对

### 主编辑区
- **图片对比显示** - 原图 vs 效果图
- **标注编辑器** - 修改txt内容
- **重新配对** - 更换效果图
- **快捷操作** - 快速设置常用标注

### 顶部工具栏
- **加载自动匹配结果** - 导入数据
- **保存更改** - 保存编辑
- **下载配对文件包** - 生成ZIP
- **重置更改** - 恢复初始状态

---

## 标注内容

### 默认标注
如果不指定，默认使用：**"无我"**

### 常用标注
- **无我** - 默认选项
- **二次元动漫角色转三次元现实真实人像** - 完整描述
- **自定义** - 在文本框中输入任意内容

### 修改方式
1. 选中配对后，在文本框中编辑
2. 点击快捷按钮快速设置
3. 修改会自动保存到内存
4. 需要点击"保存更改"才会写入文件

---

## 文件说明

| 文件 | 说明 |
|------|------|
| `start_editor.bat` | 一键启动脚本 |
| `app_server.py` | Flask Web服务器 |
| `match_editor.html` | 编辑器界面 |
| `auto_match.py` | 自动匹配脚本 |
| `package_from_json.py` | 独立打包脚本（可选） |
| `output/` | 输出目录（配对好的文件） |
| `backup_时间戳/` | 备份目录 |

---

## 工作流程示例

### 场景1：使用自动匹配结果

```bash
# 1. 运行自动匹配
python auto_match.py

# 2. 启动编辑器
start_editor.bat

# 3. 浏览器中编辑
http://127.0.0.1:8080/match_editor.html
- 点击"加载自动匹配结果"
- 检查并修改错误的配对
- 修改标注内容（可选）
- 点击"下载配对文件包"
```

### 场景2：手动配对新数据

1. 将新图片放入 `处理后原图/` 和 `处理后效果图/`
2. 运行 `python generate_filelist.py` 更新列表
3. 使用 `matcher.html` 进行手动配对
4. 导出JSON后，在编辑器中加载并下载

### 场景3：只生成文件包（不使用Web界面）

```bash
# 从已有的JSON文件生成文件包
python package_from_json.py matched_pairs_auto_50_pairs.json

# 会自动生成：
# - output/ 目录（包含所有配对文件）
# - paired_images_50_pairs_日期.zip（可下载的ZIP）
```

---

## 常见问题

### Q1: Flask安装失败怎么办？

**A**:
```bash
# 使用国内镜像安装
pip install flask -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或使用其他镜像
pip install flask -i https://mirrors.aliyun.com/pypi/simple/
```

### Q2: 端口8080被占用怎么办？

**A**: 修改 `app_server.py` 最后一行：
```python
app.run(host='127.0.0.1', port=8081, debug=False)  # 改为8081或其他端口
```

### Q3: 下载的ZIP文件在哪里？

**A**: 浏览器会自动下载到默认下载目录。

同时，服务器会生成 `output/` 文件夹，包含所有配对文件。

### Q4: 如何查看已保存的编辑？

**A**: 已保存的编辑会生成JSON文件：
```
matched_pairs_edited_50_20250121_123456.json
```

可以再次加载到编辑器中继续修改。

### Q5: 标注内容支持中文吗？

**A**: 完全支持！txt文件使用UTF-8编码，可以保存任何语言的标注。

---

## 技术架构

- **前端**: HTML + CSS + JavaScript（纯静态）
- **后端**: Flask（轻量级Python Web框架）
- **文件处理**: Python pathlib + zipfile
- **字符编码**: UTF-8

---

## 进阶功能

### 自定义服务器配置

编辑 `app_server.py`:
```python
# 修改端口
app.run(host='0.0.0.0', port=8888, debug=False)  # 允许外部访问

# 启用调试模式（开发时使用）
app.run(host='127.0.0.1', port=8080, debug=True)
```

### 批量处理多个数据集

```bash
# 处理多个文件夹
for folder in dataset1 dataset2 dataset3; do
    cd $folder
    python auto_match.py
    python package_from_json.py
    cd ..
done
```

---

## 更新日志

**v1.0** (2025-01-21)
- 初始版本
- 支持手动配对
- 支持修改标注
- 支持一键打包下载
- 输出标准格式文件

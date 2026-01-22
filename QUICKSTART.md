# 新手完整使用教程 - 魔搭对齐 (Omni-Matcher)

克隆项目后，按照以下步骤操作即可使用。

---

## 第一步：安装 Python（如果还没有）

### 检查是否已安装 Python
打开命令行（Windows 按 Win+R，输入 `cmd`，回车），输入：
```bash
python --version
```
如果显示版本号（比如 Python 3.9.0 或更高），说明已经安装了，跳到第二步。

如果显示"不是内部或外部命令"，需要先安装 Python。

### 安装 Python
1. 访问 https://www.python.org/downloads/
2. 下载最新的 Python 3.x 版本（建议 3.9 或更高）
3. 运行安装程序
4. **重要**：勾选 "Add Python to PATH"
5. 点击 "Install Now"

安装完成后，重新打开命令行，再次输入 `python --version` 确认安装成功。

---

## 第二步：克隆项目

### 方式一：使用 Git 命令（推荐）
打开命令行，输入：
```bash
git clone https://github.com/yzz05220-rgb/Omni-Matcher.git
cd Omni-Matcher
```

### 方式二：手动下载
1. 访问 https://github.com/yzz05220-rgb/Omni-Matcher
2. 点击绿色的 "Code" 按钮
3. 选择 "Download ZIP"
4. 解压下载的文件到任意位置
5. 进入解压后的文件夹

---

## 第三步：创建虚拟环境（强烈推荐）

虚拟环境可以把项目的依赖隔离开，不会影响您的系统 Python。

**Windows 用户：**
```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate
```

激活成功后，命令行前面会显示 `(venv)`

**Mac/Linux 用户：**
```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate
```

---

## 第四步：安装依赖包

现在安装项目需要的所有 Python 库：

**如果您在中国大陆（下载更快）：**
```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
```

**如果您在其他地区：**
```bash
pip install -r requirements.txt
```

这一步会安装：
- flask（Web 服务器）
- torch（深度学习框架）
- CLIP（OpenAI 的图像理解模型）
- 其他图像处理库

**注意：这个过程可能需要几分钟，取决于您的网速。**

---

## 第五步：启动程序

安装完成后，在命令行输入：

```bash
python app_server.py
```

如果看到类似这样的输出：
```
============================================================
配对工具Web服务器
============================================================

服务器正在启动...
访问地址: http://127.0.0.1:8080/match_editor.html

按 Ctrl+C 停止服务器
============================================================
```

说明启动成功！不要关闭这个命令行窗口。

---

## 第六步：打开网页界面

1. 打开浏览器（Chrome、Edge、Firefox 都可以）
2. 在地址栏输入：`http://127.0.0.1:8080/drag_match_v8.html`
3. 回车

您应该能看到"魔搭对齐"的操作界面了！

---

## 如何使用？

### 1. 准备图片
您需要两类图片：
- **原图**：原始的输入图片（处理前的照片）
- **效果图**：处理后的图片（经过滤镜、AI 生成等）

### 2. 上传图片

**方式一：分类上传（推荐，准确率最高）**
- 点击"上传原图"按钮，选择所有原图
- 点击"上传效果图"按钮，选择所有效果图

**方式二：混合上传**
- 点击"混合上传"，把所有图片混在一起上传
- 系统会用 AI 自动帮您分类

### 3. 开始匹配
点击"开始匹配"按钮，系统会：
1. 自动分析图片特征
2. 使用 V8 复合算法找出哪张原图对应哪张效果图
3. 显示匹配结果

这个过程可能需要几秒到几分钟，取决于图片数量。

### 4. 检查和调整
- 匹配完成后，您可以查看所有配对
- 如果发现错误的配对，可以用鼠标拖拽调整
- 相似度低的配对会用黄色/红色标记，需要重点检查

### 5. 导出结果
确认无误后，点击"导出"按钮，系统会：
1. 生成一个 ZIP 压缩包
2. 每对图片会重命名为 `1_start.png`、`1_end.png`、`1.txt`
3. 下载到您的电脑

---

## 常见问题

### Q1: 安装依赖时报错 "Microsoft Visual C++ 14.0 is required"
**解决方法**：某些库需要 C++ 编译器。
- 简单方案：安装预编译的 wheel 文件
  访问 https://www.lfd.uci.edu/~gohlke/pythonlibs/ 下载对应的 .whl 文件
- 或者安装 Visual Studio Build Tools

### Q2: 模型下载失败
程序首次运行时会自动下载 CLIP 模型（约 350MB）。

如果下载失败：
```bash
# 设置国内镜像
set HF_ENDPOINT=https://hf-mirror.com

# 然后重新运行
python app_server.py
```

### Q3: 启动后网页打不开
- 检查防火墙是否阻止了 Python
- 确认端口 8080 没有被其他程序占用
- 尝试把浏览器地址改成 `http://localhost:8080/drag_match_v8.html`

### Q4: 匹配结果不准确
V8 算法已经很准确了，但如果遇到问题：
1. 检查图片质量（太模糊会影响识别）
2. 确保原图和效果图真的有对应关系
3. 使用"分类上传"而不是"混合上传"
4. 手动调整相似度低的配对

### Q5: 怎么停止程序？
在运行 `app_server.py` 的命令行窗口按 `Ctrl + C`

---

## 项目文件说明

克隆后您会看到这些文件和文件夹：

```
Omni-Matcher/
├── app_server.py           # 主程序，启动这个！
├── auto_match_v8.py        # 核心算法（V8 匹配引擎）
├── auto_classify.py        # AI 自动分类
├── drag_match_v8.html      # 网页界面
├── requirements.txt        # 依赖清单
├── README.md               # 项目说明
├── .gitignore              # Git 忽略规则
├── models/                 # 模型文件夹（首次运行后自动生成）
├── 处理后原图/              # 上传的原图存放位置
├── 处理后效果图/            # 上传的效果图存放位置
├── mixed_uploads/          # 混合上传的临时文件夹
└── output_results/         # 匹配结果保存位置
```

**您只需要关注：`app_server.py` 和 `drag_match_v8.html`**

---

## 系统要求

**最低配置：**
- Python 3.9+
- 4GB RAM
- 支持 CPU 运行（但会很慢）

**推荐配置：**
- Python 3.9+
- 8GB+ RAM
- NVIDIA 显卡（支持 CUDA，速度快 10 倍以上）
- 2GB+ 硬盘空间（用于模型和缓存）

---

## 如何更新项目？

如果您是 git 克隆的，在项目目录运行：
```bash
git pull
```

如果是手动下载的，需要重新下载最新的 ZIP 文件。

---

## 需要帮助？

- GitHub Issues: https://github.com/yzz05220-rgb/Omni-Matcher/issues
- 查看 README.md 获取更多信息

---

**祝您使用愉快！**

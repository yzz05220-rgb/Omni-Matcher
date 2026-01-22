#!/usr/bin/env python3
"""
项目打包脚本
创建项目分发压缩包
"""
import os
import zipfile
from pathlib import Path
from datetime import datetime

def create_project_package():
    base_path = Path(__file__).parent

    print("=" * 60)
    print("图片配对工具 - 项目打包")
    print("=" * 60)
    print()

    # 定义要包含的文件和目录
    includes = [
        # 核心代码
        'src',

        # Web界面
        'web',

        # 文档
        'docs',

        # 配置
        'config',

        # 脚本
        'scripts',

        # 数据（只包含结构，不包含大文件）
        # 'data',  # 暂时排除，因为可能很大

        # 根目录文件
        'README.md',
        'HANDOVER_CHECKLIST.md',
        'organize_project.py',
        '.gitignore',
    ]

    # 排除的文件和目录
    excludes = [
        '__pycache__',
        '*.pyc',
        '.DS_Store',
        'Thumbs.db',
        '*.log',
        'output',
        'backup_*',
        'paired_images*.zip',
        'temp_package.zip',
        '*.egg-info',
        '.pytest_cache',
    ]

    # 创建ZIP文件
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_filename = base_path / f'Image_Matcher_Project_{timestamp}.zip'

    print(f"正在创建压缩包...")
    print(f"目标文件: {zip_filename.name}")
    print()

    # 添加.gitkeep到空目录
    (base_path / 'data' / 'source' / '.gitkeep').parent.mkdir(parents=True, exist_ok=True)
    (base_path / 'data' / 'source' / '.gitkeep').touch()
    (base_path / 'data' / 'target' / '.gitkeep').parent.mkdir(parents=True, exist_ok=True)
    (base_path / 'data' / 'target' / '.gitkeep').touch()
    (base_path / 'data' / 'output' / '.gitkeep').parent.mkdir(parents=True, exist_ok=True)
    (base_path / 'data' / 'output' / '.gitkeep').touch()
    (base_path / 'data' / 'backup' / '.gitkeep').parent.mkdir(parents=True, exist_ok=True)
    (base_path / 'data' / 'backup' / '.gitkeep').touch()
    includes.append('data')  # 现在包含data目录

    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        file_count = 0
        dir_count = 0

        for item in includes:
            item_path = base_path / item

            if not item_path.exists():
                print(f"  [警告] {item} 不存在，跳过")
                continue

            if item_path.is_file():
                # 添加单个文件
                arcname = item
                zipf.write(item_path, arcname)
                file_count += 1
                print(f"  [文件] {item}")

            elif item_path.is_dir():
                # 递归添加目录
                for file_path in item_path.rglob('*'):
                    # 跳过排除的文件
                    if any(file_path.match(pattern) for pattern in excludes):
                        continue

                    if file_path.is_file():
                        # 计算相对路径
                        rel_path = file_path.relative_to(base_path)
                        zipf.write(file_path, rel_path)
                        file_count += 1

                        # 显示进度（每100个文件）
                        if file_count % 100 == 0:
                            print(f"  已打包 {file_count} 个文件...")
                    elif file_path.is_dir():
                        dir_count += 1

        # 添加README到压缩包根目录
        readme_content = f"""# 图片配对工具 - 项目包

## 解压说明

将此ZIP文件解压到任意目录即可。

## 快速开始

### 1. 安装依赖

```bash
pip install -r config/requirements.txt
```

### 2. 启动服务

```bash
# Windows
scripts\\start_editor.bat

# Linux/Mac
python src/web/app_server.py
```

### 3. 访问界面

```
http://127.0.0.1:8080/web/pages/drag_match.html
```

## 文档

- **README.md** - 项目主文档
- **HANDOVER_CHECKLIST.md** - 交接清单（重要！）
- **docs/PROJECT_OVERVIEW.md** - 项目总览
- **docs/QUICK_START.md** - 快速开始

## 项目结构

```
├── src/              # 源代码
├── web/              # Web界面
├── docs/             # 文档
├── data/             # 数据目录
├── config/           # 配置文件
└── scripts/          # 启动脚本
```

## 支持

详细文档请查看 `docs/` 目录。

---
打包时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
        zipf.writestr('README_PACKAGE.txt', readme_content)

    print()
    print("=" * 60)
    print("打包完成！")
    print("=" * 60)
    print()
    print(f"压缩包: {zip_filename.name}")
    print(f"文件数: {file_count}")
    print(f"目录数: {dir_count}")
    print(f"大小: {zip_filename.stat().st_size / 1024 / 1024:.2f} MB")
    print()
    print("压缩包内容:")
    print("  - 源代码 (src/)")
    print("  - Web界面 (web/)")
    print("  - 完整文档 (docs/)")
    print("  - 配置文件 (config/)")
    print("  - 启动脚本 (scripts/)")
    print("  - 数据目录结构 (data/)")
    print()
    print("使用说明:")
    print("  1. 解压此ZIP文件")
    print("  2. 查看 README_PACKAGE.txt")
    print("  3. 阅读 HANDOVER_CHECKLIST.md")
    print("  4. 运行 scripts/start_editor.bat")
    print()

    return zip_filename

if __name__ == '__main__':
    try:
        zip_path = create_project_package()

        # 询问是否打开文件夹
        print("=" * 60)

    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()

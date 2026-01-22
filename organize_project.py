#!/usr/bin/env python3
"""
项目整理脚本
创建清晰的目录结构并整理文件
"""
import os
import shutil
from pathlib import Path

def organize_project():
    base_path = Path(__file__).parent

    print("=" * 60)
    print("图片配对工具 - 项目整理")
    print("=" * 60)
    print()

    # 创建目录结构
    dirs = {
        'src': '源代码',
        'src/core': '核心算法',
        'src/web': 'Web服务器',
        'src/utils': '工具脚本',
        'web': 'Web界面',
        'web/pages': '主要页面',
        'web/deprecated': '已废弃的页面',
        'docs': '文档',
        'docs/guides': '使用指南',
        'docs/api': 'API文档',
        'docs/dev': '开发文档',
        'data': '数据文件',
        'data/source': '原始图片',
        'data/target': '效果图片',
        'data/matched': '已配对数据',
        'data/output': '输出目录',
        'data/backup': '备份目录',
        'config': '配置文件',
        'scripts': '启动脚本',
        'tests': '测试（预留）',
        'examples': '示例数据',
    }

    print("创建目录结构...")
    for dir_path, description in dirs.items():
        full_path = base_path / dir_path
        full_path.mkdir(parents=True, exist_ok=True)
        print(f"  [OK] {dir_path}/ - {description}")

    print()

    # 移动源代码文件
    src_files = {
        'src/core': ['auto_match.py'],
        'src/web': ['app_server.py'],
        'src/utils': ['generate_filelist.py', 'package_from_json.py', 'rename_matched.py'],
    }

    print("移动源代码文件...")
    for dir_path, files in src_files.items():
        for file in files:
            src = base_path / file
            dst = base_path / dir_path / file
            if src.exists() and not dst.exists():
                shutil.copy2(src, dst)
                print(f"  [OK] {file} -> {dir_path}/")

    print()

    # 移动Web界面
    web_files = {
        'web/pages': ['drag_match.html', 'match_editor.html'],
        'web/deprecated': ['matcher.html', 'verify_matches.html', 'generate_package.py', 'save_matches.py'],
    }

    print("移动Web界面文件...")
    for dir_path, files in web_files.items():
        for file in files:
            src = base_path / file
            dst = base_path / dir_path / file
            if src.exists() and not dst.exists():
                shutil.copy2(src, dst)
                print(f"  [OK] {file} -> {dir_path}/")

    print()

    # 移动文档
    doc_files = {
        'docs': ['README.md', 'QUICK_START.md'],
        'docs/guides': ['DRAG_MATCH_GUIDE.md', 'EDITOR_README.md', 'AUTO_MATCH_README.md'],
        'docs/dev': ['START_HERE.md'],
    }

    print("移动文档文件...")
    for dir_path, files in doc_files.items():
        for file in files:
            src = base_path / file
            dst = base_path / dir_path / file
            if src.exists() and not dst.exists():
                shutil.copy2(src, dst)
                print(f"  [OK] {file} -> {dir_path}/")

    print()

    # 移动脚本
    print("移动启动脚本...")
    script_files = ['start_editor.bat']
    for file in script_files:
        src = base_path / file
        dst = base_path / 'scripts' / file
        if src.exists() and not dst.exists():
            shutil.copy2(src, dst)
            print(f"  [OK] {file} -> scripts/")

    print()

    # 移动数据文件
    print("移动数据文件...")

    # 移动已配对的数据
    data_matched = base_path / 'data' / 'matched'
    for i in range(1, 51):
        for ext in ['_start.png', '_end.png', '.txt']:
            src = base_path / f"{i}{ext}"
            if src.exists():
                dst = data_matched / f"{i}{ext}"
                if not dst.exists():
                    shutil.copy2(src, dst)
                    print(f"  [OK] {i}{ext} -> data/matched/")

    # 移动JSON结果
    json_files = list(base_path.glob('matched_pairs_*.json'))
    data_dir = base_path / 'data'
    for json_file in json_files:
        dst = data_dir / json_file.name
        if not dst.exists():
            shutil.copy2(json_file, dst)
            print(f"  [OK] {json_file.name} -> data/")

    print()

    # 创建配置文件
    print("创建配置文件...")

    # requirements.txt
    requirements = base_path / 'config' / 'requirements.txt'
    with open(requirements, 'w', encoding='utf-8') as f:
        f.write("""# 图片配对工具 - 依赖包

# Web框架
Flask==3.1.2

# 图像处理
opencv-python==4.13.0.90
Pillow==11.1.0

# 科学计算
numpy==2.3.5
scipy==1.17.0
""")
    print(f"  [OK] requirements.txt")

    # .gitignore
    gitignore = base_path / '.gitignore'
    with open(gitignore, 'w', encoding='utf-8') as f:
        f.write("""# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# 项目特定
output/
backup_*/
paired_images*.zip
temp_package.zip
*.log

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# 操作系统
.DS_Store
Thumbs.db
desktop.ini

# 数据文件（保留结构，忽略内容）
data/source/*
data/target/*
data/output/*
data/backup/*
!data/source/.gitkeep
!data/target/.gitkeep
!data/output/.gitkeep
!data/backup/.gitkeep
""")
    print(f"  [OK] .gitignore")

    print()
    print("=" * 60)
    print("整理完成！")
    print("=" * 60)
    print()
    print("项目结构:")
    print("├── src/          # 源代码")
    print("│   ├── core/     # 核心算法")
    print("│   ├── web/      # Web服务器")
    print("│   └── utils/    # 工具脚本")
    print("├── web/          # Web界面")
    print("│   ├── pages/    # 主要页面")
    print("│   └── deprecated/# 已废弃页面")
    print("├── docs/         # 文档")
    print("│   ├── guides/   # 使用指南")
    print("│   ├── api/      # API文档")
    print("│   └── dev/      # 开发文档")
    print("├── data/         # 数据文件")
    print("│   ├── source/   # 原始图片")
    print("│   ├── target/   # 效果图片")
    print("│   ├── matched/  # 已配对数据")
    print("│   ├── output/   # 输出目录")
    print("│   └── backup/   # 备份目录")
    print("├── config/       # 配置文件")
    print("│   └── requirements.txt")
    print("└── scripts/      # 启动脚本")
    print()
    print("下一步:")
    print("1. 查看主文档: docs/README.md")
    print("2. 快速开始: docs/QUICK_START.md")
    print("3. 安装依赖: pip install -r config/requirements.txt")
    print("4. 运行工具: scripts/start_editor.bat")
    print()

if __name__ == '__main__':
    try:
        organize_project()
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()

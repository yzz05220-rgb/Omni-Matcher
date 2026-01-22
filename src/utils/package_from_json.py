#!/usr/bin/env python3
"""
从JSON文件生成配对文件包
读取编辑后的JSON文件，生成输出目录并打包下载
"""
import json
import sys
import shutil
import zipfile
from pathlib import Path
from datetime import datetime

def create_package(json_file=None):
    base_path = Path(__file__).parent

    # 查找最新的JSON文件
    if json_file is None:
        json_files = list(base_path.glob('matched_pairs_*.json'))
        if not json_files:
            print("错误: 找不到配对JSON文件 (matched_pairs_*.json)")
            return

        # 按修改时间排序，取最新的
        json_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        json_file = json_files[0]

    print(f"读取配对文件: {json_file.name}")

    with open(json_file, 'r', encoding='utf-8') as f:
        matches = json.load(f)

    print(f"共 {len(matches)} 对图片")
    print()

    # 创建输出目录
    output_dir = base_path / 'output'
    backup_dir = base_path / f'backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}'

    # 清理并创建输出目录
    if output_dir.exists():
        print(f"清理旧的输出目录: {output_dir}")
        shutil.rmtree(output_dir)

    output_dir.mkdir(exist_ok=True)
    backup_dir.mkdir(exist_ok=True)

    print(f"输出目录: {output_dir}")
    print(f"备份目录: {backup_dir}")
    print()

    # 处理每一对配对
    success_count = 0
    error_count = 0

    for i, match in enumerate(matches, 1):
        number = match['number']
        start_path = base_path / Path(match['start'].replace('./', ''))
        end_path = base_path / Path(match['end'].replace('./', ''))
        annotation = match.get('annotation', '无我')

        print(f"[{i}/{len(matches)}] 处理 #{number}...")

        try:
            # 备份原始文件
            if start_path.exists():
                shutil.copy2(start_path, backup_dir / start_path.name)
            if end_path.exists():
                shutil.copy2(end_path, backup_dir / end_path.name)

            # 复制到输出目录（重命名）
            if start_path.exists():
                ext = start_path.suffix or '.png'
                shutil.copy2(start_path, output_dir / f'{number}_start{ext}')
                print(f"  → {number}_start{ext}")

            if end_path.exists():
                ext = end_path.suffix or '.png'
                shutil.copy2(end_path, output_dir / f'{number}_end{ext}')
                print(f"  → {number}_end{ext}")

            # 创建标注文件
            txt_content = annotation if annotation else '无我'
            with open(output_dir / f'{number}.txt', 'w', encoding='utf-8') as f:
                f.write(txt_content)
            print(f"  → {number}.txt (内容: {txt_content[:20]}...)")

            success_count += 1
            print()

        except Exception as e:
            print(f"  ✗ 失败: {e}")
            error_count += 1
            print()

    # 创建ZIP文件
    zip_filename = f'paired_images_{len(matches)}_pairs_{datetime.now().strftime("%Y%m%d_%H%M%S")}.zip'
    zip_path = base_path / zip_filename

    print(f"创建ZIP文件: {zip_filename}")

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file in sorted(output_dir.iterdir()):
            if file.is_file():
                arcname = file.name
                zipf.write(file, arcname)
                print(f"  添加: {arcname}")

    print()
    print("=" * 60)
    print(f"完成！")
    print(f"成功: {success_count} 对")
    print(f"失败: {error_count} 对")
    print()
    print(f"输出目录: {output_dir}")
    print(f"备份目录: {backup_dir}")
    print(f"ZIP文件: {zip_path}")
    print(f"文件大小: {zip_path.stat().st_size / 1024 / 1024:.2f} MB")
    print("=" * 60)

    return zip_path

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='从JSON生成配对文件包')
    parser.add_argument('json_file', nargs='?', help='JSON文件路径（默认使用最新的）')

    args = parser.parse_args()

    try:
        create_package(args.json_file)

        # 询问是否打开输出目录
        if sys.platform == 'win32':
            os.system(f'explorer /select,"{Path(__file__).parent / "output"}"')

    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()

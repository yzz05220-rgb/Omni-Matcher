#!/usr/bin/env python3
"""
生成配对文件包
将配对好的图片和标注生成到输出目录，并打包为ZIP
"""
import json
import sys
import os
import shutil
import zipfile
from pathlib import Path
from datetime import datetime
import cgi

print("Content-Type: application/zip")
print("Content-Disposition: attachment; filename=\"paired_images.zip\"")
print()

def create_package(matches):
    base_path = Path(__file__).parent

    # 创建输出目录
    output_dir = base_path / 'output'
    backup_dir = base_path / f'backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}'

    # 清理并创建输出目录
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(exist_ok=True)
    backup_dir.mkdir(exist_ok=True)

    # 处理每一对配对
    for match in matches:
        number = match['number']
        start_path = Path(match['start'].replace('./', ''))
        end_path = Path(match['end'].replace('./', ''))
        annotation = match.get('annotation', '无我')

        try:
            # 备份原始文件
            if start_path.exists():
                shutil.copy2(start_path, backup_dir / start_path.name)
            if end_path.exists():
                shutil.copy2(end_path, backup_dir / end_path.name)

            # 复制到输出目录（重命名）
            if start_path.exists():
                # 保持原扩展名或统一为.png
                ext = start_path.suffix or '.png'
                shutil.copy2(start_path, output_dir / f'{number}_start{ext}')

            if end_path.exists():
                ext = end_path.suffix or '.png'
                shutil.copy2(end_path, output_dir / f'{number}_end{ext}')

            # 创建标注文件
            with open(output_dir / f'{number}.txt', 'w', encoding='utf-8') as f:
                f.write(annotation)

        except Exception as e:
            print(f"处理 #{number} 时出错: {e}", file=sys.stderr)

    # 创建ZIP文件
    zip_path = base_path / 'paired_images_temp.zip'

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file in sorted(output_dir.iterdir()):
            if file.is_file():
                zipf.write(file, file.name)

    # 读取ZIP文件内容并输出
    with open(zip_path, 'rb') as f:
        sys.stdout.buffer.write(f.read())

    # 清理临时文件
    zip_path.unlink()

if __name__ == '__main__':
    try:
        # 读取POST数据
        content_length = int(os.environ.get('CONTENT_LENGTH', 0))
        post_data = sys.stdin.buffer.read(content_length).decode('utf-8')

        if post_data:
            matches = json.loads(post_data)
            create_package(matches)
        else:
            print("错误：没有接收到数据", file=sys.stderr)
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)

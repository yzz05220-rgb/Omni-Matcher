#!/usr/bin/env python3
"""
根据配对结果重命名文件
读取 matched_pairs JSON 文件，将图片重命名为标准格式
"""
import json
import shutil
from pathlib import Path
from datetime import datetime

def rename_files(json_file=None):
    base_path = Path(__file__).parent

    # 查找最新的配对结果文件
    if json_file is None:
        matched_files = list(base_path.glob('matched_pairs_*.json'))
        if not matched_files:
            print("错误: 找不到配对结果文件 (matched_pairs_*.json)")
            return

        matched_files.sort(reverse=True)
        json_file = matched_files[0]

    print(f"读取配对文件: {json_file.name}")

    with open(json_file, 'r', encoding='utf-8') as f:
        pairs = json.load(f)

    print(f"共 {len(pairs)} 对图片需要处理\n")

    # 创建备份文件夹
    backup_dir = base_path / f'backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}'
    backup_dir.mkdir(exist_ok=True)

    # 创建输出文件夹
    output_dir = base_path / 'paired_output'
    output_dir.mkdir(exist_ok=True)

    success_count = 0
    error_count = 0

    for pair in pairs:
        number = pair['number']
        start_path = Path(pair['start'])
        end_path = Path(pair['end'])
        annotation = pair.get('annotation', '二次元动漫角色转三次元现实真实人像')

        try:
            # 目标文件名
            start_target = base_path / f'{number}_start.png'
            end_target = base_path / f'{number}_end.png'
            txt_target = base_path / f'{number}.txt'

            # 复制原图到备份
            if start_path.exists():
                shutil.copy2(start_path, backup_dir / start_path.name)

            if end_path.exists():
                shutil.copy2(end_path, backup_dir / end_path.name)

            # 复制到输出文件夹（重命名）
            if start_path.exists():
                shutil.copy2(start_path, output_dir / f'{number}_start{start_path.suffix}')

            if end_path.exists():
                shutil.copy2(end_path, output_dir / f'{number}_end{end_path.suffix}')

            # 创建标注文件
            with open(output_dir / f'{number}.txt', 'w', encoding='utf-8') as f:
                f.write(annotation)

            # 同时复制到主目录
            if start_path.exists():
                shutil.copy2(start_path, start_target)

            if end_path.exists():
                shutil.copy2(end_path, end_target)

            with open(txt_target, 'w', encoding='utf-8') as f:
                f.write(annotation)

            print(f"✓ #{number}: {start_path.name} → {number}_start.png")
            print(f"✓ #{number}: {end_path.name} → {number}_end.png")
            print(f"✓ #{number}: 创建 {number}.txt")
            print()

            success_count += 1

        except Exception as e:
            print(f"✗ #{number} 失败: {e}")
            error_count += 1

    print(f"\n完成！")
    print(f"成功: {success_count} 对")
    print(f"失败: {error_count} 对")
    print(f"\n备份位置: {backup_dir}")
    print(f"输出位置: {output_dir}")

if __name__ == '__main__':
    import sys

    json_file = None
    if len(sys.argv) > 1:
        json_file = Path(sys.argv[1])

    rename_files(json_file)

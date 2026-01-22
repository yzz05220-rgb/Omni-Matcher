#!/usr/bin/env python3
"""
生成图片文件列表
扫描文件夹并创建 list.json 供 Web 界面使用
"""
import json
import os
from pathlib import Path

def generate_filelist():
    base_path = Path(__file__).parent

    folders = {
        '处理后原图': base_path / '处理后原图',
        '处理后效果图': base_path / '处理后效果图'
    }

    for folder_name, folder_path in folders.items():
        if not folder_path.exists():
            print(f"警告: 文件夹不存在 {folder_path}")
            continue

        # 获取所有图片文件
        image_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.webp'}
        files = [
            f.name for f in folder_path.iterdir()
            if f.is_file() and f.suffix.lower() in image_extensions
        ]

        files.sort()

        # 保存为 JSON
        output_path = folder_path / 'list.json'
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(files, f, ensure_ascii=False, indent=2)

        print(f"[OK] {folder_name}: {len(files)} 个文件")
        print(f"  -> {output_path}")

if __name__ == '__main__':
    generate_filelist()

#!/usr/bin/env python3
"""
保存编辑后的配对数据
"""
import json
import sys
import os
from pathlib import Path
from datetime import datetime

print("Content-Type: application/json")
print()

def save_matches(matches):
    base_path = Path(__file__).parent

    # 保存到文件
    output_file = base_path / f'matched_pairs_edited_{len(matches)}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(matches, f, ensure_ascii=False, indent=2)

    return {
        'success': True,
        'file': str(output_file),
        'count': len(matches)
    }

if __name__ == '__main__':
    try:
        # 读取POST数据
        content_length = int(os.environ.get('CONTENT_LENGTH', 0))
        post_data = sys.stdin.buffer.read(content_length).decode('utf-8')

        if post_data:
            matches = json.loads(post_data)
            result = save_matches(matches)
            print(json.dumps(result, ensure_ascii=False))
        else:
            print(json.dumps({'success': False, 'error': '没有接收到数据'}))
    except Exception as e:
        print(json.dumps({'success': False, 'error': str(e)}))

#!/usr/bin/env python3
"""
配对工具Web服务器
支持手动配对、修改标注、生成下载等功能
"""
import json
import shutil
import zipfile
import os
from pathlib import Path
from datetime import datetime
from flask import Flask, request, jsonify, send_file, send_from_directory

app = Flask(__name__, static_folder='.')

BASE_PATH = Path(__file__).parent

@app.route('/')
def index():
    return """
    <html>
    <head><title>配对工具服务器</title></head>
    <body>
        <h1>配对工具服务器运行中</h1>
        <p>请访问: <a href="/drag_match.html">/drag_match.html</a></p>
        <p>或访问旧版: <a href="/match_editor.html">/match_editor.html</a></p>
    </body>
    </html>
    """

@app.route('/drag_match.html')
def drag_match():
    return send_from_directory('.', 'drag_match.html')

@app.route('/api/save_matches', methods=['POST'])
def save_matches():
    """保存编辑后的配对"""
    try:
        matches = request.json

        # 保存到文件
        output_file = BASE_PATH / f'matched_pairs_edited_{len(matches)}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(matches, f, ensure_ascii=False, indent=2)

        return jsonify({
            'success': True,
            'file': str(output_file),
            'count': len(matches)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/generate_package', methods=['POST'])
def generate_package():
    """生成配对文件包并返回ZIP"""
    try:
        matches = request.json

        # 创建输出目录
        output_dir = BASE_PATH / 'output'
        backup_dir = BASE_PATH / f'backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}'

        # 清理并创建输出目录
        if output_dir.exists():
            shutil.rmtree(output_dir)
        output_dir.mkdir(exist_ok=True)
        backup_dir.mkdir(exist_ok=True)

        # 处理每一对配对
        for match in matches:
            number = match['number']
            start_path = BASE_PATH / Path(match['start'].replace('./', ''))
            end_path = BASE_PATH / Path(match['end'].replace('./', ''))
            annotation = match.get('annotation', '无我')

            # 复制到输出目录
            if start_path.exists():
                ext = start_path.suffix or '.png'
                shutil.copy2(start_path, output_dir / f'{number}_start{ext}')

            if end_path.exists():
                ext = end_path.suffix or '.png'
                shutil.copy2(end_path, output_dir / f'{number}_end{ext}')

            # 创建标注文件
            with open(output_dir / f'{number}.txt', 'w', encoding='utf-8') as f:
                f.write(annotation)

        # 创建ZIP文件
        zip_filename = f'paired_images_{len(matches)}_pairs.zip'
        zip_path = BASE_PATH / 'temp_package.zip'

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file in sorted(output_dir.iterdir()):
                if file.is_file():
                    zipf.write(file, file.name)

        # 返回ZIP文件
        return send_file(
            zip_path,
            mimetype='application/zip',
            as_attachment=True,
            download_name=zip_filename
        )

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/get_target_files', methods=['GET'])
def get_target_files():
    """获取所有效果图文件列表"""
    try:
        target_dir = BASE_PATH / '处理后效果图'

        # 读取list.json
        list_file = target_dir / 'list.json'
        if list_file.exists():
            with open(list_file, 'r', encoding='utf-8') as f:
                files = json.load(f)
        else:
            # 如果没有list.json，直接读取目录
            files = [f.name for f in target_dir.iterdir()
                    if f.is_file() and f.suffix.lower() in {'.png', '.jpg', '.jpeg'}]

        return jsonify({'files': files})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    # 检查Flask是否安装
    try:
        import flask
    except ImportError:
        print("错误: 需要安装Flask")
        print("请运行: pip install flask")
        exit(1)

    print("=" * 60)
    print("配对工具Web服务器")
    print("=" * 60)
    print()
    print("服务器正在启动...")
    print(f"访问地址: http://127.0.0.1:8080/match_editor.html")
    print()
    print("按 Ctrl+C 停止服务器")
    print("=" * 60)
    print()

    app.run(host='127.0.0.1', port=8080, debug=False)

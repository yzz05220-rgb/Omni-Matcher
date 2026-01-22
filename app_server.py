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
    <head>
        <title>配对工具服务器</title>
        <meta http-equiv="refresh" content="0;url=/drag_match_v8.html">
    </head>
    <body>
        <h1>配对工具服务器运行中</h1>
        <p>正在跳转到新版 V8 界面...</p>
        <p>如果未跳转，请点击: <a href="/drag_match_v8.html">/drag_match_v8.html</a></p>
    </body>
    </html>
    """

@app.route('/drag_match.html')
def drag_match():
    return send_from_directory('.', 'drag_match.html')

@app.route('/drag_match_v8.html')
def drag_match_v8():
    return send_from_directory('.', 'drag_match_v8.html')


# 处理中文目录的静态文件（处理后原图、处理后效果图）
@app.route('/处理后原图/<path:filename>')
def serve_source_images(filename):
    """提供原图目录的静态文件"""
    from urllib.parse import unquote
    filename = unquote(filename)
    return send_from_directory(BASE_PATH / '处理后原图', filename)


@app.route('/处理后效果图/<path:filename>')
def serve_target_images(filename):
    """提供效果图目录的静态文件"""
    from urllib.parse import unquote
    filename = unquote(filename)
    return send_from_directory(BASE_PATH / '处理后效果图', filename)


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
            annotation = match.get('annotation', '无我')
            
            # 解析路径（兼容新旧格式）
            start_raw = match['start']
            end_raw = match['end']
            
            # 新版格式: /output_results/task_id/source/xxx.png
            # 旧版格式: ./处理后原图/xxx.png
            if start_raw.startswith('/output_results/'):
                start_path = BASE_PATH / start_raw.lstrip('/')
            else:
                start_path = BASE_PATH / Path(start_raw.replace('./', ''))
                
            if end_raw.startswith('/output_results/'):
                end_path = BASE_PATH / end_raw.lstrip('/')
            else:
                end_path = BASE_PATH / Path(end_raw.replace('./', ''))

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

@app.route('/api/get_source_files', methods=['GET'])
def get_source_files():
    """获取所有处理后原图文件列表"""
    try:
        source_dir = BASE_PATH / '处理后原图'
        if not source_dir.exists():
            return jsonify({'files': []})
            
        files = [f.name for f in source_dir.iterdir()
                if f.is_file() and f.suffix.lower() in {'.png', '.jpg', '.jpeg', '.webp'}]
        # 排序
        files.sort()
        return jsonify({'files': files})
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


@app.route('/api/list_match_results', methods=['GET'])
def list_match_results():
    """列出所有可用的匹配结果（支持旧版和新版任务）"""
    try:
        results = []
        
        # 1. 扫描根目录的旧版结果
        for f in BASE_PATH.glob('matched_pairs_*.json'):
            stat = f.stat()
            name = f.stem
            version = 'v2' if '_v2_' in name else 'v1'
            results.append({
                'filename': f.name,
                'version': version,
                'size': stat.st_size,
                'modified': stat.st_mtime,
                'path': str(f),
                'type': 'legacy'
            })
            
        # 2. 扫描 output/ 下的任务结果
        output_base = BASE_PATH / 'output_results'
        if output_base.exists():
            for task_dir in output_base.iterdir():
                if task_dir.is_dir():
                    json_file = task_dir / 'matched_pairs.json'
                    if json_file.exists():
                        stat = json_file.stat()
                        # 任务名即目录名 (timestamp)
                        results.append({
                            'filename': f'{task_dir.name}/matched_pairs.json', # 使用相对路径作为标识
                            'version': 'v2',
                            'size': stat.st_size,
                            'modified': stat.st_mtime,
                            'path': str(json_file),
                            'type': 'task'
                        })
        
        # 按修改时间排序（最新的在前）
        results.sort(key=lambda x: x['modified'], reverse=True)
        
        return jsonify({'success': True, 'results': results})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/load_match_result', methods=['POST'])
def load_match_result():
    """加载指定的匹配结果文件"""
    try:
        data = request.json
        filename = data.get('filename')
        
        if not filename:
            return jsonify({'success': False, 'error': '未指定文件名'}), 400
        
        # 判断是旧版文件还是新版任务
        if '/' in filename or '\\' in filename:
            # 新版任务: output_results/task_id/matched_pairs.json
            file_path = BASE_PATH / 'output_results' / filename
        else:
            # 旧版文件
            file_path = BASE_PATH / filename
            
        if not file_path.exists():
            return jsonify({'success': False, 'error': '文件不存在'}), 404
        
        with open(file_path, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        
        # 兼容新旧两种格式
        # 旧格式: 直接是 matches 数组
        # 新格式: { matched_pairs: [], unmatched_sources: [], unmatched_targets: [], stats: {} }
        if isinstance(raw_data, list):
            # 旧格式
            matches = raw_data
            unmatched_sources = []
            unmatched_targets = []
        else:
            # 新格式
            matches = raw_data.get('matched_pairs', [])
            unmatched_sources = raw_data.get('unmatched_sources', [])
            unmatched_targets = raw_data.get('unmatched_targets', [])
        
        # 对于新版任务，需要修正图片路径为绝对URL路径
        if 'output_results' in str(file_path):
            task_id = file_path.parent.name
            for match in matches:
                # 将 ./source/xxx 改为 /output_results/task_id/source/xxx
                match['start'] = f'/output_results/{task_id}/{match["start"].replace("./", "")}'
                match['end'] = f'/output_results/{task_id}/{match["end"].replace("./", "")}'
            
            # 同样修正未匹配图片的路径
            unmatched_sources = [f'/output_results/{task_id}/source/{f}' for f in unmatched_sources]
            unmatched_targets = [f'/output_results/{task_id}/target/{f}' for f in unmatched_targets]
                
        return jsonify({
            'success': True, 
            'matches': matches, 
            'count': len(matches),
            'unmatched_sources': unmatched_sources,
            'unmatched_targets': unmatched_targets
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/delete_match_result', methods=['POST'])
def delete_match_result():
    """删除指定的匹配结果（若是任务则删除整个目录）"""
    try:
        data = request.json
        filename = data.get('filename')
        
        if not filename:
            return jsonify({'success': False, 'error': '未指定文件名'}), 400
        
        # 新版任务删除
        if '/' in filename or '\\' in filename:
             # filename 格式: task_id/matched_pairs.json
             task_id = filename.split('/')[0].split('\\')[0]
             task_dir = BASE_PATH / 'output_results' / task_id
             
             if task_dir.exists() and task_dir.is_dir():
                 shutil.rmtree(task_dir)
                 return jsonify({'success': True, 'message': f'已彻底删除任务 {task_id}'})
             else:
                 return jsonify({'success': False, 'error': '任务目录不存在'}), 404
        
        # 旧版文件删除
        else:
            if not filename.startswith('matched_pairs_') or not filename.endswith('.json'):
                return jsonify({'success': False, 'error': '无效的文件名'}), 400
            
            file_path = BASE_PATH / filename
            if not file_path.exists():
                return jsonify({'success': False, 'error': '文件不存在'}), 404
            
            file_path.unlink()
            return jsonify({'success': True, 'message': f'已删除 {filename}'})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/batch_delete_results', methods=['POST'])
def batch_delete_results():
    """批量删除指定的匹配结果"""
    try:
        data = request.json
        filenames = data.get('filenames', [])
        
        if not filenames:
            return jsonify({'success': False, 'error': '未选择任何结果'}), 400
            
        deleted_count = 0
        for filename in filenames:
            # 逻辑同 delete_match_result
            if '/' in filename or '\\' in filename:
                task_id = filename.split('/')[0].split('\\')[0]
                task_dir = BASE_PATH / 'output_results' / task_id
                if task_dir.exists() and task_dir.is_dir():
                    shutil.rmtree(task_dir)
                    deleted_count += 1
            else:
                file_path = BASE_PATH / filename
                if file_path.exists():
                    file_path.unlink()
                    deleted_count += 1
                    
        return jsonify({'success': True, 'message': f'成功删除 {deleted_count} 个结果'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/output_results/<path:filename>')
def serve_output_results(filename):
    """提供结果归档目录的静态文件"""
    from urllib.parse import unquote
    filename = unquote(filename)
    return send_from_directory(BASE_PATH / 'output_results', filename)


@app.route('/api/upload', methods=['POST'])
def upload_specific():
    """定向上传文件（原图或效果图）"""
    try:
        upload_type = request.form.get('type') # 'source' or 'target'
        files = request.files.getlist('files')
        
        if not files:
            return jsonify({'success': False, 'error': '未选择文件'}), 400
            
        if upload_type == 'source':
            dest_dir = BASE_PATH / '处理后原图'
        elif upload_type == 'target':
            dest_dir = BASE_PATH / '处理后效果图'
        else:
            return jsonify({'success': False, 'error': '无效的上传类型'}), 400
            
        dest_dir.mkdir(parents=True, exist_ok=True)
        saved_files = []
        
        for file in files:
            if not file or not file.filename: continue
            filename = file.filename
            
            # 简单安全检查
            if '/' in filename or '\\' in filename:
                filename = filename.replace('\\', '/').split('/')[-1]
                
            ext = filename.lower().split('.')[-1]
            if ext in {'jpg', 'jpeg', 'png', 'webp', 'gif'}:
                file.save(dest_dir / filename)
                saved_files.append(filename)
                
        return jsonify({
            'success': True,
            'count': len(saved_files),
            'files': saved_files,
            'type': upload_type
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/upload_mixed', methods=['POST'])
def upload_mixed():
    """上传混杂图片（支持图片文件、文件夹、ZIP压缩包）"""
    import zipfile
    
    try:
        files = request.files.getlist('files')
        if not files:
            return jsonify({'success': False, 'error': '未选择文件'}), 400
            
        mixed_dir = BASE_PATH / 'mixed_uploads'
        mixed_dir.mkdir(exist_ok=True)
        
        # 清空 mixed 目录
        for f in mixed_dir.iterdir():
            if f.is_file(): f.unlink()
            
        saved_files = []
        
        for file in files:
            if not file or not file.filename:
                continue
                
            filename = file.filename
            
            # 处理文件夹上传（webkitdirectory）：提取文件名
            if '/' in filename or '\\' in filename:
                filename = filename.replace('\\', '/').split('/')[-1]
            
            # 检查是否是 ZIP 文件
            if filename.lower().endswith('.zip'):
                # 保存并解压 ZIP
                zip_path = mixed_dir / filename
                file.save(zip_path)
                
                try:
                    with zipfile.ZipFile(zip_path, 'r') as zf:
                        for name in zf.namelist():
                            # 跳过目录和隐藏文件
                            if name.endswith('/') or name.startswith('__') or '.' not in name:
                                continue
                            # 只提取图片
                            ext = name.lower().split('.')[-1]
                            if ext in {'jpg', 'jpeg', 'png', 'webp', 'gif'}:
                                # 提取到 mixed 目录，使用扁平化文件名
                                base_name = name.replace('/', '_').replace('\\', '_')
                                zf.extract(name, mixed_dir)
                                # 移动到根目录
                                extracted = mixed_dir / name
                                if extracted.exists():
                                    target = mixed_dir / base_name
                                    extracted.rename(target)
                                    saved_files.append(base_name)
                    # 删除 ZIP 文件
                    zip_path.unlink()
                except Exception as e:
                    print(f"解压失败: {e}")
            else:
                # 普通图片文件
                ext = filename.lower().split('.')[-1]
                if ext in {'jpg', 'jpeg', 'png', 'webp', 'gif'}:
                    file.save(mixed_dir / filename)
                    saved_files.append(filename)
        
        # 返回全部文件列表用于预览
        return jsonify({
            'success': True, 
            'message': f'成功上传 {len(saved_files)} 个文件',
            'count': len(saved_files),
            'files': saved_files  # 返回全部文件名
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/list_uploads')
def list_uploads():
    """列出已上传的待处理图片"""
    mixed_dir = BASE_PATH / 'mixed_uploads'
    if not mixed_dir.exists():
        return jsonify({'success': True, 'files': [], 'count': 0})
    
    files = [f.name for f in mixed_dir.iterdir() 
             if f.is_file() and f.suffix.lower() in {'.jpg', '.jpeg', '.png', '.webp', '.gif'}]
    
    return jsonify({
        'success': True,
        'files': files,  # 返回全部
        'count': len(files)
    })

@app.route('/api/clear_workspace', methods=['POST'])
def clear_workspace():
    """清空所有工作区文件（原图、效果图、混杂）"""
    try:
        dirs_to_clean = [
            BASE_PATH / '处理后原图',
            BASE_PATH / '处理后效果图',
            BASE_PATH / 'mixed_uploads'
        ]
        
        count = 0
        for d in dirs_to_clean:
            if d.exists():
                for f in d.iterdir():
                    if f.is_file():
                        f.unlink()
                        count += 1
                        
        return jsonify({'success': True, 'message': f'已清理 {count} 个文件'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/mixed_uploads/<path:filename>')
def serve_mixed_uploads(filename):
    """提供 mixed_uploads 目录的静态文件"""
    from urllib.parse import unquote
    filename = unquote(filename)
    return send_from_directory(BASE_PATH / 'mixed_uploads', filename)



@app.route('/api/run_match_stream')
def run_match_stream():
    """使用SSE流式运行匹配算法（支持V4/V7）"""
    from flask import Response
    import subprocess
    import sys
    import os
    import json
    import traceback

    # 算法统一锁定为 v8 复合平衡算法
    # algorithm = request.args.get('algorithm', 'v8') 
    algorithm = 'v8' 
    print(f"🧠 [V8] 匹配任务启动 (锁定复合算法)")

    def generate():
        try:
            # 1. 检查是否有混杂图片需要分类
            mixed_dir = BASE_PATH / 'mixed_uploads'
            classify_script = BASE_PATH / 'auto_classify.py'
            
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            # 配置 HuggingFace 国内镜像，解决连接不畅/下载慢的问题
            env['HF_ENDPOINT'] = 'https://hf-mirror.com'

            if mixed_dir.exists() and any(mixed_dir.iterdir()):
                yield f"data: {json.dumps({'message': '正在自动分类混杂图片...', 'progress': 5}, ensure_ascii=False)}\n\n"
                
                # 运行分类脚本
                proc_cls = subprocess.Popen(
                    [sys.executable, '-u', str(classify_script)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    cwd=str(BASE_PATH),
                    env=env,
                    encoding='utf-8',
                    errors='replace',
                    bufsize=1
                )
                
                for line in proc_cls.stdout:
                    line = line.strip()
                    if line:
                        yield f"data: {json.dumps({'message': f'分类: {line}', 'progress': 5}, ensure_ascii=False)}\n\n"
                
                proc_cls.wait()
                yield f"data: {json.dumps({'message': '分类完成，开始匹配...', 'progress': 10}, ensure_ascii=False)}\n\n"
                
            
            # 2. 准备任务输出目录
            task_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_dir = BASE_PATH / 'output_results' / task_id
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # 获取前端选择的算法，默认为 clip (V4)
            # algorithm 变量已在外部获取
            
            if algorithm == 'glm':
                print("🚀 使用智谱 GLM-4V 拼图识别 (V7)")
                script_path = BASE_PATH / 'auto_match_v7.py'
            elif algorithm == 'v8':
                print("🧠 使用 V8 Omni-Matcher 复合算法")
                script_path = BASE_PATH / 'auto_match_v8.py'
            else:
                print("🤖 使用本地 CLIP 模型 (V4)")
                script_path = BASE_PATH / 'auto_match_v4.py'
            
            if not script_path.exists():
                yield f"data: {json.dumps({'error': f'脚本不存在: {script_path}'})}\n\n"
                return
                
            process = subprocess.Popen(
                [sys.executable, '-u', str(script_path), '--output-dir', str(output_dir)],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                cwd=str(BASE_PATH),
                env=env,
                encoding='utf-8',
                errors='replace',
                bufsize=1
            )

            for line in process.stdout:
                line = line.strip()
                if line:
                    # 解析进度信息
                    progress = 0
                    if '提取原图特征' in line: progress = 20
                    elif '提取效果图特征' in line: progress = 50
                    elif '/' in line and ']' in line: # 处理进度条 [1/50]
                         try:
                             parts = line.split(']')[0].split('[')[1].split('/')
                             current = int(parts[0])
                             total = int(parts[1])
                             # 分配 10-80% 的进度给特征提取
                             base = 20 if '原图' in line or current/total < 0.5 else 50
                             progress = base + int((current / total) * 30)
                         except: pass
                    elif '计算相似度矩阵' in line: progress = 80
                    elif '匈牙利算法' in line: progress = 90
                    elif '结果已保存' in line: progress = 100
                    
                    yield f"data: {json.dumps({'message': line, 'progress': progress}, ensure_ascii=False)}\n\n"

            process.wait()
            
            if process.returncode == 0:
                # 结果文件路径
                result_file = f"{task_id}/matched_pairs.json"
                yield f"data: {json.dumps({'done': True, 'result_file': result_file})}\n\n"
            else:
                yield f"data: {json.dumps({'error': '匹配脚本执行失败，请检查控制台日志'})}\n\n"
                
        except Exception as e:
            traceback.print_exc()
            yield f"data: {json.dumps({'error': f'服务器内部错误: {str(e)}'}, ensure_ascii=False)}\n\n"

    return Response(generate(), mimetype='text/event-stream')

    return Response(generate(), mimetype='text/event-stream')


# 废弃旧的 run_match 接口
@app.route('/api/run_match', methods=['POST'])
def run_match():
    return jsonify({'success': False, 'error': '请使用流式接口 /api/run_match_stream'}), 410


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

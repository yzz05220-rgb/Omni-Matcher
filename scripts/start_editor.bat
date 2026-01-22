@echo off
chcp 65001 > nul
echo ====================================
echo   拖拽式配对工具 - 一键启动
echo ====================================
echo.

REM 检查Flask是否安装
python -c "import flask" 2>nul
if errorlevel 1 (
    echo [!] Flask未安装，正在安装...
    pip install flask -i https://pypi.tuna.tsinghua.edu.cn/simple
    echo.
)

REM 生成文件列表
echo [1/3] 生成图片文件列表...
python generate_filelist.py
echo.

REM 运行自动匹配（如果还没有运行）
if not exist "matched_pairs_auto_50_pairs.json" (
    echo [2/3] 运行自动匹配...
    python auto_match.py
    echo.
) else (
    echo [2/3] 自动匹配结果已存在，跳过
    echo.
)

REM 启动Flask服务器
echo [3/3] 启动Web服务器...
echo.
echo ====================================
echo   服务器已启动！
echo.
echo   访问地址:
echo   http://127.0.0.1:8080/drag_match.html
echo.
echo   或使用旧版编辑器:
echo   http://127.0.0.1:8080/match_editor.html
echo.
echo   按 Ctrl+C 停止服务器
echo ====================================
echo.

python app_server.py

pause

@echo off
chcp 65001 > nul
echo ====================================
echo   图片配对工具启动器
echo ====================================
echo.

REM 生成文件列表
echo [1/3] 生成图片文件列表...
python generate_filelist.py
echo.

REM 启动HTTP服务器
echo [2/3] 启动HTTP服务器...
start python -m http.server 8080 --bind 127.0.0.1
timeout /t 2 > nul

REM 打开浏览器
echo [3/3] 打开配对界面...
start http://127.0.0.1:8080/matcher.html

echo.
echo ====================================
echo   配对工具已启动！
echo   浏览器应该会自动打开
echo   如果没有打开，请手动访问:
echo   http://127.0.0.1:8080/matcher.html
echo ====================================
echo.
echo 按任意键退出此窗口（服务器将继续运行）...
pause > nul

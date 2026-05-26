@echo off
chcp 65001 >nul
echo ========================================
echo   沪少征服录 - 启动脚本
echo ========================================
echo.

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

:: 检查Node
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Node.js，请先安装Node.js 14+
    pause
    exit /b 1
)

echo [1/3] 安装后端依赖...
cd /d "%~dp0backend"
pip install -r requirements.txt -q
if errorlevel 1 (
    echo [错误] 后端依赖安装失败
    pause
    exit /b 1
)

echo [2/3] 安装前端依赖...
cd /d "%~dp0frontend"
call npm install 2>nul
if errorlevel 1 (
    echo [错误] 前端依赖安装失败
    pause
    exit /b 1
)

echo [3/3] 启动服务...
echo.

:: 启动后端
start "后端服务" cmd /c "cd /d %~dp0backend && python main.py"

:: 等待后端启动
echo 等待后端启动...
timeout /t 3 /nobreak >nul

:: 启动前端
cd /d "%~dp0frontend"
start "前端服务" cmd /c "npm run dev"

echo.
echo ========================================
echo   服务已启动！
echo   后端: http://localhost:8000
echo   前端: http://localhost:3000
echo ========================================
echo.
echo 按任意键打开浏览器...
pause >nul

start http://localhost:3000
@echo off
REM ===================================================================
REM Start script for Secure Medical Image Diagnosis System (Windows)
REM Integrates Backend (Python/FastAPI) + Frontend (React/Vite)
REM ===================================================================

echo.
echo ===================================================================
echo   🚀 SECURE MEDICAL IMAGE DIAGNOSIS SYSTEM - STARTUP (Windows)
echo ===================================================================
echo.

REM Check if Node.js is installed (for frontend)
where node >nul 2>nul
if errorlevel 1 (
    echo ⚠️  WARNING: Node.js not found!
    echo    Frontend will NOT be available.
    echo    Install Node.js from https://nodejs.org
    echo    Or manually run: cd frontend ^&^& npm install ^&^& npm run build
    echo.
)

REM Check if Python is installed
where python >nul 2>nul
if errorlevel 1 (
    echo ❌ ERROR: Python not found!
    echo    Install Python from https://www.python.org
    pause
    exit /b 1
)

REM ===================================================================
REM Step 1: Setup Frontend
REM ===================================================================
echo.
echo [1/3] Setting up Frontend...
echo -----------------------------------------------

if exist "frontend\" (
    if not exist "frontend\dist\" (
        echo 📦 Building frontend (this may take a moment)...
        cd frontend
        
        REM Check if node_modules exists
        if not exist "node_modules\" (
            echo Installing npm dependencies...
            call npm install
            if errorlevel 1 (
                echo ❌ npm install failed
                echo    Make sure Node.js is installed correctly
                pause
                exit /b 1
            )
        )
        
        REM Build frontend
        call npm run build
        if errorlevel 1 (
            echo ❌ Frontend build failed
            pause
            exit /b 1
        )
        
        cd ..
        echo ✅ Frontend built successfully
    ) else (
        echo ✅ Frontend already built
    )
    
    echo 📍 Web Interface: http://localhost:8000
) else (
    echo ⚠️  Warning: frontend folder not found
    echo    Web interface will not be available
)

REM ===================================================================
REM Step 2: Setup Backend
REM ===================================================================
echo.
echo [2/3] Setting up Backend...
echo -----------------------------------------------

REM Check if model exists
if not exist "model\pneumonia_model.h5" (
    if not exist "model\pneumonia_model_best.h5" (
        echo ⚠️  WARNING: Model files not found
        echo    Run COLAB_TRAINING_BEST.py to train the model first
        echo    Or download pre-trained model
        echo.
    )
)

REM Create necessary directories
echo Creating required directories...
if not exist "secure_storage\original" mkdir secure_storage\original
if not exist "secure_storage\watermarked" mkdir secure_storage\watermarked
if not exist "secure_storage\archive" mkdir secure_storage\archive

REM Check if requirements are installed
echo Verifying Python dependencies...
python -c "import fastapi" >nul 2>&1
if errorlevel 1 (
    echo 📦 Installing Python dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ Failed to install dependencies
        pause
        exit /b 1
    )
)

echo ✅ Backend ready
echo 📚 API Documentation: http://localhost:8000/docs

REM ===================================================================
REM Step 3: Start Server
REM ===================================================================
echo.
echo [3/3] Starting API Server...
echo -----------------------------------------------
echo.
echo ===================================================================
echo ✅ READY TO GO!
echo ===================================================================
echo.
echo 🌐 Web Interface: http://localhost:8000
echo 📚 API Docs:      http://localhost:8000/docs
echo 💪 API Health:    http://localhost:8000/health
echo.
echo Press Ctrl+C to stop the server
echo.
echo ===================================================================
echo.

REM Start the backend server
python main.py

REM Keep window open if server exits unexpectedly
echo.
echo ❌ Server stopped unexpectedly
pause

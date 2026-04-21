#!/bin/bash
# ===================================================================
# Start script for Secure Medical Image Diagnosis System (Unix/Linux)
# Integrates Backend (Python/FastAPI) + Frontend (React/Vite)
# ===================================================================

echo ""
echo "==================================================================="
echo "  🚀 SECURE MEDICAL IMAGE DIAGNOSIS SYSTEM - STARTUP (Unix/Linux)"
echo "==================================================================="
echo ""

# Check if Node.js is installed (for frontend)
if ! command -v node &> /dev/null; then
    echo "⚠️  WARNING: Node.js not found!"
    echo "   Frontend will NOT be available."
    echo "   Install Node.js from https://nodejs.org"
    echo "   Or manually run: cd frontend && npm install && npm run build"
    echo ""
fi

# Check if Python is installed
if ! command -v python &> /dev/null && ! command -v python3 &> /dev/null; then
    echo "❌ ERROR: Python not found!"
    echo "   Install Python 3 from https://www.python.org"
    exit 1
fi

# Use python3 if python is not available
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
else
    PYTHON_CMD="python"
fi

# ===================================================================
# Step 1: Setup Frontend
# ===================================================================
echo ""
echo "[1/3] Setting up Frontend..."
echo "-----------------------------------------------"

if [ -d "frontend" ]; then
    if [ ! -d "frontend/dist" ]; then
        echo "📦 Building frontend (this may take a moment)..."
        cd frontend
        
        # Check if node_modules exists
        if [ ! -d "node_modules" ]; then
            echo "Installing npm dependencies..."
            npm install
            if [ $? -ne 0 ]; then
                echo "❌ npm install failed"
                echo "   Make sure Node.js is installed correctly"
                exit 1
            fi
        fi
        
        # Build frontend
        npm run build
        if [ $? -ne 0 ]; then
            echo "❌ Frontend build failed"
            exit 1
        fi
        
        cd ..
        echo "✅ Frontend built successfully"
    else
        echo "✅ Frontend already built"
    fi
    
    echo "📍 Web Interface: http://localhost:8000"
else
    echo "⚠️  Warning: frontend folder not found"
    echo "   Web interface will not be available"
fi

# ===================================================================
# Step 2: Setup Backend
# ===================================================================
echo ""
echo "[2/3] Setting up Backend..."
echo "-----------------------------------------------"

# Check if model exists
if [ ! -f "model/pneumonia_model.h5" ] && [ ! -f "model/pneumonia_model_best.h5" ]; then
    echo "⚠️  WARNING: Model files not found"
    echo "   Run COLAB_TRAINING_BEST.py to train the model first"
    echo "   Or download pre-trained model"
    echo ""
fi

# Create necessary directories
echo "Creating required directories..."
mkdir -p secure_storage/original
mkdir -p secure_storage/watermarked
mkdir -p secure_storage/archive

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    $PYTHON_CMD -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if requirements are installed
echo "Verifying Python dependencies..."
$PYTHON_CMD -c "import fastapi" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📦 Installing Python dependencies..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install dependencies"
        exit 1
    fi
fi

echo "✅ Backend ready"
echo "📚 API Documentation: http://localhost:8000/docs"

# ===================================================================
# Step 3: Start Server
# ===================================================================
echo ""
echo "[3/3] Starting API Server..."
echo "-----------------------------------------------"
echo ""
echo "==================================================================="
echo "✅ READY TO GO!"
echo "==================================================================="
echo ""
echo "🌐 Web Interface: http://localhost:8000"
echo "📚 API Docs:      http://localhost:8000/docs"
echo "💪 API Health:    http://localhost:8000/health"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""
echo "==================================================================="
echo ""

# Start the backend server
python main.py

# End of script
echo ""
echo "❌ Server stopped"

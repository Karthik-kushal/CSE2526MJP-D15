# 🚀 Frontend & Backend Integration - Quick Start

## ✅ What You Need to Do

The frontend and backend are **now fully integrated**! Here's how to get started:

### Prerequisites
- **Node.js & npm** - [Download here](https://nodejs.org)
- **Python 3.8+** - [Download here](https://www.python.org)

### 3 Simple Steps

#### 1️⃣ **Build the Frontend**
```bash
cd frontend
npm install
npm run build
cd ..
```

#### 2️⃣ **Install Python Dependencies**
```bash
pip install -r requirements.txt
```

#### 3️⃣ **Start the Server**

**Windows:**
```bash
start.bat
```

**Mac/Linux:**
```bash
chmod +x start.sh
./start.sh
```

**Or manually:**
```bash
python main.py
```

### 🎉 You're Done!

Visit: **http://localhost:8000**

---

## 📋 What's Integrated

### Frontend (React + TypeScript + Vite)
- ✅ User Registration & Login
- ✅ Image Upload with Watermarking
- ✅ Image Gallery & Metadata
- ✅ AI Diagnosis (Pneumonia Detection)
- ✅ Watermark Verification
- ✅ Role-Based Access Control

### Backend (FastAPI + Python)
- ✅ REST API with all endpoints
- ✅ JWT Authentication
- ✅ Image Watermarking & Encryption
- ✅ Secure Storage
- ✅ AI Model Integration
- ✅ CORS enabled for frontend

### Integration Features
- ✅ Frontend served directly from backend at `/`
- ✅ API available at `/api` endpoints (or root for API routes)
- ✅ Built-in Swagger UI at `/docs`
- ✅ Automatic frontend build in startup scripts
- ✅ Single port (8000) for everything

---

## 📞 Troubleshooting

### "Frontend not loading"
- Make sure you ran: `cd frontend && npm install && npm run build`
- Restart the server

### "API returning 404"
- Frontend is not built - see above
- Or the API route doesn't exist - check `/docs` for available endpoints

### "Cannot connect to backend"
- Make sure `python main.py` is running
- Check that port 8000 is not blocked by firewall

### "npm is not recognized"
- Install Node.js from https://nodejs.org
- Restart your terminal after installation

### "Python is not recognized"
- Install Python from https://www.python.org
- Make sure "Add Python to PATH" is checked during installation
- Restart your terminal after installation

---

## 🔗 Important URLs

| URL | Purpose |
|-----|---------|
| http://localhost:8000 | 🖥️ Main Web Interface |
| http://localhost:8000/docs | 📚 API Documentation |
| http://localhost:8000/health | 💪 Health Check |
| http://localhost:8000/info | ℹ️ System Info |

---

## 📁 Project Structure After Integration

```
project/
├── main.py                    ← Backend (serves everything)
├── frontend/                  ← Frontend (React app)
│   ├── src/                  ← React source code
│   ├── dist/                 ← Built frontend (created after npm run build)
│   ├── package.json
│   └── vite.config.ts
├── access_control/           ← Auth system
├── storage/                  ← File storage
├── watermarking/             ← Image watermarking
├── model/                    ← ML models
└── secure_storage/           ← Encrypted storage
```

---

## 🎓 Testing the Integration

### 1. Open the Web Interface
Visit: http://localhost:8000

### 2. Register a New User
- Click "Don't have an account?"
- Fill in the form (choose any role)
- Submit

### 3. Login
- Use the credentials you just created
- You'll be taken to the dashboard

### 4. Upload an Image
- Click "Upload Image"
- Select a medical image (JPG/PNG)
- Click upload
- Image will be watermarked and encrypted

### 5. Test AI Diagnosis
- Click on an uploaded image
- Click "Run Diagnosis"
- See the AI result

---

## 🔒 Security Features

✅ **Authentication**: JWT tokens with 24-hour expiration
✅ **Encryption**: AES-128 for stored images
✅ **Watermarking**: DWT-based invisible watermark
✅ **Access Control**: Role-based permissions
✅ **Audit Logging**: Track all image access

---

## 📚 Next Steps

1. **Build and run**: Follow the "3 Simple Steps" above
2. **Explore the API**: Visit http://localhost:8000/docs
3. **Test the features**: Use the web interface
4. **Deploy**: Use Docker or deploy to cloud (see INTEGRATION_GUIDE.md)

---

## 📖 For More Details

See **INTEGRATION_GUIDE.md** for:
- In-depth setup instructions
- Development vs. Production modes
- API endpoint documentation
- Troubleshooting guide
- Deployment instructions

---

**Status**: ✅ **READY TO USE**

Happy coding! 🎉

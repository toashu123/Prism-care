# PrismCare Quick Start Guide

## 🚀 Easiest Way - Use Startup Script

Just double-click or run:
```powershell
.\backend\start_prismcare.ps1
```

This will automatically start all 4 required services in separate windows!

---

## 📋 Manual Start (If Script Doesn't Work)

### Terminal 1: MongoDB
```powershell
mongod
```

### Terminal 2: Mock ABDM Server
```powershell
cd a:\Final_Year_Project\Project\backend
python mock_abdm_server.py
```

### Terminal 3: Main API Server
```powershell
cd a:\Final_Year_Project\Project\backend
python app.py
```

### Terminal 4: Frontend
```powershell
cd a:\Final_Year_Project\Project\frontend
npm run dev
```

---

## 🌐 Access the Application

Open browser to: **http://localhost:5173**

---

## 🧪 Test Features

### 1. Drug Interaction Check
- Go to **Doctor Dashboard**
- Enter ABHA ID: `ABHA001`
- Prescribe: `Aspirin`
- ✅ Should show **HIGH RISK** alert (patient on Warfarin)

### 2. Medical Report Upload
- Go to **Patient Dashboard**
- Login: `ABHA001`
- Upload a prescription image
- ✅ See **layman's explanation**

### 3. Doctor View Reports
- Go to **Doctor Dashboard**
- Load patient: `ABHA001`
- ✅ See **Medical Reports** section with **medical terminology**

---

## 🛑 Stop All Services

Close all terminal windows or press `Ctrl+C` in each terminal.

---

## ⚙️ First Time Setup

```powershell
# Backend dependencies
cd a:\Final_Year_Project\Project\backend
pip install -r requirements.txt

# Frontend dependencies
cd a:\Final_Year_Project\Project\frontend
npm install

# Update .env file
# Add your GEMINI_API_KEY
```

---

## 🔧 Troubleshooting

**MongoDB won't start?**
- Install MongoDB: `winget install MongoDB.Server`
- Or download from: https://www.mongodb.com/try/download/community

**Port already in use?**
```powershell
# Find process using port 5000
netstat -ano | findstr :5000
# Kill it
taskkill /PID <PID> /F
```

**Frontend won't start?**
```powershell
# Delete node_modules and reinstall
cd frontend
Remove-Item -Recurse -Force node_modules
npm install
```

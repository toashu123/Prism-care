# PrismCare Project Startup Script
# This script starts all required services in separate terminals

Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 59) -ForegroundColor Cyan
Write-Host "🚀 Starting PrismCare Project" -ForegroundColor Green
Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 59) -ForegroundColor Cyan

# Check if MongoDB is running
Write-Host "`n📊 Checking MongoDB..." -ForegroundColor Yellow
$mongoRunning = Get-Process mongod -ErrorAction SilentlyContinue
if ($mongoRunning) {
    Write-Host "✅ MongoDB is already running" -ForegroundColor Green
} else {
    Write-Host "⚠️  MongoDB is not running. Starting it now..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "mongod"
    Start-Sleep -Seconds 3
}

# Start Mock ABDM Server
Write-Host "`n🏥 Starting Mock ABDM Server (Port 8080)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; python mock_abdm_server.py"
Start-Sleep -Seconds 2

# Start Main API Server
Write-Host "🔧 Starting Main API Server (Port 5000)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; python app.py"
Start-Sleep -Seconds 2

# Start Frontend
Write-Host "🎨 Starting Frontend (Port 5173)..." -ForegroundColor Yellow
$frontendPath = Join-Path (Split-Path $PSScriptRoot) "frontend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$frontendPath'; npm run dev"

Write-Host "`n" -NoNewline
Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 59) -ForegroundColor Cyan
Write-Host "✅ All services started!" -ForegroundColor Green
Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 59) -ForegroundColor Cyan

Write-Host "`n📋 Services Running:" -ForegroundColor Cyan
Write-Host "   1. MongoDB       - Port 27017" -ForegroundColor White
Write-Host "   2. ABDM Server   - http://localhost:8080" -ForegroundColor White
Write-Host "   3. API Server    - http://localhost:5000" -ForegroundColor White
Write-Host "   4. Frontend      - http://localhost:5173" -ForegroundColor White

Write-Host "`n🌐 Open your browser to: " -NoNewline -ForegroundColor Yellow
Write-Host "http://localhost:5173" -ForegroundColor Green

Write-Host "`n💡 Tip: Close all terminal windows to stop all services" -ForegroundColor Gray
Write-Host "`nPress any key to exit this window..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

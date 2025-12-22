# Logistics Neural Center - Setup Script
# Run this script to set up the project

Write-Host "🚀 Setting up Logistics Neural Center..." -ForegroundColor Cyan

# Navigate to project directory
$projectPath = "c:\Users\sandip.paul\OneDrive - CEPTES SOFTWARE PRIVATE LIMITED\Personal\AI_learning\Project_Unified_Logistics_Intelligence"
Set-Location $projectPath

# Check if virtual environment exists
if (-Not (Test-Path "venv")) {
    Write-Host "📦 Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate virtual environment
Write-Host "🔧 Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Upgrade pip
Write-Host "⬆️  Upgrading pip..." -ForegroundColor Yellow
& .\venv\Scripts\python.exe -m pip install --upgrade pip

# Install dependencies
Write-Host "📚 Installing dependencies from requirements.txt..." -ForegroundColor Yellow
& .\venv\Scripts\pip.exe install -r requirements.txt

Write-Host ""
Write-Host "✅ Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "To run the application:" -ForegroundColor Cyan
Write-Host "  .\venv\Scripts\streamlit.exe run app.py" -ForegroundColor White
Write-Host ""

# 🚀 AI SDLC Automator

Intelligent incident detection and analysis platform for automated SDLC operations.

## 🎯 Overview

The AI SDLC Automator is a microservices-based platform that automatically detects, analyzes, and provides insights for application incidents.

**Two Main Services:**
1. **AI Incident Assistant** (Port 8000): Monitors logs, detects error patterns, creates incidents
2. **AI Analysis Service** (Port 8001): Provides AI-powered root cause analysis and fix suggestions

---

## ⚡ Quick Start - ONE COMMAND!

### Prerequisites
- Python 3.10+
- Docker Desktop installed

### Start Everything
```powershell
.\start-services.ps1
```
**OR**
```powershell
.\run.ps1
```
**OR double-click:** `run.bat`

### Stop Everything
```powershell
.\stop-services.ps1
```

### Access Services
- **Incident Assistant API**: http://127.0.0.1:8000/docs
- **AI Analysis API**: http://127.0.0.1:8001/docs

**What happens automatically:**
- ✅ Starts Docker Desktop if needed
- ✅ Creates/starts PostgreSQL container  
- ✅ Initializes database
- ✅ Creates virtual environments
- ✅ Installs all dependencies
- ✅ Starts both microservices in separate windows

---

## 🏗️ Architecture

```
AI-SDLC-Automator/
├── start-services.ps1      # Main startup script (auto-starts everything)
├── stop-services.ps1       # Stop all services
├── run.ps1                 # Shorthand launcher
├── run.bat                 # Batch file for double-click
├── docker-compose.yml      # Database configuration
│
├── ai-incident-assistant/  # Port 8000 - Incident Management
│   ├── main.py            # FastAPI app with background worker
│   ├── models.py          # SQLAlchemy database models
│   ├── database.py        # Database configuration
│   ├── rebuild_db.py      # Database setup script
│   ├── test_detection.py  # Test script
│   ├── crud/              # Database operations
│   ├── routers/           # API endpoints
│   ├── schemas/           # Pydantic models
│   └── services/
│       ├── detection_engine.py  # Auto-incident detection
│       └── ai_integration.py    # AI service integration
│
└── ai-analysis-service/   # Port 8001 - AI Analysis
    ├── main.py            # FastAPI app
    ├── test_ai_service.py # Test script
    ├── services/
    │   ├── ai_analyzer.py      # AI analysis logic
    │   └── context_generator.py # Context generation
    └── schemas/           # Request/response models
```

---

## 🔄 How It Works

### 1️⃣ Log Ingestion
Applications send error logs via REST API:
```json
POST http://127.0.0.1:8000/logs/
{
  "message": "Database connection timeout",
  "log_level": "ERROR",
  "endpoint": "/api/checkout"
}
```

### 2️⃣ Automatic Detection
Background worker runs every 30 seconds:
- Queries logs from last 2 minutes
- Groups errors by endpoint
- Checks threshold (20 errors)
- Creates incident if threshold exceeded
- Prevents duplicate incidents

### 3️⃣ AI Analysis (Automatic)
When incident is created:
- Detection engine calls AI Analysis Service
- AI analyzes logs and patterns
- Identifies root cause
- Suggests fix steps
- Updates incident with insights

### 4️⃣ Incident Management
View and manage incidents:
```json
GET http://127.0.0.1:8000/incidents/
{
  "total": 1,
  "incidents": [
    {
      "id": 1,
      "title": "High error rate on /api/checkout",
      "status": "open",
      "severity": "high",
      "ai_summary": "Database connection pool exhaustion",
      "ai_root_cause": "Connection pool limit reached",
      "ai_suggested_fix": "1. Increase pool size\n2. Add timeouts",
      "ai_confidence": 0.85
    }
  ]
}
```

---

## 📚 API Endpoints

### AI Incident Assistant (Port 8000)
- `POST /logs/` - Create log entry
- `GET /incidents/` - List all incidents
- `GET /incidents/{id}` - Get incident details
- `PATCH /incidents/{id}` - Update incident status/severity
- `DELETE /incidents/{id}` - Delete incident
- `GET /health` - Health check

**API Docs:** http://127.0.0.1:8000/docs

### AI Analysis Service (Port 8001)
- `POST /analyze` - Analyze incident and get AI insights
- `POST /repositories/connect` - Connect to GitHub repo (just needs repo + token!)
- `GET /repositories/contexts` - List connected repositories
- `GET /health` - Health check
- `GET /models` - List available AI models

**API Docs:** http://127.0.0.1:8001/docs

---

## 🔗 Connect to GitHub Repository (Super Simple!)

Just need 3 things: **repo**, **token** (optional for public repos), and **branch** (optional, defaults to "main")

### Quick Test
```powershell
cd ai-analysis-service
.\test-repo-connect.ps1
```

### PowerShell Example
```powershell
$body = @{
    "repo" = "facebook/react"
    "token" = $null
    "branch" = "main"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8001/repositories/connect" -Method POST -Body $body -ContentType "application/json"
```

### Using Swagger UI (Easiest!)
1. Go to http://127.0.0.1:8001/docs
2. Find `POST /repositories/connect`
3. Click "Try it out"
4. Enter:
   ```json
   {
     "repo": "facebook/react",
     "token": null,
     "branch": "main"
   }
   ```
5. Click "Execute"

### With Your Own Repo (Private)
```json
{
  "repo": "yourusername/your-private-repo",
  "token": "ghp_your_github_token_here",
  "branch": "develop"
}
```

### Different Branch Examples
```json
{
  "repo": "microsoft/vscode",
  "token": null,
  "branch": "release/1.95"
}
```

**Or use full URL:**
```json
{
  "repo": "https://github.com/facebook/react",
  "token": null,
  "branch": "main"
}
```

---

## 🧪 Testing

### Test Incident Detection
```powershell
cd ai-incident-assistant
.\venv\Scripts\Activate.ps1
python test_detection.py
```

Creates 25 sample error logs and triggers automatic incident detection.

### Test AI Analysis
```powershell
cd ai-analysis-service
.\venv\Scripts\Activate.ps1
python test_ai_service.py
```

Tests AI analysis with various error scenarios.

---

## 🛠️ Manual Setup (Optional)

If you prefer manual control:

### 1. Start PostgreSQL
```powershell
docker-compose up -d
```

### 2. Setup AI Incident Assistant
```powershell
cd ai-incident-assistant
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python rebuild_db.py
uvicorn main:app --reload --port 8000
```

### 3. Setup AI Analysis Service
```powershell
cd ai-analysis-service
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

---

## 🔧 Troubleshooting

### Port Already in Use
```powershell
# Find process using port
netstat -ano | findstr "8000"

# Kill process by PID
taskkill /PID <pid> /F
```

### Database Connection Issues
```powershell
# Check PostgreSQL status
docker ps

# View logs
docker logs postgres-incident

# Restart container
docker restart postgres-incident

# Rebuild database
cd ai-incident-assistant
.\venv\Scripts\Activate.ps1
python rebuild_db.py
```

### Docker Issues
```powershell
# Check if Docker is running
docker ps

# View all containers
docker ps -a

# Start Docker Desktop manually if auto-start fails
# (Search "Docker Desktop" in Start Menu)
```

### Clean Restart
```powershell
# Remove virtual environments
Remove-Item -Recurse -Force .\ai-incident-assistant\venv
Remove-Item -Recurse -Force .\ai-analysis-service\venv

# Run startup script again
.\start-services.ps1
```

---

## 📊 Database Schema

### Incidents Table
- `id` - Primary key
- `title` - Incident title
- `description` - Detailed description
- `status` - open/investigating/resolved
- `severity` - low/medium/high/critical
- `created_at` - Timestamp
- `updated_at` - Timestamp
- `ai_summary` - AI-generated summary
- `ai_root_cause` - AI-identified root cause
- `ai_suggested_fix` - AI-suggested fix steps
- `ai_confidence` - Confidence score (0-1)

### Logs Table
- `id` - Primary key
- `incident_id` - Foreign key to incidents
- `message` - Log message
- `log_level` - DEBUG/INFO/WARNING/ERROR/CRITICAL
- `endpoint` - API endpoint
- `timestamp` - When log was created

---

## 🚦 System Requirements

- **Python**: 3.10 or higher
- **Docker Desktop**: Latest version
- **RAM**: 4GB minimum
- **Disk Space**: 2GB minimum
- **OS**: Windows 10/11, macOS, Linux

---

## 📝 Configuration

### Environment Variables

Create `.env` files in each service directory if needed:

**ai-incident-assistant/.env:**
```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/incident_db
AI_ANALYSIS_SERVICE_URL=http://localhost:8001
DETECTION_INTERVAL=30
ERROR_THRESHOLD=20
```

**ai-analysis-service/.env:**
```env
# Optional: Configure AI models
OPENAI_API_KEY=your_key_here
AZURE_OPENAI_KEY=your_key_here
```

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

---

## 📄 License

This project is open source and available under the MIT License.

---

## 📞 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review API documentation at `/docs` endpoints
3. Check container logs: `docker logs postgres-incident`

---

## 🎉 Quick Reference

| Command | Purpose |
|---------|---------|
| `.\start-services.ps1` | Start everything |
| `.\run.ps1` | Shorthand for start |
| `.\stop-services.ps1` | Stop everything |
| `docker ps` | View running containers |
| `docker logs postgres-incident` | View database logs |
| `python test_detection.py` | Test incident detection |
| `python test_ai_service.py` | Test AI analysis |

**That's all you need to know! 🚀**

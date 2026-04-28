"""
AI Analysis Service
------------------
FastAPI application for AI-powered incident analysis.

This service analyzes incidents and provides:
- Root cause analysis
- Suggested fixes
- Confidence scores

Run with: uvicorn main:app --reload --port 8001
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime

from core.config import get_settings
from core.logging import setup_logging, get_logger
from schemas.analysis import AnalysisRequest, AnalysisResponse, HealthResponse
from schemas.repository import (
    RepositoryConnectRequest,
    RepositoryConnectResponse,
    ContextListResponse,
    AnalysisWithContextRequest
)
from services.ai_analyzer import get_analyzer
from services.github_service import get_github_service
from services.context_generator import get_context_generator

# Initialize configuration and logging
settings = get_settings()
setup_logging(settings.log_level)
logger = get_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title="AI Analysis Service",
    description="AI-powered incident analysis and root cause detection",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize analyzer
analyzer = get_analyzer()


@app.on_event("startup")
async def startup_event():
    """Application startup tasks"""
    logger.info("=" * 60)
    logger.info(f"🚀 {settings.service_name} starting up")
    logger.info(f"📊 AI Model: {settings.ai_model}")
    logger.info(f"🔧 Log Level: {settings.log_level}")
    logger.info(f"🌐 Port: {settings.service_port}")
    logger.info("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown tasks"""
    logger.info(f"👋 {settings.service_name} shutting down")


@app.get("/", tags=["General"])
async def root():
    """Root endpoint"""
    return {
        "service": settings.service_name,
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    """
    Health check endpoint
    
    Returns service status and configuration
    """
    return HealthResponse(
        status="healthy",
        service=settings.service_name,
        timestamp=datetime.now().isoformat(),
        ai_model=settings.ai_model
    )


@app.post("/analyze", response_model=AnalysisResponse, tags=["Analysis"])
async def analyze_incident(request: AnalysisRequest):
    """
    Analyze an incident and provide AI-powered insights
    
    This endpoint:
    1. Receives incident data and error logs
    2. Analyzes patterns and error messages
    3. Identifies root cause
    4. Suggests fix steps
    5. Returns confidence score
    
    Args:
        request: AnalysisRequest containing incident details and logs
        
    Returns:
        AnalysisResponse with summary, root cause, and suggested fix
        
    Raises:
        HTTPException: If analysis fails
    """
    try:
        logger.info(f"📥 Received analysis request for incident #{request.incident_id}")
        logger.debug(f"Title: {request.incident_title}")
        logger.debug(f"Logs: {len(request.logs)}")
        
        # Validate input
        if not request.logs:
            raise HTTPException(
                status_code=400,
                detail="At least one log entry is required for analysis"
            )
        
        # Perform analysis
        result = await analyzer.analyze_incident(
            incident_id=request.incident_id,
            incident_title=request.incident_title,
            incident_description=request.incident_description or "",
            logs=request.logs
        )
        
        logger.info(f"✅ Analysis complete for incident #{request.incident_id}")
        logger.info(f"   Summary: {result.summary[:100]}...")
        logger.info(f"   Confidence: {result.confidence:.2f}")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Analysis failed for incident #{request.incident_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


@app.get("/models", tags=["General"])
async def list_models():
    """
    List available AI models
    
    Returns information about supported AI backends
    """
    return {
        "current_model": settings.ai_model,
        "available_models": [
            {
                "name": "mock",
                "description": "Rule-based mock analysis",
                "status": "available",
                "requires_api_key": False
            },
            {
                "name": "openai",
                "description": "OpenAI GPT-4 analysis",
                "status": "available" if settings.openai_api_key else "requires_api_key",
                "requires_api_key": True
            },
            {
                "name": "azure",
                "description": "Azure OpenAI analysis",
                "status": "available" if settings.azure_openai_key else "requires_api_key",
                "requires_api_key": True
            }
        ]
    }


@app.post("/repositories/connect", response_model=RepositoryConnectResponse, tags=["Repository"])
async def connect_repository(request: RepositoryConnectRequest):
    """
    Connect to a GitHub repository and generate code context
    
    Simple usage - just provide repo and optional token:
    {
        "repo": "facebook/react",
        "token": "ghp_your_token_optional"
    }
    
    Args:
        request: RepositoryConnectRequest with repo URL/name and optional token
        
    Returns:
        RepositoryConnectResponse with connection status and context file path
        
    Raises:
        HTTPException: If connection or context generation fails
    """
    try:
        # Parse repo URL to extract owner/repo
        repo_str = request.repo.strip()
        
        # Handle different formats:
        # - "owner/repo"
        # - "https://github.com/owner/repo"
        # - "https://github.com/owner/repo.git"
        if "github.com" in repo_str:
            # Extract from URL
            parts = repo_str.replace("https://", "").replace("http://", "").replace("github.com/", "").replace(".git", "").split("/")
            if len(parts) >= 2:
                owner, repo = parts[0], parts[1]
            else:
                raise HTTPException(status_code=400, detail="Invalid GitHub URL format")
        elif "/" in repo_str:
            # Already in "owner/repo" format
            parts = repo_str.split("/")
            if len(parts) != 2:
                raise HTTPException(status_code=400, detail="Invalid repo format. Use 'owner/repo' or GitHub URL")
            owner, repo = parts[0], parts[1]
        else:
            raise HTTPException(
                status_code=400,
                detail="Invalid repo format. Use 'owner/repo' (e.g., 'facebook/react') or full GitHub URL"
            )
        
        repo_name = f"{owner}/{repo}"
        logger.info(f"📦 Connecting to repository: {repo_name}")
        
        # Initialize GitHub service with token
        github_service = get_github_service(request.token)
        
        # Get repository info
        logger.info("Fetching repository info...")
        repo_info = await github_service.get_repository_info(owner, repo)
        
        # Download repository files
        logger.info(f"Downloading repository files (branch: {request.branch})...")
        files = await github_service.download_repository_files(
            owner=owner,
            repo=repo,
            branch=request.branch or "main",
            extensions=None,  # Include all file types
            max_files=5000  # Process up to 5000 files
        )
        
        if not files:
            raise HTTPException(
                status_code=404,
                detail=f"No files found in repository {repo_name}"
            )
        
        # Generate context markdown
        logger.info(f"Generating context for {len(files)} files...")
        context_gen = get_context_generator()
        context_file = context_gen.generate_context_markdown(
            repo_name=repo_name,
            repo_info=repo_info,
            files=files
        )
        
        logger.info(f"✅ Repository context generated: {context_file}")
        
        return RepositoryConnectResponse(
            repo_name=repo_name,
            status="success",
            files_processed=len(files),
            context_file=context_file,
            message=f"Successfully generated context for {repo_name} with {len(files)} files"
        )
        
    except ValueError as e:
        logger.error(f"❌ Repository connection failed: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Context generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate context: {str(e)}"
        )


@app.get("/repositories/contexts", response_model=ContextListResponse, tags=["Repository"])
async def list_repository_contexts():
    """
    List all available repository contexts
    
    Returns information about all stored code context files
    """
    try:
        context_gen = get_context_generator()
        contexts = context_gen.list_contexts()
        
        logger.info(f"📋 Found {len(contexts)} repository contexts")
        
        return ContextListResponse(
            total=len(contexts),
            contexts=contexts
        )
        
    except Exception as e:
        logger.error(f"❌ Failed to list contexts: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list contexts: {str(e)}"
        )


@app.delete("/repositories/{owner}/{repo}", tags=["Repository"])
async def delete_repository_context(owner: str, repo: str):
    """
    Delete a repository context
    
    Args:
        owner: Repository owner
        repo: Repository name
        
    Returns:
        Deletion status message
    """
    try:
        repo_name = f"{owner}/{repo}"
        logger.info(f"🗑️ Deleting context for {repo_name}")
        
        context_gen = get_context_generator()
        deleted = context_gen.delete_context(repo_name)
        
        if not deleted:
            raise HTTPException(
                status_code=404,
                detail=f"Context not found for {repo_name}"
            )
        
        logger.info(f"✅ Context deleted for {repo_name}")
        
        return {
            "status": "success",
            "message": f"Context deleted for {repo_name}"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to delete context: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete context: {str(e)}"
        )


@app.post("/analyze-with-context", response_model=AnalysisResponse, tags=["Analysis"])
async def analyze_incident_with_context(request: AnalysisWithContextRequest):
    """
    Analyze an incident with repository code context
    
    This endpoint performs AI analysis using code context from a repository.
    The analysis will reference specific files and code sections when suggesting fixes.
    
    Args:
        request: AnalysisWithContextRequest with incident details and repo name
        
    Returns:
        AnalysisResponse with code-aware suggestions
        
    Raises:
        HTTPException: If analysis fails or context not found
    """
    try:
        logger.info(f"📥 Received context-aware analysis request for incident #{request.incident_id}")
        
        if request.repo_name:
            logger.info(f"   Using code context from: {request.repo_name}")
            
            # Verify context exists
            context_gen = get_context_generator()
            context = context_gen.load_context(request.repo_name)
            
            if not context:
                raise HTTPException(
                    status_code=404,
                    detail=f"Context not found for repository {request.repo_name}. Please connect the repository first using /repositories/connect"
                )
        
        # Validate input
        if not request.logs:
            raise HTTPException(
                status_code=400,
                detail="At least one log entry is required for analysis"
            )
        
        # Perform analysis with context
        result = await analyzer.analyze_incident(
            incident_id=request.incident_id,
            incident_title=request.incident_title,
            incident_description=request.incident_description or "",
            logs=request.logs,
            repo_name=request.repo_name  # Pass repo_name to use code context
        )
        
        logger.info(f"✅ Context-aware analysis complete for incident #{request.incident_id}")
        logger.info(f"   Summary: {result.summary[:100]}...")
        logger.info(f"   Confidence: {result.confidence:.2f}")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Analysis failed for incident #{request.incident_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.service_port,
        reload=True,
        log_level=settings.log_level.lower()
    )

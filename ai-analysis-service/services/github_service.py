"""
GitHub Integration Service
--------------------------
Service for connecting to GitHub repositories and fetching code.
"""

import httpx
from typing import Dict, List, Optional, Any
from core.logging import get_logger
from core.config import get_settings

logger = get_logger(__name__)
settings = get_settings()


class GitHubService:
    """GitHub API integration for repository access"""
    
    def __init__(self, github_token: Optional[str] = None):
        """
        Initialize GitHub service
        
        Args:
            github_token: GitHub personal access token (optional for public repos)
        """
        self.base_url = "https://api.github.com"
        self.github_token = github_token
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "AI-SDLC-Automator"
        }
        
        if self.github_token:
            self.headers["Authorization"] = f"token {self.github_token}"
        
        logger.info("GitHub service initialized")
    
    async def get_repository_info(self, owner: str, repo: str) -> Dict[str, Any]:
        """
        Get repository information
        
        Args:
            owner: Repository owner (username or organization)
            repo: Repository name
            
        Returns:
            Repository metadata
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/repos/{owner}/{repo}",
                    headers=self.headers,
                    timeout=30
                )
                response.raise_for_status()
                data = response.json()
                
                logger.info(f"Retrieved info for {owner}/{repo}")
                return {
                    "name": data["name"],
                    "full_name": data["full_name"],
                    "description": data.get("description", ""),
                    "language": data.get("language", ""),
                    "default_branch": data["default_branch"],
                    "size": data["size"],
                    "created_at": data["created_at"],
                    "updated_at": data["updated_at"]
                }
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                logger.error(f"Repository {owner}/{repo} not found")
                raise ValueError(f"Repository {owner}/{repo} not found")
            elif e.response.status_code == 401:
                logger.error("GitHub authentication failed")
                raise ValueError("Invalid GitHub token")
            else:
                logger.error(f"GitHub API error: {e}")
                raise
        except Exception as e:
            logger.error(f"Error fetching repository info: {e}")
            raise
    
    async def get_repository_structure(
        self,
        owner: str,
        repo: str,
        branch: str = "main",
        path: str = ""
    ) -> List[Dict[str, Any]]:
        """
        Get repository file structure
        
        Args:
            owner: Repository owner
            repo: Repository name
            branch: Branch name (default: main)
            path: Path within repository (default: root)
            
        Returns:
            List of files and directories
        """
        try:
            async with httpx.AsyncClient() as client:
                url = f"{self.base_url}/repos/{owner}/{repo}/contents/{path}"
                params = {"ref": branch}
                
                response = await client.get(
                    url,
                    headers=self.headers,
                    params=params,
                    timeout=30
                )
                response.raise_for_status()
                data = response.json()
                
                # Handle single file response
                if isinstance(data, dict):
                    data = [data]
                
                files = []
                for item in data:
                    files.append({
                        "name": item["name"],
                        "path": item["path"],
                        "type": item["type"],  # file or dir
                        "size": item.get("size", 0),
                        "sha": item["sha"],
                        "url": item.get("download_url")
                    })
                
                logger.debug(f"Retrieved {len(files)} items from {owner}/{repo}/{path}")
                return files
                
        except Exception as e:
            logger.error(f"Error fetching repository structure: {e}")
            raise
    
    async def get_file_content(
        self,
        owner: str,
        repo: str,
        file_path: str,
        branch: str = "main"
    ) -> str:
        """
        Get content of a specific file
        
        Args:
            owner: Repository owner
            repo: Repository name
            file_path: Path to file in repository
            branch: Branch name
            
        Returns:
            File content as string
        """
        try:
            async with httpx.AsyncClient() as client:
                url = f"{self.base_url}/repos/{owner}/{repo}/contents/{file_path}"
                params = {"ref": branch}
                
                response = await client.get(
                    url,
                    headers=self.headers,
                    params=params,
                    timeout=30
                )
                response.raise_for_status()
                data = response.json()
                
                # Decode base64 content
                import base64
                content = base64.b64decode(data["content"]).decode("utf-8")
                
                logger.debug(f"Retrieved content for {file_path} ({len(content)} chars)")
                return content
                
        except UnicodeDecodeError:
            logger.warning(f"Binary file detected: {file_path}")
            return f"[Binary file: {file_path}]"
        except Exception as e:
            logger.error(f"Error fetching file content: {e}")
            raise
    
    async def list_all_files(
        self,
        owner: str,
        repo: str,
        branch: str = "main",
        extensions: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Recursively list all files in repository
        
        Args:
            owner: Repository owner
            repo: Repository name
            branch: Branch name
            extensions: File extensions to include (e.g., ['.py', '.js'])
            
        Returns:
            List of all files
        """
        all_files = []
        
        async def traverse(path: str = ""):
            try:
                items = await self.get_repository_structure(owner, repo, branch, path)
                
                for item in items:
                    if item["type"] == "file":
                        # Filter by extension if specified
                        if extensions:
                            if any(item["name"].endswith(ext) for ext in extensions):
                                all_files.append(item)
                        else:
                            all_files.append(item)
                    elif item["type"] == "dir":
                        # Recursively traverse directories
                        await traverse(item["path"])
                        
            except Exception as e:
                logger.warning(f"Error traversing {path}: {e}")
        
        await traverse()
        logger.info(f"Found {len(all_files)} files in {owner}/{repo}")
        return all_files
    
    async def download_repository_files(
        self,
        owner: str,
        repo: str,
        branch: str = "main",
        extensions: Optional[List[str]] = None,
        max_files: int = 5000
    ) -> List[Dict[str, str]]:
        """
        Download repository files with content
        
        Args:
            owner: Repository owner
            repo: Repository name
            branch: Branch name
            extensions: File extensions to include
            max_files: Maximum number of files to download (default: 5000)
            
        Returns:
            List of files with content
        """
        try:
            # Get list of files
            files = await self.list_all_files(owner, repo, branch, extensions)
            
            if len(files) > max_files:
                logger.warning(f"Repository has {len(files)} files, limiting to {max_files}")
                files = files[:max_files]
            
            # Download content for each file
            files_with_content = []
            for file_info in files:
                try:
                    content = await self.get_file_content(
                        owner, repo, file_info["path"], branch
                    )
                    files_with_content.append({
                        "path": file_info["path"],
                        "name": file_info["name"],
                        "content": content,
                        "size": file_info["size"]
                    })
                except Exception as e:
                    logger.warning(f"Skipping {file_info['path']}: {e}")
            
            logger.info(f"Downloaded {len(files_with_content)} files from {owner}/{repo}")
            return files_with_content
            
        except Exception as e:
            logger.error(f"Error downloading repository files: {e}")
            raise


# Singleton instance
_github_service = None


def get_github_service(github_token: Optional[str] = None) -> GitHubService:
    """Get singleton GitHub service instance"""
    global _github_service
    if _github_service is None:
        _github_service = GitHubService(github_token)
    return _github_service

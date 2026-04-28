"""
Code Context Generator
---------------------
Generates markdown context files from repository code for AI analysis.
"""

import os
from typing import List, Dict, Optional
from datetime import datetime
from pathlib import Path
from core.logging import get_logger

logger = get_logger(__name__)


class ContextGenerator:
    """Generate code context markdown files from repository code"""
    
    def __init__(self, storage_dir: str = "context_storage"):
        """
        Initialize context generator
        
        Args:
            storage_dir: Directory to store context MD files
        """
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
        logger.info(f"Context generator initialized with storage: {storage_dir}")
    
    def generate_context_markdown(
        self,
        repo_name: str,
        repo_info: Dict,
        files: List[Dict[str, str]]
    ) -> str:
        """
        Generate comprehensive markdown context from repository files
        
        Args:
            repo_name: Repository name (owner/repo)
            repo_info: Repository metadata
            files: List of files with content
            
        Returns:
            Path to generated markdown file
        """
        try:
            logger.info(f"Generating context for {repo_name} ({len(files)} files)")
            
            # Build markdown content
            md_content = self._build_markdown_content(repo_name, repo_info, files)
            
            # Save to file
            file_path = self._save_context_file(repo_name, md_content)
            
            logger.info(f"Context file generated: {file_path} ({len(md_content)} chars)")
            return file_path
            
        except Exception as e:
            logger.error(f"Error generating context: {e}")
            raise
    
    def _build_markdown_content(
        self,
        repo_name: str,
        repo_info: Dict,
        files: List[Dict[str, str]]
    ) -> str:
        """Build the markdown content"""
        
        lines = []
        
        # Header
        lines.append(f"# Code Context: {repo_name}")
        lines.append("")
        lines.append(f"**Generated**: {datetime.now().isoformat()}")
        lines.append(f"**Repository**: {repo_info.get('full_name', repo_name)}")
        lines.append(f"**Description**: {repo_info.get('description', 'N/A')}")
        lines.append(f"**Language**: {repo_info.get('language', 'N/A')}")
        lines.append(f"**Branch**: {repo_info.get('default_branch', 'main')}")
        lines.append("")
        lines.append("---")
        lines.append("")
        
        # Table of Contents
        lines.append("## Table of Contents")
        lines.append("")
        
        # Group files by directory
        file_tree = self._build_file_tree(files)
        lines.extend(self._format_file_tree(file_tree))
        lines.append("")
        lines.append("---")
        lines.append("")
        
        # File Contents
        lines.append("## File Contents")
        lines.append("")
        
        for file in files:
            lines.append(f"### `{file['path']}`")
            lines.append("")
            
            # Add file metadata
            lines.append(f"**Size**: {file.get('size', 0)} bytes")
            lines.append("")
            
            # Detect language from extension
            ext = Path(file['path']).suffix.lstrip('.')
            lang = self._detect_language(ext)
            
            # Add code block
            lines.append(f"```{lang}")
            lines.append(file['content'])
            lines.append("```")
            lines.append("")
            lines.append("---")
            lines.append("")
        
        # Summary
        lines.append("## Repository Summary")
        lines.append("")
        lines.append(f"- **Total Files**: {len(files)}")
        lines.append(f"- **Total Lines**: {sum(len(f['content'].splitlines()) for f in files)}")
        
        # File type breakdown
        extensions = {}
        for file in files:
            ext = Path(file['path']).suffix or 'no extension'
            extensions[ext] = extensions.get(ext, 0) + 1
        
        lines.append(f"- **File Types**:")
        for ext, count in sorted(extensions.items(), key=lambda x: -x[1]):
            lines.append(f"  - {ext}: {count} files")
        
        lines.append("")
        
        return "\n".join(lines)
    
    def _build_file_tree(self, files: List[Dict[str, str]]) -> Dict:
        """Build directory tree structure"""
        tree = {}
        
        for file in files:
            parts = file['path'].split('/')
            current = tree
            
            for i, part in enumerate(parts):
                if i == len(parts) - 1:
                    # Leaf node (file)
                    if 'files' not in current:
                        current['files'] = []
                    current['files'].append(part)
                else:
                    # Directory node
                    if 'dirs' not in current:
                        current['dirs'] = {}
                    if part not in current['dirs']:
                        current['dirs'][part] = {}
                    current = current['dirs'][part]
        
        return tree
    
    def _format_file_tree(self, tree: Dict, prefix: str = "", is_last: bool = True) -> List[str]:
        """Format file tree as markdown list"""
        lines = []
        
        # Process directories
        if 'dirs' in tree:
            dir_items = list(tree['dirs'].items())
            for i, (name, subtree) in enumerate(dir_items):
                is_last_dir = (i == len(dir_items) - 1) and 'files' not in tree
                connector = "└── " if is_last_dir else "├── "
                lines.append(f"{prefix}{connector}📁 {name}/")
                
                extension = "    " if is_last_dir else "│   "
                lines.extend(
                    self._format_file_tree(subtree, prefix + extension, is_last_dir)
                )
        
        # Process files
        if 'files' in tree:
            for i, filename in enumerate(tree['files']):
                is_last_file = i == len(tree['files']) - 1
                connector = "└── " if is_last_file else "├── "
                lines.append(f"{prefix}{connector}📄 {filename}")
        
        return lines
    
    def _detect_language(self, extension: str) -> str:
        """Detect programming language from file extension"""
        lang_map = {
            'py': 'python',
            'js': 'javascript',
            'ts': 'typescript',
            'jsx': 'jsx',
            'tsx': 'tsx',
            'java': 'java',
            'c': 'c',
            'cpp': 'cpp',
            'cs': 'csharp',
            'go': 'go',
            'rs': 'rust',
            'rb': 'ruby',
            'php': 'php',
            'swift': 'swift',
            'kt': 'kotlin',
            'scala': 'scala',
            'sql': 'sql',
            'html': 'html',
            'css': 'css',
            'scss': 'scss',
            'json': 'json',
            'xml': 'xml',
            'yaml': 'yaml',
            'yml': 'yaml',
            'md': 'markdown',
            'sh': 'bash',
            'bash': 'bash',
            'dockerfile': 'dockerfile'
        }
        
        return lang_map.get(extension.lower(), extension)
    
    def _save_context_file(self, repo_name: str, content: str) -> str:
        """Save context to markdown file"""
        # Sanitize repo name for filename
        safe_name = repo_name.replace('/', '_')
        filename = f"{safe_name}_context.md"
        file_path = os.path.join(self.storage_dir, filename)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return file_path
    
    def load_context(self, repo_name: str) -> Optional[str]:
        """
        Load existing context file
        
        Args:
            repo_name: Repository name (owner/repo)
            
        Returns:
            Context content or None if not found
        """
        safe_name = repo_name.replace('/', '_')
        filename = f"{safe_name}_context.md"
        file_path = os.path.join(self.storage_dir, filename)
        
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            logger.info(f"Loaded context for {repo_name} ({len(content)} chars)")
            return content
        else:
            logger.warning(f"Context file not found for {repo_name}")
            return None
    
    def list_contexts(self) -> List[Dict[str, str]]:
        """
        List all available context files
        
        Returns:
            List of context file info
        """
        contexts = []
        
        if os.path.exists(self.storage_dir):
            for filename in os.listdir(self.storage_dir):
                if filename.endswith('_context.md'):
                    file_path = os.path.join(self.storage_dir, filename)
                    stat = os.stat(file_path)
                    
                    repo_name = filename.replace('_context.md', '').replace('_', '/')
                    
                    contexts.append({
                        "repo_name": repo_name,
                        "filename": filename,
                        "size": stat.st_size,
                        "created_at": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                        "updated_at": datetime.fromtimestamp(stat.st_mtime).isoformat()
                    })
        
        return contexts
    
    def delete_context(self, repo_name: str) -> bool:
        """
        Delete context file
        
        Args:
            repo_name: Repository name
            
        Returns:
            True if deleted, False if not found
        """
        safe_name = repo_name.replace('/', '_')
        filename = f"{safe_name}_context.md"
        file_path = os.path.join(self.storage_dir, filename)
        
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"Deleted context for {repo_name}")
            return True
        else:
            logger.warning(f"Context file not found for {repo_name}")
            return False


# Singleton instance
_context_generator = None


def get_context_generator() -> ContextGenerator:
    """Get singleton context generator instance"""
    global _context_generator
    if _context_generator is None:
        _context_generator = ContextGenerator()
    return _context_generator

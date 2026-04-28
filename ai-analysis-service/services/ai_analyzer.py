"""
AI Analyzer Service
------------------
Core AI analysis logic for incident root cause analysis and fix suggestions.
"""

import re
from typing import List, Dict, Tuple, Optional
from datetime import datetime
from core.config import get_settings
from core.logging import get_logger
from schemas.analysis import LogEntry, AnalysisResponse

logger = get_logger(__name__)
settings = get_settings()


class AIAnalyzer:
    """AI-powered incident analyzer"""
    
    def __init__(self):
        self.model = settings.ai_model
        self.temperature = settings.ai_temperature
        self.max_tokens = settings.ai_max_tokens
        logger.info(f"AIAnalyzer initialized with model: {self.model}")
    
    async def analyze_incident(
        self,
        incident_id: int,
        incident_title: str,
        incident_description: str,
        logs: List[LogEntry],
        repo_name: Optional[str] = None
    ) -> AnalysisResponse:
        """
        Analyze an incident and provide AI-powered insights
        
        Args:
            incident_id: Unique incident identifier
            incident_title: Incident title/summary
            incident_description: Detailed incident description
            logs: List of error logs to analyze
            repo_name: Optional repository name to load code context from
            
        Returns:
            AnalysisResponse with summary, root cause, and suggested fix
        """
        logger.info(f"Analyzing incident #{incident_id} with {len(logs)} logs")
        
        # Load code context if repo specified
        code_context = None
        if repo_name:
            code_context = self._load_code_context(repo_name)
            if code_context:
                logger.info(f"Loaded code context for {repo_name} ({len(code_context)} chars)")
            else:
                logger.warning(f"Code context not found for {repo_name}")
        
        # Extract key information from logs
        context = self._build_context(incident_title, incident_description, logs, code_context)
        
        # Route to appropriate AI backend
        if self.model == "mock":
            result = await self._mock_analysis(context, logs)
        elif self.model == "openai":
            result = await self._openai_analysis(context)
        elif self.model == "azure":
            result = await self._azure_analysis(context)
        else:
            logger.warning(f"Unknown model: {self.model}, falling back to mock")
            result = await self._mock_analysis(context, logs)
        
        # Build response
        response = AnalysisResponse(
            incident_id=incident_id,
            summary=result["summary"],
            root_cause=result["root_cause"],
            suggested_fix=result["suggested_fix"],
            confidence=result["confidence"],
            analyzed_at=datetime.now().isoformat(),
            model_used=self.model
        )
        
        logger.info(f"Analysis complete for incident #{incident_id}, confidence: {response.confidence}")
        return response
    
    def _build_context(
        self,
        title: str,
        description: str,
        logs: List[LogEntry],
        code_context: Optional[str] = None
    ) -> Dict:
        """Build analysis context from incident and logs"""
        
        # Extract patterns
        error_messages = [log.message for log in logs if log.log_level == "ERROR"]
        endpoints = list(set([log.endpoint for log in logs if log.endpoint]))
        
        # Count occurrences
        error_counts = {}
        for msg in error_messages:
            error_counts[msg] = error_counts.get(msg, 0) + 1
        
        # Most common errors
        top_errors = sorted(error_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        
        # Stack traces (if any)
        stack_traces = [log.stack_trace for log in logs if log.stack_trace]
        
        context = {
            "title": title,
            "description": description,
            "total_logs": len(logs),
            "error_count": len(error_messages),
            "affected_endpoints": endpoints,
            "top_errors": top_errors,
            "stack_traces": stack_traces,
            "time_range": self._get_time_range(logs),
            "code_context": code_context  # Add code context to analysis
        }
        
        return context
    
    def _get_time_range(self, logs: List[LogEntry]) -> str:
        """Calculate time range of logs"""
        if not logs:
            return "unknown"
        
        try:
            timestamps = [log.created_at for log in logs]
            return f"{min(timestamps)} to {max(timestamps)}"
        except Exception:
            return "unknown"
    
    def _load_code_context(self, repo_name: str) -> Optional[str]:
        """
        Load code context from generated markdown file
        
        Args:
            repo_name: Repository name (owner/repo format)
            
        Returns:
            Code context content or None if not found
        """
        try:
            from services.context_generator import get_context_generator
            
            context_gen = get_context_generator()
            context = context_gen.load_context(repo_name)
            
            if context:
                # Truncate if too large (keep first 20000 chars for analysis)
                if len(context) > 20000:
                    logger.warning(f"Context too large ({len(context)} chars), truncating to 20000")
                    context = context[:20000] + "\n\n[... context truncated for analysis ...]"
                
                return context
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error loading code context: {e}")
            return None
    
    async def _mock_analysis(self, context: Dict, logs: List[LogEntry]) -> Dict:
        """
        Mock AI analysis using rule-based logic
        Perfect for development and testing
        """
        logger.debug("Using mock AI analysis")
        
        # Analyze error patterns
        summary, root_cause, suggested_fix, confidence = self._pattern_analysis(context, logs)
        
        return {
            "summary": summary,
            "root_cause": root_cause,
            "suggested_fix": suggested_fix,
            "confidence": confidence
        }
    
    def _pattern_analysis(self, context: Dict, logs: List[LogEntry]) -> Tuple[str, str, str, float]:
        """Pattern-based analysis of errors with code context"""
        
        top_errors = context["top_errors"]
        endpoints = context["affected_endpoints"]
        error_count = context["error_count"]
        code_context = context.get("code_context")
        
        # Analyze error messages for patterns
        all_messages = " ".join([log.message.lower() for log in logs])
        
        # Extract file references from error messages
        code_files = self._extract_file_references(logs)
        code_insights = ""
        
        # If we have code context, try to find relevant code sections
        if code_context and code_files:
            code_insights = self._analyze_code_context(code_context, code_files, all_messages)
        
        # Database-related issues
        if any(keyword in all_messages for keyword in ["connection", "timeout", "database", "pool"]):
            summary = f"Database connectivity issues affecting {', '.join(endpoints)}"
            root_cause = "Database connection pool exhaustion or network issues"
            suggested_fix = """1. Increase database connection pool size (min: 10, max: 50)
2. Add connection timeout settings (30s recommended)
3. Implement connection retry logic with exponential backoff
4. Monitor database server health and query performance
5. Consider adding connection pooling middleware (e.g., PgBouncer)"""
            
            if code_insights:
                suggested_fix += f"\n\n**Code-Specific Suggestions:**\n{code_insights}"
            
            confidence = 0.90 if code_insights else 0.85
        
        # Authentication/Authorization
        elif any(keyword in all_messages for keyword in ["unauthorized", "forbidden", "authentication", "token"]):
            summary = f"Authentication failures on {', '.join(endpoints)}"
            root_cause = "Token expiration, invalid credentials, or session management issues"
            suggested_fix = """1. Verify token generation and validation logic
2. Check token expiration times and refresh mechanism
3. Review session storage and cleanup
4. Ensure proper CORS and authentication middleware configuration
5. Add detailed auth logging for debugging"""
            
            if code_insights:
                suggested_fix += f"\n\n**Code-Specific Suggestions:**\n{code_insights}"
            
            confidence = 0.85 if code_insights else 0.80
        
        # Rate limiting / High load
        elif any(keyword in all_messages for keyword in ["rate limit", "too many requests", "429"]):
            summary = f"Rate limiting triggered on {', '.join(endpoints)}"
            root_cause = "Excessive request volume exceeding configured rate limits"
            suggested_fix = """1. Review rate limit thresholds and adjust if needed
2. Implement request throttling on client side
3. Add caching layer to reduce backend requests
4. Consider Redis-based rate limiting for distributed systems
5. Implement queue system for handling burst traffic"""
            
            if code_insights:
                suggested_fix += f"\n\n**Code-Specific Suggestions:**\n{code_insights}"
            
            confidence = 0.92 if code_insights else 0.90
        
        # Validation errors
        elif any(keyword in all_messages for keyword in ["validation", "invalid", "required field", "schema"]):
            summary = f"Input validation errors on {', '.join(endpoints)}"
            root_cause = "Invalid request data or schema mismatch"
            suggested_fix = """1. Review API schema and validation rules
2. Add detailed error messages for client debugging
3. Implement request body validation middleware
4. Update API documentation with correct examples
5. Add integration tests for common validation scenarios"""
            
            if code_insights:
                suggested_fix += f"\n\n**Code-Specific Suggestions:**\n{code_insights}"
            
            confidence = 0.80 if code_insights else 0.75
        
        # Service unavailable / Dependency failures
        elif any(keyword in all_messages for keyword in ["unavailable", "service down", "503", "502"]):
            summary = f"Service availability issues affecting {', '.join(endpoints)}"
            root_cause = "Downstream service failures or network connectivity issues"
            suggested_fix = """1. Implement circuit breaker pattern for downstream calls
2. Add health check endpoints for dependencies
3. Configure proper timeout and retry policies
4. Implement fallback mechanisms
5. Monitor downstream service health metrics"""
            
            if code_insights:
                suggested_fix += f"\n\n**Code-Specific Suggestions:**\n{code_insights}"
            
            confidence = 0.85 if code_insights else 0.82
        
        # Generic high error rate
        else:
            summary = f"High error rate detected on {', '.join(endpoints)} ({error_count} errors)"
            
            if top_errors:
                most_common = top_errors[0][0]
                root_cause = f"Recurring error: '{most_common[:100]}...'"
            else:
                root_cause = "Multiple error patterns detected, requires detailed investigation"
            
            suggested_fix = """1. Review recent code deployments and configuration changes
2. Check application logs for detailed stack traces
3. Monitor system resources (CPU, memory, disk)
4. Verify external service dependencies
5. Enable debug logging for affected endpoints
6. Consider rolling back recent changes if issue persists"""
            
            if code_insights:
                suggested_fix += f"\n\n**Code-Specific Suggestions:**\n{code_insights}"
            
            confidence = 0.70 if code_insights else 0.60
        
        return summary, root_cause, suggested_fix, confidence
    
    def _extract_file_references(self, logs: List[LogEntry]) -> List[str]:
        """Extract file names from error messages and stack traces"""
        files = set()
        
        # Common patterns for file references
        patterns = [
            r'(?:in|at|from)\s+([a-zA-Z0-9_/\.]+\.(?:py|js|ts|java|go|rb|php))',
            r'File\s+"([^"]+)"',
            r'\[([a-zA-Z0-9_/\.]+\.(?:py|js|ts|java|go|rb|php))',
            r'([a-zA-Z0-9_/\.]+\.(?:py|js|ts|java|go|rb|php)):\d+'
        ]
        
        for log in logs:
            text = log.message
            if log.stack_trace:
                text += " " + log.stack_trace
            
            for pattern in patterns:
                matches = re.findall(pattern, text)
                files.update(matches)
        
        return list(files)
    
    def _analyze_code_context(
        self,
        code_context: str,
        referenced_files: List[str],
        error_messages: str
    ) -> str:
        """Analyze code context to provide specific fix suggestions"""
        suggestions = []
        
        # Check if referenced files are in the context
        for file_path in referenced_files[:5]:  # Limit to 5 files
            # Extract just the filename
            filename = file_path.split('/')[-1]
            
            # Search for the file in context
            if filename in code_context or file_path in code_context:
                # Extract code section (simplified - in production would use AST parsing)
                section = self._extract_code_section(code_context, filename)
                
                if section:
                    # Generate specific suggestions based on error patterns
                    if "connection" in error_messages or "database" in error_messages:
                        suggestions.append(f"- Review database connection handling in `{filename}`")
                        if "pool" in section.lower():
                            suggestions.append(f"  * Check connection pool configuration")
                    
                    if "timeout" in error_messages:
                        suggestions.append(f"- Add or increase timeout settings in `{filename}`")
                    
                    if "auth" in error_messages or "token" in error_messages:
                        suggestions.append(f"- Review authentication logic in `{filename}`")
                        if "jwt" in section.lower() or "token" in section.lower():
                            suggestions.append(f"  * Verify token validation and expiration handling")
                    
                    if "validation" in error_messages:
                        suggestions.append(f"- Check input validation in `{filename}`")
                        if "schema" in section.lower():
                            suggestions.append(f"  * Review schema definitions and validation rules")
        
        if suggestions:
            return "\n".join(suggestions)
        else:
            return f"Review the following files mentioned in errors: {', '.join([f.split('/')[-1] for f in referenced_files[:3]])}"
    
    def _extract_code_section(self, context: str, filename: str) -> Optional[str]:
        """Extract relevant code section from context"""
        try:
            # Find the section for this file
            pattern = f"### `.*{re.escape(filename)}`"
            match = re.search(pattern, context)
            
            if match:
                start = match.end()
                # Find next file section or end
                next_match = re.search(r"### `", context[start:])
                end = start + next_match.start() if next_match else start + 2000
                
                return context[start:end]
            
            return None
        except Exception as e:
            logger.warning(f"Error extracting code section: {e}")
            return None
    
    async def _openai_analysis(self, context: Dict) -> Dict:
        """
        OpenAI GPT-4 analysis
        Requires OPENAI_API_KEY in environment
        """
        logger.info("Using OpenAI analysis")
        
        try:
            # Import here to make it optional
            import openai
            
            openai.api_key = settings.openai_api_key
            
            # Build prompt
            prompt = self._build_prompt(context)
            
            # Call OpenAI
            response = await openai.ChatCompletion.acreate(
                model=settings.openai_model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert DevOps engineer specializing in incident analysis and root cause analysis."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            # Parse response
            content = response.choices[0].message.content
            return self._parse_ai_response(content)
            
        except ImportError:
            logger.error("OpenAI library not installed. Install with: pip install openai")
            logger.info("Falling back to mock analysis")
            return await self._mock_analysis(context, [])
        except Exception as e:
            logger.error(f"OpenAI analysis failed: {e}")
            logger.info("Falling back to mock analysis")
            return await self._mock_analysis(context, [])
    
    async def _azure_analysis(self, context: Dict) -> Dict:
        """
        Azure OpenAI analysis
        Requires Azure OpenAI credentials
        """
        logger.info("Using Azure OpenAI analysis")
        
        try:
            import openai
            
            # Configure Azure OpenAI
            openai.api_type = "azure"
            openai.api_base = settings.azure_openai_endpoint
            openai.api_key = settings.azure_openai_key
            openai.api_version = "2023-05-15"
            
            prompt = self._build_prompt(context)
            
            response = await openai.ChatCompletion.acreate(
                engine=settings.azure_openai_deployment,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert DevOps engineer specializing in incident analysis."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            content = response.choices[0].message.content
            return self._parse_ai_response(content)
            
        except Exception as e:
            logger.error(f"Azure OpenAI analysis failed: {e}")
            logger.info("Falling back to mock analysis")
            return await self._mock_analysis(context, [])
    
    def _build_prompt(self, context: Dict) -> str:
        """Build AI prompt from context"""
        
        prompt = f"""Analyze the following incident:

Title: {context['title']}
Description: {context['description']}

Error Details:
- Total errors: {context['error_count']}
- Affected endpoints: {', '.join(context['affected_endpoints'])}
- Time range: {context['time_range']}

Top errors:
{self._format_top_errors(context['top_errors'])}

Please provide:
1. SUMMARY: A brief summary of the issue (1-2 sentences)
2. ROOT_CAUSE: The likely root cause (2-3 sentences)
3. SUGGESTED_FIX: Step-by-step fix recommendations (numbered list)
4. CONFIDENCE: Your confidence score (0.0-1.0)

Format your response as:
SUMMARY: <summary>
ROOT_CAUSE: <root cause>
SUGGESTED_FIX: <fix steps>
CONFIDENCE: <score>
"""
        return prompt
    
    def _format_top_errors(self, top_errors: List[Tuple[str, int]]) -> str:
        """Format top errors for prompt"""
        if not top_errors:
            return "No specific error patterns"
        
        lines = []
        for error, count in top_errors:
            lines.append(f"- {error} ({count} occurrences)")
        return "\n".join(lines)
    
    def _parse_ai_response(self, content: str) -> Dict:
        """Parse structured AI response"""
        
        try:
            # Extract sections
            summary_match = re.search(r"SUMMARY:\s*(.+?)(?:\n|ROOT_CAUSE:)", content, re.DOTALL)
            root_cause_match = re.search(r"ROOT_CAUSE:\s*(.+?)(?:\n|SUGGESTED_FIX:)", content, re.DOTALL)
            fix_match = re.search(r"SUGGESTED_FIX:\s*(.+?)(?:\n|CONFIDENCE:|$)", content, re.DOTALL)
            confidence_match = re.search(r"CONFIDENCE:\s*([\d.]+)", content)
            
            summary = summary_match.group(1).strip() if summary_match else "Analysis completed"
            root_cause = root_cause_match.group(1).strip() if root_cause_match else "Root cause under investigation"
            suggested_fix = fix_match.group(1).strip() if fix_match else "Manual investigation required"
            confidence = float(confidence_match.group(1)) if confidence_match else 0.7
            
            return {
                "summary": summary,
                "root_cause": root_cause,
                "suggested_fix": suggested_fix,
                "confidence": min(max(confidence, 0.0), 1.0)  # Clamp to 0-1
            }
        except Exception as e:
            logger.error(f"Failed to parse AI response: {e}")
            return {
                "summary": "Analysis completed with parsing errors",
                "root_cause": "Unable to determine root cause",
                "suggested_fix": "Manual investigation required",
                "confidence": 0.5
            }


# Singleton instance
_analyzer = None


def get_analyzer() -> AIAnalyzer:
    """Get singleton analyzer instance"""
    global _analyzer
    if _analyzer is None:
        _analyzer = AIAnalyzer()
    return _analyzer

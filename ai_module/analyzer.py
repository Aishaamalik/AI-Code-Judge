"""
Core AI Analyzer

This module provides the main AI analysis functionality that orchestrates
different analysis components and provides comprehensive code review.
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from groq_api.query import GroqAPI
from app.config import config
from app.utils import generate_code_hash, detect_language_from_code, format_code_for_analysis

# Set up logging
logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)

class CodeAnalyzer:
    """Main code analyzer that orchestrates all analysis components."""
    
    def __init__(self, groq_api: GroqAPI = None):
        """Initialize the code analyzer."""
        self.groq_api = groq_api or GroqAPI()
        self.analysis_cache = {}
        
    def analyze_code(self, code: str, language: str = None, analysis_options: Dict[str, bool] = None) -> Dict[str, Any]:
        """
        Perform comprehensive code analysis.
        
        Args:
            code: The code to analyze
            language: Programming language (auto-detected if not provided)
            analysis_options: Dictionary specifying which analyses to perform
            
        Returns:
            Comprehensive analysis results with confidence scores
        """
        try:
            # Auto-detect language if not provided
            if not language:
                language = detect_language_from_code(code)
            
            # Validate language support
            if language not in config.SUPPORTED_LANGUAGES:
                logger.warning(f"Language '{language}' not officially supported, proceeding anyway")
            
            # Format code for analysis
            formatted_code = format_code_for_analysis(code, language)
            
            # Generate code hash for caching
            code_hash = generate_code_hash(formatted_code)
            
            # Check cache first
            if code_hash in self.analysis_cache:
                logger.info("Returning cached analysis result")
                return self.analysis_cache[code_hash]
            
            # Set default analysis options
            if not analysis_options:
                analysis_options = {
                    "syntax": config.ENABLE_CODE_QUALITY_CHECK,
                    "quality": config.ENABLE_CODE_QUALITY_CHECK,
                    "performance": config.ENABLE_PERFORMANCE_ANALYSIS,
                    "security": config.ENABLE_SECURITY_SCAN,
                    "testing": True,
                    "formatting": True
                }
            
            # Perform analysis
            analysis_types = [analysis_type for analysis_type, enabled in analysis_options.items() if enabled]
            
            logger.info(f"Starting analysis for {language} code with {len(analysis_types)} analysis types")
            
            # Get AI analysis from Groq
            ai_result = self.groq_api.analyze_code(formatted_code, language, analysis_types)
            
            # Structure the final result
            result = {
                "code_hash": code_hash,
                "timestamp": datetime.now().isoformat(),
                "language": language,
                "code_metrics": self._calculate_code_metrics(formatted_code),
                "analysis_options": analysis_options,
                "ai_analysis": ai_result,
                "issues": ai_result.get("issues", []),
                "confidence_scores": ai_result.get("confidence_scores", {}),
                "overall_score": self._calculate_overall_score(ai_result),
                "summary": self._generate_summary(ai_result),
                "recommendations": self._extract_recommendations(ai_result)
            }
            
            # Cache the result
            self.analysis_cache[code_hash] = result
            
            logger.info(f"Analysis completed successfully for {language} code")
            return result
            
        except Exception as e:
            logger.error(f"Error during code analysis: {e}")
            return self._create_error_result(str(e), code, language)
    
    def _calculate_code_metrics(self, code: str) -> Dict[str, Any]:
        """Calculate basic code metrics."""
        lines = code.split('\n')
        non_empty_lines = [line for line in lines if line.strip()]
        
        # Count different types of lines
        comment_lines = 0
        code_lines = 0
        blank_lines = 0
        
        for line in lines:
            stripped = line.strip()
            if not stripped:
                blank_lines += 1
            elif stripped.startswith('#') or stripped.startswith('//') or stripped.startswith('/*'):
                comment_lines += 1
            else:
                code_lines += 1
        
        return {
            "total_lines": len(lines),
            "code_lines": code_lines,
            "comment_lines": comment_lines,
            "blank_lines": blank_lines,
            "total_characters": len(code),
            "average_line_length": sum(len(line) for line in lines) / len(lines) if lines else 0,
            "max_line_length": max(len(line) for line in lines) if lines else 0,
            "cyclomatic_complexity": self._estimate_cyclomatic_complexity(code),
            "maintainability_index": self._calculate_maintainability_index(code, code_lines, comment_lines)
        }
    
    def _estimate_cyclomatic_complexity(self, code: str) -> int:
        """Estimate cyclomatic complexity based on control structures."""
        complexity = 1  # Base complexity
        
        # Count control structures
        control_keywords = ['if', 'elif', 'else', 'for', 'while', 'try', 'except', 'case', 'switch']
        for keyword in control_keywords:
            complexity += code.lower().count(f' {keyword} ')
            complexity += code.lower().count(f'{keyword}(')
        
        return complexity
    
    def _calculate_maintainability_index(self, code: str, code_lines: int, comment_lines: int) -> float:
        """Calculate a simple maintainability index."""
        if code_lines == 0:
            return 100.0
        
        # Simple formula based on comment ratio and code length
        comment_ratio = comment_lines / code_lines if code_lines > 0 else 0
        avg_line_length = len(code) / code_lines if code_lines > 0 else 0
        
        # Higher comment ratio and shorter lines = better maintainability
        maintainability = 100 - (avg_line_length / 2) + (comment_ratio * 20)
        return max(0, min(100, maintainability))
    
    def _calculate_overall_score(self, ai_result: Dict[str, Any]) -> float:
        """Calculate overall code quality score."""
        issues = ai_result.get("issues", [])
        confidence_scores = ai_result.get("confidence_scores", {})
        
        if not issues:
            return 100.0
        
        # Calculate penalty based on issue severity and confidence
        total_penalty = 0
        for issue in issues:
            severity = issue.get("severity", "medium")
            confidence = issue.get("confidence", 0.5)
            
            # Base penalty by severity
            severity_penalty = {
                "error": 15,
                "high": 10,
                "medium": 5,
                "warning": 3,
                "low": 1,
                "info": 0.5
            }.get(severity, 5)
            
            # Adjust penalty by confidence
            adjusted_penalty = severity_penalty * confidence
            total_penalty += adjusted_penalty
        
        # Calculate final score
        final_score = max(0, 100 - total_penalty)
        
        # Boost score based on overall confidence
        overall_confidence = confidence_scores.get("overall", 0.5)
        confidence_boost = overall_confidence * 5
        
        return min(100, final_score + confidence_boost)
    
    def _generate_summary(self, ai_result: Dict[str, Any]) -> str:
        """Generate a human-readable summary of the analysis."""
        issues = ai_result.get("issues", [])
        confidence_scores = ai_result.get("confidence_scores", {})
        overall_confidence = confidence_scores.get("overall", 0.5)
        
        if not issues:
            return "✅ No issues found. Your code looks great!"
        
        # Count issues by category
        categories = {}
        severity_counts = {"error": 0, "high": 0, "medium": 0, "warning": 0, "low": 0, "info": 0}
        
        for issue in issues:
            category = issue.get("category", "unknown")
            severity = issue.get("severity", "medium")
            
            categories[category] = categories.get(category, 0) + 1
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Generate summary text
        summary_parts = []
        total_issues = len(issues)
        
        summary_parts.append(f"Found {total_issues} issue{'s' if total_issues != 1 else ''} across {len(categories)} categories:")
        
        for category, count in categories.items():
            category_name = config.ANALYSIS_CATEGORIES.get(category, category.title())
            summary_parts.append(f"• {category_name}: {count} issue{'s' if count != 1 else ''}")
        
        # Add severity information
        if severity_counts["error"] > 0:
            summary_parts.append(f"\n⚠️ {severity_counts['error']} critical error{'s' if severity_counts['error'] != 1 else ''} found")
        
        if severity_counts["high"] > 0:
            summary_parts.append(f"🔴 {severity_counts['high']} high severity issue{'s' if severity_counts['high'] != 1 else ''}")
        
        # Add confidence information
        if overall_confidence < 0.7:
            summary_parts.append(f"\n📊 Analysis confidence: {overall_confidence:.1%} (manual review recommended)")
        
        return "\n".join(summary_parts)
    
    def _extract_recommendations(self, ai_result: Dict[str, Any]) -> List[str]:
        """Extract actionable recommendations from the analysis."""
        recommendations = []
        
        # Get overall recommendations from AI analysis
        analysis = ai_result.get("analysis", {})
        overall_assessment = analysis.get("overall_assessment", {})
        overall_recs = overall_assessment.get("recommendations", [])
        recommendations.extend(overall_recs)
        
        # Extract recommendations from individual issues
        issues = ai_result.get("issues", [])
        high_confidence_issues = [issue for issue in issues if issue.get("confidence", 0) > 0.7]
        
        for issue in high_confidence_issues:
            suggestion = issue.get("suggestion", "").strip()
            if suggestion and suggestion not in recommendations:
                recommendations.append(suggestion)
        
        # Limit to top 10 recommendations
        return recommendations[:10]
    
    def _create_error_result(self, error_message: str, code: str, language: str) -> Dict[str, Any]:
        """Create error result structure."""
        return {
            "code_hash": generate_code_hash(code) if code else "unknown",
            "timestamp": datetime.now().isoformat(),
            "language": language or "unknown",
            "error": error_message,
            "code_metrics": {},
            "analysis_options": {},
            "ai_analysis": {},
            "issues": [],
            "confidence_scores": {"overall": 0.0},
            "overall_score": 0.0,
            "summary": f"❌ Analysis failed: {error_message}",
            "recommendations": ["Please check your code and try again"]
        }
    
    def get_analysis_statistics(self) -> Dict[str, Any]:
        """Get statistics about performed analyses."""
        return {
            "total_analyses": len(self.analysis_cache),
            "cached_results": len(self.analysis_cache),
            "supported_languages": config.SUPPORTED_LANGUAGES,
            "analysis_categories": list(config.ANALYSIS_CATEGORIES.keys())
        }
    
    def clear_cache(self) -> None:
        """Clear the analysis cache."""
        self.analysis_cache.clear()
        logger.info("Analysis cache cleared")

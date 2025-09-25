"""
Utility functions for AI Judge Code Reviewer

This module contains helper functions for common tasks like code formatting,
API communication, file handling, and data processing.
"""

import os
import re
import json
import hashlib
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import streamlit as st
from app.config import config

# Set up logging
logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)

def generate_code_hash(code: str) -> str:
    """Generate a hash for code content to use as unique identifier."""
    return hashlib.md5(code.encode('utf-8')).hexdigest()

def validate_code_length(code: str) -> Tuple[bool, str]:
    """Validate if code length is within acceptable limits."""
    if len(code) > config.MAX_CODE_LENGTH:
        return False, f"Code length ({len(code)}) exceeds maximum allowed ({config.MAX_CODE_LENGTH})"
    return True, ""

def detect_language_from_code(code: str, file_extension: str = None) -> str:
    """Detect programming language from code content and file extension."""
    if file_extension:
        language = config.get_language_from_extension(file_extension)
        if language:
            return language
    
    # Heuristic detection based on code patterns
    code_lower = code.lower()
    
    # Python detection
    if any(pattern in code_lower for pattern in ['import ', 'from ', 'def ', 'class ', 'if __name__']):
        return "python"
    
    # JavaScript detection
    if any(pattern in code_lower for pattern in ['function ', 'var ', 'let ', 'const ', '=>']):
        return "javascript"
    
    # Java detection
    if any(pattern in code_lower for pattern in ['public class', 'private ', 'public ', 'import java']):
        return "java"
    
    # C++ detection
    if any(pattern in code_lower for pattern in ['#include', 'std::', 'namespace ', 'cout <<']):
        return "cpp"
    
    # C detection
    if any(pattern in code_lower for pattern in ['#include <stdio.h>', 'int main(', 'printf(']):
        return "c"
    
    # Go detection
    if any(pattern in code_lower for pattern in ['package ', 'func ', 'import "']):
        return "go"
    
    # Ruby detection
    if any(pattern in code_lower for pattern in ['def ', 'class ', 'require ', 'puts ']):
        return "ruby"
    
    # PHP detection
    if any(pattern in code_lower for pattern in ['<?php', 'echo ', '$', 'function ']):
        return "php"
    
    return "unknown"

def format_code_for_analysis(code: str, language: str) -> str:
    """Format code for better analysis by cleaning and standardizing."""
    # Remove excessive whitespace
    lines = code.split('\n')
    cleaned_lines = []
    
    for line in lines:
        # Remove trailing whitespace
        cleaned_line = line.rstrip()
        # Skip empty lines at the beginning
        if not cleaned_lines and not cleaned_line:
            continue
        cleaned_lines.append(cleaned_line)
    
    # Remove trailing empty lines
    while cleaned_lines and not cleaned_lines[-1]:
        cleaned_lines.pop()
    
    return '\n'.join(cleaned_lines)

def extract_code_metrics(code: str) -> Dict[str, Any]:
    """Extract basic metrics from code."""
    lines = code.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]
    
    return {
        "total_lines": len(lines),
        "non_empty_lines": len(non_empty_lines),
        "total_characters": len(code),
        "average_line_length": sum(len(line) for line in lines) / len(lines) if lines else 0,
        "max_line_length": max(len(line) for line in lines) if lines else 0,
        "indentation_levels": count_indentation_levels(code)
    }

def count_indentation_levels(code: str) -> int:
    """Count the maximum indentation level in code."""
    max_indent = 0
    for line in code.split('\n'):
        if line.strip():  # Skip empty lines
            indent = len(line) - len(line.lstrip())
            max_indent = max(max_indent, indent)
    return max_indent

def parse_confidence_score(score_text: str) -> float:
    """Parse confidence score from AI response text."""
    # Look for patterns like "confidence: 0.8" or "confidence score: 85%"
    patterns = [
        r'confidence[:\s]*(\d+\.?\d*)',
        r'confidence[:\s]*(\d+)%',
        r'score[:\s]*(\d+\.?\d*)',
        r'certainty[:\s]*(\d+\.?\d*)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, score_text.lower())
        if match:
            score = float(match.group(1))
            # Convert percentage to decimal if needed
            if score > 1:
                score = score / 100
            return min(max(score, 0.0), 1.0)  # Clamp between 0 and 1
    
    return 0.5  # Default confidence if not found

def categorize_feedback(feedback: Dict[str, Any]) -> Dict[str, List[Dict]]:
    """Categorize feedback by type."""
    categories = {
        "syntax": [],
        "quality": [],
        "performance": [],
        "security": [],
        "testing": [],
        "formatting": []
    }
    
    for item in feedback.get("issues", []):
        category = item.get("category", "quality")
        if category in categories:
            categories[category].append(item)
        else:
            categories["quality"].append(item)  # Default category
    
    return categories

def format_confidence_display(score: float) -> Tuple[str, str]:
    """Format confidence score for display with color coding."""
    if score >= config.CONFIDENCE_THRESHOLDS["high"]:
        return "🟢 High", "green"
    elif score >= config.CONFIDENCE_THRESHOLDS["medium"]:
        return "🟡 Medium", "orange"
    else:
        return "🔴 Low", "red"

def create_analysis_summary(analysis_result: Dict[str, Any]) -> str:
    """Create a human-readable summary of analysis results."""
    total_issues = len(analysis_result.get("issues", []))
    categories = categorize_feedback(analysis_result)
    
    summary_parts = [f"Found {total_issues} issues across {len([c for c in categories.values() if c])} categories:"]
    
    for category, issues in categories.items():
        if issues:
            category_name = config.ANALYSIS_CATEGORIES.get(category, category.title())
            summary_parts.append(f"• {category_name}: {len(issues)} issues")
    
    return "\n".join(summary_parts)

def validate_file_upload(file) -> Tuple[bool, str]:
    """Validate uploaded file for code analysis."""
    if not file:
        return False, "No file uploaded"
    
    # Check file size (limit to 1MB)
    max_size = 1024 * 1024  # 1MB
    if file.size > max_size:
        return False, f"File size ({file.size} bytes) exceeds maximum allowed ({max_size} bytes)"
    
    # Check file extension
    file_extension = os.path.splitext(file.name)[1]
    language = config.get_language_from_extension(file_extension)
    if not language:
        return False, f"Unsupported file type: {file_extension}"
    
    return True, ""

def save_analysis_result(analysis_result: Dict[str, Any], file_path: str = None) -> str:
    """Save analysis result to file."""
    if not file_path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = f"analysis_result_{timestamp}.json"
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(analysis_result, f, indent=2, ensure_ascii=False)
        logger.info(f"Analysis result saved to {file_path}")
        return file_path
    except Exception as e:
        logger.error(f"Failed to save analysis result: {e}")
        raise

def load_analysis_result(file_path: str) -> Dict[str, Any]:
    """Load analysis result from file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load analysis result: {e}")
        raise

def create_progress_bar(current: int, total: int, label: str = "") -> None:
    """Create and update a progress bar in Streamlit."""
    if total > 0:
        progress = current / total
        st.progress(progress)
        if label:
            st.text(f"{label}: {current}/{total}")

def display_error_message(error: str, details: str = None) -> None:
    """Display error message in Streamlit with proper formatting."""
    st.error(f"❌ **Error**: {error}")
    if details:
        st.code(details, language="text")

def display_success_message(message: str) -> None:
    """Display success message in Streamlit."""
    st.success(f"✅ {message}")

def display_warning_message(message: str) -> None:
    """Display warning message in Streamlit."""
    st.warning(f"⚠️ {message}")

def display_info_message(message: str) -> None:
    """Display info message in Streamlit."""
    st.info(f"ℹ️ {message}")

"""
Configuration module for AI Judge Code Reviewer

This module handles all configuration settings, environment variables,
and application constants.
"""

import os
from dotenv import load_dotenv
from typing import Dict, List, Optional

# Load environment variables
try:
    load_dotenv()
except Exception as e:
    print(f"Warning: Could not load .env file: {e}")
    print("Using default configuration values.")

class Config:
    """Configuration class for the AI Judge Code Reviewer application."""
    
    # Application Settings
    APP_NAME = os.getenv("APP_NAME", "AI Judge Code Reviewer")
    APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
    DEBUG_MODE = os.getenv("DEBUG_MODE", "true").lower() == "true"
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    # Groq API Configuration
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_API_URL = os.getenv("GROQ_API_URL", "https://api.groq.com/openai/v1/chat/completions")
    
    # LangChain Configuration
    LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY")
    LANGCHAIN_TRACING_V2 = os.getenv("LANGCHAIN_TRACING_V2", "true").lower() == "true"
    LANGCHAIN_ENDPOINT = os.getenv("LANGCHAIN_ENDPOINT", "https://api.smith.langchain.com")
    
    # Analysis Settings
    MIN_CONFIDENCE_SCORE = float(os.getenv("MIN_CONFIDENCE_SCORE", "0.7"))
    MAX_CODE_LENGTH = int(os.getenv("MAX_CODE_LENGTH", "10000"))
    SUPPORTED_LANGUAGES = os.getenv("SUPPORTED_LANGUAGES", "python,javascript,java,cpp,c,go,ruby,php").split(",")
    
    # Performance Settings
    MAX_ANALYSIS_TIME = int(os.getenv("MAX_ANALYSIS_TIME", "30"))
    MAX_CONCURRENT_ANALYSES = int(os.getenv("MAX_CONCURRENT_ANALYSES", "5"))
    
    # Security Settings
    ENABLE_SECURITY_SCAN = os.getenv("ENABLE_SECURITY_SCAN", "true").lower() == "true"
    ENABLE_PERFORMANCE_ANALYSIS = os.getenv("ENABLE_PERFORMANCE_ANALYSIS", "true").lower() == "true"
    ENABLE_CODE_QUALITY_CHECK = os.getenv("ENABLE_CODE_QUALITY_CHECK", "true").lower() == "true"
    
    # Streamlit Configuration
    STREAMLIT_SERVER_PORT = int(os.getenv("STREAMLIT_SERVER_PORT", "8501"))
    STREAMLIT_SERVER_ADDRESS = os.getenv("STREAMLIT_SERVER_ADDRESS", "localhost")
    STREAMLIT_THEME_BASE = os.getenv("STREAMLIT_THEME_BASE", "light")
    
    # Analysis Categories
    ANALYSIS_CATEGORIES = {
        "syntax": "Syntax Analysis",
        "quality": "Code Quality",
        "performance": "Performance",
        "security": "Security",
        "testing": "Testing & Coverage",
        "formatting": "Code Formatting"
    }
    
    # Confidence Score Thresholds
    CONFIDENCE_THRESHOLDS = {
        "high": 0.8,
        "medium": 0.6,
        "low": 0.4
    }
    
    # File Extensions for Supported Languages
    LANGUAGE_EXTENSIONS = {
        "python": [".py", ".pyw"],
        "javascript": [".js", ".jsx", ".mjs"],
        "java": [".java"],
        "cpp": [".cpp", ".cc", ".cxx", ".c++"],
        "c": [".c"],
        "go": [".go"],
        "ruby": [".rb"],
        "php": [".php", ".php3", ".php4", ".php5", ".phtml"]
    }
    
    @classmethod
    def validate_config(cls) -> List[str]:
        """Validate configuration and return list of validation errors."""
        errors = []
        
        if not cls.GROQ_API_KEY:
            errors.append("GROQ_API_KEY is required")
        
        if cls.MIN_CONFIDENCE_SCORE < 0 or cls.MIN_CONFIDENCE_SCORE > 1:
            errors.append("MIN_CONFIDENCE_SCORE must be between 0 and 1")
        
        if cls.MAX_CODE_LENGTH <= 0:
            errors.append("MAX_CODE_LENGTH must be greater than 0")
        
        return errors
    
    @classmethod
    def get_language_from_extension(cls, file_extension: str) -> Optional[str]:
        """Get language name from file extension."""
        file_extension = file_extension.lower()
        for language, extensions in cls.LANGUAGE_EXTENSIONS.items():
            if file_extension in extensions:
                return language
        return None

# Global configuration instance
config = Config()

"""
Code Linter Module

This module provides syntax analysis and code style checking functionality
for different programming languages.
"""

import re
import ast
import logging
from typing import Dict, List, Optional, Any, Tuple
from app.config import config

# Set up logging
logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)

class CodeLinter:
    """Code linter for syntax analysis and style checking."""
    
    def __init__(self):
        """Initialize the code linter."""
        self.syntax_patterns = self._initialize_syntax_patterns()
        self.style_patterns = self._initialize_style_patterns()
    
    def _initialize_syntax_patterns(self) -> Dict[str, Dict[str, str]]:
        """Initialize syntax error patterns for different languages."""
        return {
            "python": {
                "indentation_error": r"IndentationError",
                "syntax_error": r"SyntaxError",
                "missing_colon": r"missing ':':?$",
                "invalid_syntax": r"invalid syntax",
                "unexpected_eof": r"unexpected EOF while parsing",
                "unexpected_indent": r"unexpected indent",
                "unindent_mismatch": r"unindent does not match"
            },
            "javascript": {
                "missing_semicolon": r"Expected ';'",
                "unexpected_token": r"Unexpected token",
                "missing_bracket": r"Expected '\)'|'\]'|'\}'",
                "unexpected_eof": r"Unexpected end of input",
                "invalid_identifier": r"Identifier '[^']*' has already been declared"
            },
            "java": {
                "missing_semicolon": r"';' expected",
                "missing_bracket": r"')' expected|']' expected|'}' expected",
                "unexpected_token": r"unexpected type",
                "invalid_declaration": r"illegal start of expression",
                "missing_return": r"missing return statement"
            }
        }
    
    def _initialize_style_patterns(self) -> Dict[str, Dict[str, str]]:
        """Initialize style checking patterns for different languages."""
        return {
            "python": {
                "line_too_long": r"^.{81,}$",
                "trailing_whitespace": r"\s+$",
                "missing_blank_line": r"^(class|def)\s+\w+.*:\s*$",
                "too_many_blank_lines": r"^\s*$\n\s*$\n\s*$",
                "import_order": r"^(import|from)\s+\w+",
                "variable_naming": r"[a-z_][a-z0-9_]*"
            },
            "javascript": {
                "line_too_long": r"^.{101,}$",
                "trailing_whitespace": r"\s+$",
                "missing_semicolon": r"[^;{}\s]$",
                "var_declaration": r"\bvar\s+",
                "console_log": r"console\.log\(",
                "undefined_variable": r"ReferenceError.*is not defined"
            }
        }
    
    def analyze_syntax(self, code: str, language: str) -> Dict[str, Any]:
        """
        Analyze code syntax and return syntax issues.
        
        Args:
            code: The code to analyze
            language: Programming language
            
        Returns:
            Dictionary containing syntax analysis results
        """
        try:
            if language == "python":
                return self._analyze_python_syntax(code)
            elif language == "javascript":
                return self._analyze_javascript_syntax(code)
            elif language == "java":
                return self._analyze_java_syntax(code)
            else:
                return self._analyze_generic_syntax(code, language)
                
        except Exception as e:
            logger.error(f"Error in syntax analysis: {e}")
            return {
                "has_errors": True,
                "errors": [{
                    "line": 1,
                    "message": f"Syntax analysis failed: {str(e)}",
                    "severity": "error",
                    "confidence": 0.9,
                    "suggestion": "Please check the code manually"
                }],
                "confidence": 0.1
            }
    
    def _analyze_python_syntax(self, code: str) -> Dict[str, Any]:
        """Analyze Python syntax using AST parsing."""
        errors = []
        lines = code.split('\n')
        
        try:
            # Try to parse the code
            ast.parse(code)
            has_syntax_errors = False
            
        except SyntaxError as e:
            has_syntax_errors = True
            error_line = e.lineno or 1
            
            errors.append({
                "line": error_line,
                "message": str(e),
                "severity": "error",
                "confidence": 0.95,
                "suggestion": self._get_python_syntax_suggestion(e)
            })
            
        except Exception as e:
            has_syntax_errors = True
            errors.append({
                "line": 1,
                "message": f"Unexpected parsing error: {str(e)}",
                "severity": "error",
                "confidence": 0.8,
                "suggestion": "Check for basic syntax issues"
            })
        
        # Check for common Python style issues
        style_issues = self._check_python_style(code)
        errors.extend(style_issues)
        
        return {
            "has_errors": has_syntax_errors,
            "errors": errors,
            "confidence": 0.9 if has_syntax_errors else 0.95
        }
    
    def _analyze_javascript_syntax(self, code: str) -> Dict[str, Any]:
        """Analyze JavaScript syntax using pattern matching."""
        errors = []
        lines = code.split('\n')
        
        # Check for common JavaScript syntax issues
        js_patterns = self.syntax_patterns.get("javascript", {})
        
        for i, line in enumerate(lines, 1):
            # Check for missing semicolons (basic check)
            if self._should_have_semicolon(line) and not line.strip().endswith((';', '{', '}')):
                errors.append({
                    "line": i,
                    "message": "Missing semicolon",
                    "severity": "warning",
                    "confidence": 0.7,
                    "suggestion": "Add semicolon at the end of the statement"
                })
            
            # Check for bracket matching
            bracket_issues = self._check_bracket_matching(line, i)
            errors.extend(bracket_issues)
        
        # Check for undefined variables (basic pattern matching)
        undefined_issues = self._check_undefined_variables(code)
        errors.extend(undefined_issues)
        
        return {
            "has_errors": len(errors) > 0,
            "errors": errors,
            "confidence": 0.8
        }
    
    def _analyze_java_syntax(self, code: str) -> Dict[str, Any]:
        """Analyze Java syntax using pattern matching."""
        errors = []
        lines = code.split('\n')
        
        # Check for class declaration
        has_class = any('public class' in line for line in lines)
        if not has_class:
            errors.append({
                "line": 1,
                "message": "No public class found",
                "severity": "error",
                "confidence": 0.9,
                "suggestion": "Add a public class declaration"
            })
        
        # Check for main method
        has_main = any('public static void main' in line for line in lines)
        if not has_main and len(lines) > 10:  # Only check for main if code is substantial
            errors.append({
                "line": 1,
                "message": "No main method found",
                "severity": "warning",
                "confidence": 0.6,
                "suggestion": "Add a main method if this is an executable class"
            })
        
        # Check for semicolons
        for i, line in enumerate(lines, 1):
            if self._should_have_semicolon_java(line):
                errors.append({
                    "line": i,
                    "message": "Missing semicolon",
                    "severity": "error",
                    "confidence": 0.8,
                    "suggestion": "Add semicolon at the end of the statement"
                })
        
        return {
            "has_errors": len(errors) > 0,
            "errors": errors,
            "confidence": 0.8
        }
    
    def _analyze_generic_syntax(self, code: str, language: str) -> Dict[str, Any]:
        """Analyze syntax for languages without specific parsers."""
        errors = []
        lines = code.split('\n')
        
        # Basic checks that apply to most languages
        for i, line in enumerate(lines, 1):
            # Check for extremely long lines
            if len(line) > 200:
                errors.append({
                    "line": i,
                    "message": "Line too long",
                    "severity": "warning",
                    "confidence": 0.8,
                    "suggestion": "Break long lines for better readability"
                })
            
            # Check for trailing whitespace
            if line.endswith(' ') or line.endswith('\t'):
                errors.append({
                    "line": i,
                    "message": "Trailing whitespace",
                    "severity": "info",
                    "confidence": 0.9,
                    "suggestion": "Remove trailing whitespace"
                })
        
        return {
            "has_errors": len(errors) > 0,
            "errors": errors,
            "confidence": 0.6
        }
    
    def _check_python_style(self, code: str) -> List[Dict[str, Any]]:
        """Check Python style issues."""
        issues = []
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Check line length (PEP 8: 79 characters)
            if len(line) > 79:
                issues.append({
                    "line": i,
                    "message": f"Line too long ({len(line)} > 79 characters)",
                    "severity": "warning",
                    "confidence": 0.9,
                    "suggestion": "Break line or use line continuation"
                })
            
            # Check for trailing whitespace
            if line.rstrip() != line:
                issues.append({
                    "line": i,
                    "message": "Trailing whitespace",
                    "severity": "info",
                    "confidence": 0.95,
                    "suggestion": "Remove trailing whitespace"
                })
            
            # Check for tab characters
            if '\t' in line:
                issues.append({
                    "line": i,
                    "message": "Tab character found",
                    "severity": "warning",
                    "confidence": 0.9,
                    "suggestion": "Use spaces instead of tabs (PEP 8)"
                })
        
        return issues
    
    def _get_python_syntax_suggestion(self, error: SyntaxError) -> str:
        """Get suggestion for Python syntax error."""
        error_msg = str(error).lower()
        
        if "indentation" in error_msg:
            return "Check indentation consistency (use 4 spaces)"
        elif "missing ':'" in error_msg:
            return "Add colon ':' at the end of the statement"
        elif "invalid syntax" in error_msg:
            return "Check for missing brackets, quotes, or operators"
        elif "unexpected eof" in error_msg:
            return "Check for missing closing brackets or quotes"
        else:
            return "Check syntax around the indicated line"
    
    def _should_have_semicolon(self, line: str) -> bool:
        """Check if a JavaScript line should have a semicolon."""
        line = line.strip()
        if not line or line.startswith(('//', '/*', '*', '}', '{')):
            return False
        
        # Common statements that need semicolons
        patterns = [
            r'^(var|let|const)\s+\w+',
            r'^\w+\s*=',
            r'^\w+\(.*\)',
            r'^return\s+',
            r'^throw\s+'
        ]
        
        return any(re.match(pattern, line) for pattern in patterns)
    
    def _should_have_semicolon_java(self, line: str) -> bool:
        """Check if a Java line should have a semicolon."""
        line = line.strip()
        if not line or line.startswith(('//', '/*', '*', '}', '{')):
            return False
        
        # Java statements that need semicolons
        patterns = [
            r'^(int|String|double|float|boolean|char)\s+\w+',
            r'^\w+\s*=',
            r'^\w+\(.*\)',
            r'^return\s+',
            r'^System\.out\.print'
        ]
        
        return any(re.match(pattern, line) for pattern in patterns)
    
    def _check_bracket_matching(self, line: str, line_num: int) -> List[Dict[str, Any]]:
        """Check for bracket matching issues."""
        issues = []
        
        # Count brackets
        open_brackets = line.count('(') + line.count('[') + line.count('{')
        close_brackets = line.count(')') + line.count(']') + line.count('}')
        
        if open_brackets > close_brackets:
            issues.append({
                "line": line_num,
                "message": "Possible missing closing bracket",
                "severity": "warning",
                "confidence": 0.6,
                "suggestion": "Check for matching closing brackets"
            })
        
        return issues
    
    def _check_undefined_variables(self, code: str) -> List[Dict[str, Any]]:
        """Check for potentially undefined variables in JavaScript."""
        issues = []
        lines = code.split('\n')
        
        # Simple pattern matching for common undefined variables
        undefined_patterns = [
            r'console\.log\((\w+)\)',
            r'alert\((\w+)\)',
            r'(\w+)\s*\+\s*\w+',
        ]
        
        for i, line in enumerate(lines, 1):
            for pattern in undefined_patterns:
                matches = re.findall(pattern, line)
                for match in matches:
                    # Check if variable is declared
                    if not self._is_variable_declared(match, code[:code.find(line)]):
                        issues.append({
                            "line": i,
                            "message": f"Potentially undefined variable: {match}",
                            "severity": "warning",
                            "confidence": 0.5,
                            "suggestion": f"Declare variable '{match}' before use"
                        })
        
        return issues
    
    def _is_variable_declared(self, variable: str, code_before: str) -> bool:
        """Check if a variable is declared before a certain point."""
        declaration_patterns = [
            f'var\\s+{variable}\\b',
            f'let\\s+{variable}\\b',
            f'const\\s+{variable}\\b',
            f'function\\s+{variable}\\b'
        ]
        
        return any(re.search(pattern, code_before) for pattern in declaration_patterns)

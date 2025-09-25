"""
Performance Analyzer Module

This module provides performance analysis functionality including
time complexity analysis, memory usage evaluation, and optimization suggestions.
"""

import re
import logging
from typing import Dict, List, Optional, Any, Tuple
from app.config import config

# Set up logging
logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)

class PerformanceAnalyzer:
    """Performance analyzer for code optimization and complexity analysis."""
    
    def __init__(self):
        """Initialize the performance analyzer."""
        self.complexity_patterns = self._initialize_complexity_patterns()
        self.optimization_patterns = self._initialize_optimization_patterns()
    
    def _initialize_complexity_patterns(self) -> Dict[str, Dict[str, str]]:
        """Initialize patterns for detecting time complexity issues."""
        return {
            "python": {
                "nested_loops": r"for\s+\w+\s+in.*:\s*\n.*for\s+\w+\s+in",
                "quadratic_search": r"for\s+\w+\s+in.*:\s*\n.*in\s+\w+",
                "list_comprehension_nested": r"\[.*for.*for.*\]",
                "recursive_function": r"def\s+\w+.*:\s*\n.*\w+\(",
                "inefficient_sort": r"\.sort\(\)",
                "list_append_in_loop": r"for.*:\s*\n.*\.append\(",
                "string_concat": r"(\w+\s*\+=\s*['\"])|(['\"].*\+\s*\w+)"
            },
            "javascript": {
                "nested_loops": r"for\s*\(.*\)\s*\{[^}]*for\s*\(.*\)\s*\{",
                "quadratic_search": r"for\s*\(.*\)\s*\{[^}]*\.indexOf\(",
                "inefficient_array_ops": r"\.shift\(\)|\.unshift\(",
                "recursive_function": r"function\s+\w+.*\{[^}]*\w+\(",
                "dom_queries_in_loop": r"for.*\{[^}]*document\.(getElementById|querySelector)",
                "global_variables": r"var\s+\w+\s*=\s*[^;]+;"
            },
            "java": {
                "nested_loops": r"for\s*\(.*\)\s*\{[^}]*for\s*\(.*\)\s*\{",
                "arraylist_in_loop": r"for.*\{[^}]*ArrayList.*\.add\(",
                "string_concat": r"String\s+\w+\s*=\s*['\"].*\+",
                "recursive_method": r"public\s+\w+\s+\w+.*\{[^}]*\w+\(",
                "inefficient_collections": r"Vector\s+\w+|Hashtable\s+\w+"
            }
        }
    
    def _initialize_optimization_patterns(self) -> Dict[str, Dict[str, str]]:
        """Initialize patterns for optimization suggestions."""
        return {
            "python": {
                "use_set_lookup": r"if\s+\w+\s+in\s+\[.*\]",
                "use_generator": r"range\s*\(\s*\d+\s*\)",
                "use_list_comprehension": r"for\s+\w+\s+in.*:\s*\n.*\.append\(",
                "use_enumerate": r"for\s+\w+\s+in\s+range\s*\(\s*len\s*\(",
                "use_dict_get": r"if\s+\w+\s+in\s+\w+:\s*\n.*=\s*\w+\[\w+\]"
            },
            "javascript": {
                "use_map_filter": r"for.*\{[^}]*if.*\{[^}]*\.push\(",
                "use_arrow_functions": r"function\s*\(\w*\)\s*\{[^}]*return",
                "use_const_let": r"var\s+\w+",
                "use_template_literals": r"['\"].*\+.*\+.*['\"]",
                "use_destructuring": r"\w+\s*=\s*\w+\.\w+"
            }
        }
    
    def analyze_performance(self, code: str, language: str) -> Dict[str, Any]:
        """
        Analyze code performance and return optimization suggestions.
        
        Args:
            code: The code to analyze
            language: Programming language
            
        Returns:
            Dictionary containing performance analysis results
        """
        try:
            analysis_result = {
                "time_complexity_issues": [],
                "memory_issues": [],
                "optimization_suggestions": [],
                "overall_complexity": self._assess_overall_complexity(code, language),
                "confidence": 0.8
            }
            
            # Analyze time complexity
            complexity_issues = self._analyze_time_complexity(code, language)
            analysis_result["time_complexity_issues"].extend(complexity_issues)
            
            # Analyze memory usage
            memory_issues = self._analyze_memory_usage(code, language)
            analysis_result["memory_issues"].extend(memory_issues)
            
            # Generate optimization suggestions
            optimizations = self._generate_optimization_suggestions(code, language)
            analysis_result["optimization_suggestions"].extend(optimizations)
            
            # Calculate confidence based on pattern matches
            total_issues = len(complexity_issues) + len(memory_issues)
            if total_issues > 0:
                analysis_result["confidence"] = min(0.9, 0.6 + (total_issues * 0.05))
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error in performance analysis: {e}")
            return {
                "time_complexity_issues": [],
                "memory_issues": [],
                "optimization_suggestions": [],
                "overall_complexity": "unknown",
                "confidence": 0.1,
                "error": str(e)
            }
    
    def _analyze_time_complexity(self, code: str, language: str) -> List[Dict[str, Any]]:
        """Analyze time complexity issues in the code."""
        issues = []
        patterns = self.complexity_patterns.get(language, {})
        
        for pattern_name, pattern in patterns.items():
            matches = re.finditer(pattern, code, re.MULTILINE | re.DOTALL)
            
            for match in matches:
                line_num = code[:match.start()].count('\n') + 1
                
                issue = {
                    "type": pattern_name,
                    "line": line_num,
                    "description": self._get_complexity_description(pattern_name, language),
                    "severity": self._get_complexity_severity(pattern_name),
                    "confidence": 0.8,
                    "suggestion": self._get_complexity_suggestion(pattern_name, language)
                }
                issues.append(issue)
        
        return issues
    
    def _analyze_memory_usage(self, code: str, language: str) -> List[Dict[str, Any]]:
        """Analyze potential memory usage issues."""
        issues = []
        
        if language == "python":
            issues.extend(self._analyze_python_memory(code))
        elif language == "javascript":
            issues.extend(self._analyze_javascript_memory(code))
        elif language == "java":
            issues.extend(self._analyze_java_memory(code))
        
        return issues
    
    def _analyze_python_memory(self, code: str) -> List[Dict[str, Any]]:
        """Analyze Python-specific memory issues."""
        issues = []
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Check for large list comprehensions
            if re.search(r'\[.*for.*for.*\]', line):
                issues.append({
                    "type": "large_list_comprehension",
                    "line": i,
                    "description": "Nested list comprehension may consume significant memory",
                    "severity": "medium",
                    "confidence": 0.7,
                    "suggestion": "Consider using generator expressions or breaking into multiple steps"
                })
            
            # Check for string concatenation in loops
            if re.search(r'for.*:', line) and any(re.search(r'\+.*[\'"]', line) for line in lines[i:i+5]):
                issues.append({
                    "type": "string_concatenation",
                    "line": i,
                    "description": "String concatenation in loop is inefficient",
                    "severity": "medium",
                    "confidence": 0.8,
                    "suggestion": "Use join() method or f-strings for better performance"
                })
        
        return issues
    
    def _analyze_javascript_memory(self, code: str) -> List[Dict[str, Any]]:
        """Analyze JavaScript-specific memory issues."""
        issues = []
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Check for memory leaks (global variables)
            if re.search(r'var\s+\w+\s*=\s*[^;]+;', line):
                issues.append({
                    "type": "global_variable",
                    "line": i,
                    "description": "Global variables can cause memory leaks",
                    "severity": "medium",
                    "confidence": 0.6,
                    "suggestion": "Use let or const instead of var, or encapsulate in functions"
                })
            
            # Check for DOM references
            if re.search(r'document\.(getElementById|querySelector)', line):
                issues.append({
                    "type": "dom_reference",
                    "line": i,
                    "description": "DOM queries can be expensive if called repeatedly",
                    "severity": "low",
                    "confidence": 0.7,
                    "suggestion": "Cache DOM references or use event delegation"
                })
        
        return issues
    
    def _analyze_java_memory(self, code: str) -> List[Dict[str, Any]]:
        """Analyze Java-specific memory issues."""
        issues = []
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Check for inefficient collections
            if re.search(r'Vector\s+\w+|Hashtable\s+\w+', line):
                issues.append({
                    "type": "inefficient_collection",
                    "line": i,
                    "description": "Vector and Hashtable are synchronized and slower than alternatives",
                    "severity": "medium",
                    "confidence": 0.8,
                    "suggestion": "Use ArrayList/ArrayDeque instead of Vector, HashMap instead of Hashtable"
                })
            
            # Check for string concatenation
            if re.search(r'String\s+\w+\s*=\s*[\'"].*\+', line):
                issues.append({
                    "type": "string_concatenation",
                    "line": i,
                    "description": "String concatenation creates new objects",
                    "severity": "medium",
                    "confidence": 0.7,
                    "suggestion": "Use StringBuilder for multiple concatenations"
                })
        
        return issues
    
    def _generate_optimization_suggestions(self, code: str, language: str) -> List[Dict[str, Any]]:
        """Generate optimization suggestions based on patterns."""
        suggestions = []
        patterns = self.optimization_patterns.get(language, {})
        
        for pattern_name, pattern in patterns.items():
            matches = re.finditer(pattern, code, re.MULTILINE | re.DOTALL)
            
            for match in matches:
                line_num = code[:match.start()].count('\n') + 1
                
                suggestion = {
                    "type": pattern_name,
                    "line": line_num,
                    "description": self._get_optimization_description(pattern_name, language),
                    "confidence": 0.8,
                    "benefit": self._get_optimization_benefit(pattern_name)
                }
                suggestions.append(suggestion)
        
        return suggestions
    
    def _assess_overall_complexity(self, code: str, language: str) -> str:
        """Assess the overall complexity of the code."""
        lines = code.split('\n')
        non_empty_lines = [line for line in lines if line.strip()]
        
        # Count control structures
        control_structures = 0
        for line in non_empty_lines:
            control_structures += len(re.findall(r'\b(if|for|while|switch|case|try|catch)\b', line))
        
        # Count nested structures
        max_nesting = self._calculate_max_nesting(code)
        
        # Simple complexity assessment
        if len(non_empty_lines) < 50 and control_structures < 10 and max_nesting <= 2:
            return "Low"
        elif len(non_empty_lines) < 200 and control_structures < 30 and max_nesting <= 4:
            return "Medium"
        else:
            return "High"
    
    def _calculate_max_nesting(self, code: str) -> int:
        """Calculate maximum nesting level in the code."""
        max_nesting = 0
        current_nesting = 0
        
        for char in code:
            if char in '{[(':
                current_nesting += 1
                max_nesting = max(max_nesting, current_nesting)
            elif char in '}])':
                current_nesting = max(0, current_nesting - 1)
        
        return max_nesting
    
    def _get_complexity_description(self, pattern_name: str, language: str) -> str:
        """Get description for complexity pattern."""
        descriptions = {
            "nested_loops": "Nested loops indicate O(n²) or higher time complexity",
            "quadratic_search": "Linear search within a loop creates quadratic complexity",
            "list_comprehension_nested": "Nested list comprehension may be inefficient",
            "recursive_function": "Recursive function may cause stack overflow",
            "inefficient_sort": "Built-in sort may not be optimal for all cases",
            "list_append_in_loop": "Repeated append operations can be optimized",
            "string_concat": "String concatenation in loop is inefficient"
        }
        return descriptions.get(pattern_name, "Performance issue detected")
    
    def _get_complexity_severity(self, pattern_name: str) -> str:
        """Get severity for complexity pattern."""
        severity_map = {
            "nested_loops": "high",
            "quadratic_search": "high",
            "recursive_function": "medium",
            "list_append_in_loop": "medium",
            "string_concatenation": "medium",
            "list_comprehension_nested": "low",
            "inefficient_sort": "low"
        }
        return severity_map.get(pattern_name, "medium")
    
    def _get_complexity_suggestion(self, pattern_name: str, language: str) -> str:
        """Get optimization suggestion for complexity pattern."""
        suggestions = {
            "nested_loops": "Consider using more efficient algorithms or data structures",
            "quadratic_search": "Use hash maps or sets for O(1) lookup",
            "list_comprehension_nested": "Consider generator expressions or separate loops",
            "recursive_function": "Consider iterative approach or memoization",
            "list_append_in_loop": "Pre-allocate list size or use list comprehension",
            "string_concatenation": "Use join() method or StringBuilder"
        }
        return suggestions.get(pattern_name, "Consider optimizing this code section")
    
    def _get_optimization_description(self, pattern_name: str, language: str) -> str:
        """Get description for optimization pattern."""
        descriptions = {
            "use_set_lookup": "Replace list lookup with set for O(1) complexity",
            "use_generator": "Use generator expression to save memory",
            "use_list_comprehension": "Replace loop with list comprehension",
            "use_enumerate": "Use enumerate() instead of range(len())",
            "use_dict_get": "Use dict.get() with default value",
            "use_map_filter": "Use functional programming methods",
            "use_arrow_functions": "Use arrow functions for concise syntax",
            "use_const_let": "Use const/let instead of var",
            "use_template_literals": "Use template literals for string formatting"
        }
        return descriptions.get(pattern_name, "Optimization opportunity available")
    
    def _get_optimization_benefit(self, pattern_name: str) -> str:
        """Get benefit description for optimization."""
        benefits = {
            "use_set_lookup": "O(n) → O(1) lookup time",
            "use_generator": "Reduced memory usage",
            "use_list_comprehension": "Faster execution",
            "use_enumerate": "More readable and efficient",
            "use_dict_get": "Safer and more concise",
            "use_map_filter": "More functional and readable",
            "use_arrow_functions": "Cleaner syntax",
            "use_const_let": "Better scoping and performance",
            "use_template_literals": "Better performance and readability"
        }
        return benefits.get(pattern_name, "Improved performance and readability")

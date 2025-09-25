"""
Groq API Query Interface

This module handles all interactions with the Groq API for storing and retrieving
analysis data, managing user feedback, and providing AI-powered code analysis.
"""

import json
import requests
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import time
from app.config import config

# Set up logging
logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)

class GroqAPI:
    """Groq API client for code analysis and data storage."""
    
    def __init__(self, api_key: str = None):
        """Initialize Groq API client."""
        self.api_key = api_key or config.GROQ_API_KEY
        self.base_url = config.GROQ_API_URL
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        if not self.api_key:
            raise ValueError("Groq API key is required")
    
    def analyze_code(self, code: str, language: str, analysis_types: List[str] = None) -> Dict[str, Any]:
        """
        Analyze code using Groq API and return comprehensive feedback.
        
        Args:
            code: The code to analyze
            language: Programming language of the code
            analysis_types: List of analysis types to perform
            
        Returns:
            Dictionary containing analysis results with confidence scores
        """
        if not analysis_types:
            analysis_types = [
                "syntax", "quality", "performance", "security", "maintainability",
                "readability", "error_handling", "testing", "documentation",
                "architecture", "formatting"
            ]
        
        try:
            # Create analysis prompt
            prompt = self._create_analysis_prompt(code, language, analysis_types)
            
            # Make API request
            response = self._make_api_request(prompt)
            
            # Parse and structure the response
            analysis_result = self._parse_analysis_response(response, code, language)
            
            # Store analysis result
            self._store_analysis_result(analysis_result)
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error analyzing code: {e}")
            return {
                "error": str(e),
                "code_hash": self._generate_code_hash(code),
                "timestamp": datetime.now().isoformat(),
                "language": language,
                "issues": [],
                "confidence_scores": {}
            }
    
    def _create_analysis_prompt(self, code: str, language: str, analysis_types: List[str]) -> str:
        """Create a comprehensive prompt for code analysis."""
        prompt = f"""
You are a senior software engineer and code review expert with 15+ years of experience analyzing {language} code across enterprise applications, open-source projects, and critical systems. Your task is to perform a thorough, professional code analysis covering: {', '.join(analysis_types)}.

CODE TO ANALYZE:
```
{code}
```

ANALYSIS REQUIREMENTS:
As a professional code reviewer, you must identify ALL types of issues including but not limited to:
- Logic errors and algorithmic mistakes
- Performance bottlenecks and inefficiencies
- Security vulnerabilities and attack vectors
- Code maintainability and technical debt
- Readability and code comprehension issues
- Error handling deficiencies
- Resource management problems (memory leaks, file handles, connections)
- Concurrency and thread-safety issues
- Type safety violations
- Design pattern misapplications
- API usage errors
- Configuration and environment issues
- Documentation gaps
- Testing coverage deficiencies

Provide your comprehensive analysis in the following JSON format:
{{
    "syntax_analysis": {{
        "has_errors": boolean,
        "parsing_errors": [
            {{
                "line": number,
                "column": number,
                "message": "string",
                "severity": "error|warning|info",
                "confidence": float,
                "suggestion": "string",
                "code_example": "string (optional corrected code)"
            }}
        ],
        "language_specific_errors": [
            {{
                "type": "string (e.g., indentation, brackets, semicolons)",
                "line": number,
                "description": "string",
                "confidence": float,
                "fix": "string"
            }}
        ]
    }},
    "quality_analysis": {{
        "code_smells": [
            {{
                "type": "string (e.g., long_method, duplicate_code, magic_numbers)",
                "description": "string",
                "line": number,
                "impact": "high|medium|low",
                "confidence": float,
                "refactoring_suggestion": "string",
                "code_example": "string (optional refactored code)"
            }}
        ],
        "refactoring_opportunities": [
            {{
                "pattern": "string (e.g., extract_method, replace_conditional)",
                "description": "string",
                "lines": [number],
                "benefit": "string",
                "confidence": float,
                "implementation_steps": ["string"]
            }}
        ],
        "complexity_issues": [
            {{
                "function": "string",
                "cyclomatic_complexity": number,
                "cognitive_complexity": number,
                "line": number,
                "confidence": float,
                "simplification_suggestion": "string"
            }}
        ]
    }},
    "performance_analysis": {{
        "algorithmic_inefficiencies": [
            {{
                "function": "string",
                "current_complexity": "string (e.g., O(n^2))",
                "bottleneck_description": "string",
                "line": number,
                "confidence": float,
                "optimization_suggestion": "string",
                "expected_improvement": "string"
            }}
        ],
        "memory_issues": [
            {{
                "type": "string (e.g., leak, excessive_allocation, inefficient_structures)",
                "description": "string",
                "line": number,
                "confidence": float,
                "fix": "string",
                "severity": "high|medium|low"
            }}
        ],
        "resource_management": [
            {{
                "resource_type": "string (e.g., file_handles, database_connections, network_sockets)",
                "issue": "string",
                "line": number,
                "confidence": float,
                "proper_pattern": "string"
            }}
        ]
    }},
    "security_analysis": {{
        "vulnerabilities": [
            {{
                "type": "string (e.g., injection, xss, csrf, buffer_overflow)",
                "description": "string",
                "line": number,
                "severity": "critical|high|medium|low",
                "confidence": float,
                "exploit_scenario": "string",
                "mitigation": "string",
                "cwe_id": "string (optional)"
            }}
        ],
        "security_best_practices": [
            {{
                "practice": "string (e.g., input_validation, secure_defaults)",
                "current_state": "string",
                "recommendation": "string",
                "confidence": float,
                "implementation": "string"
            }}
        ]
    }},
    "maintainability_analysis": {{
        "technical_debt": [
            {{
                "type": "string (e.g., outdated_patterns, tight_coupling)",
                "description": "string",
                "lines": [number],
                "debt_estimate": "string (e.g., 2-3 hours)",
                "confidence": float,
                "refactoring_priority": "high|medium|low"
            }}
        ],
        "modularity_issues": [
            {{
                "issue": "string (e.g., god_class, feature_envy)",
                "description": "string",
                "line": number,
                "confidence": float,
                "suggested_structure": "string"
            }}
        ]
    }},
    "readability_analysis": {{
        "naming_issues": [
            {{
                "type": "string (e.g., unclear_variable, inconsistent_naming)",
                "identifier": "string",
                "line": number,
                "confidence": float,
                "better_name": "string",
                "reasoning": "string"
            }}
        ],
        "structure_issues": [
            {{
                "type": "string (e.g., poor_indentation, missing_whitespace)",
                "description": "string",
                "line": number,
                "confidence": float,
                "improvement": "string"
            }}
        ]
    }},
    "error_handling_analysis": {{
        "missing_error_handling": [
            {{
                "operation": "string",
                "line": number,
                "potential_errors": ["string"],
                "confidence": float,
                "recommended_handling": "string"
            }}
        ],
        "inadequate_error_handling": [
            {{
                "current_handling": "string",
                "issues": ["string"],
                "line": number,
                "confidence": float,
                "improved_handling": "string"
            }}
        ]
    }},
    "testing_analysis": {{
        "coverage_gaps": [
            {{
                "function": "string",
                "missing_scenarios": ["string"],
                "confidence": float,
                "test_suggestion": "string"
            }}
        ],
        "test_quality_issues": [
            {{
                "test_file": "string",
                "issues": ["string"],
                "confidence": float,
                "improvements": ["string"]
            }}
        ],
        "testability_concerns": [
            {{
                "code_section": "string",
                "issues": ["string"],
                "line": number,
                "confidence": float,
                "refactoring_for_testability": "string"
            }}
        ]
    }},
    "documentation_analysis": {{
        "missing_documentation": [
            {{
                "element": "string (e.g., function, class, module)",
                "name": "string",
                "line": number,
                "confidence": float,
                "documentation_needed": "string"
            }}
        ],
        "inadequate_documentation": [
            {{
                "element": "string",
                "current_docs": "string",
                "issues": ["string"],
                "confidence": float,
                "improved_documentation": "string"
            }}
        ]
    }},
    "architecture_analysis": {{
        "design_issues": [
            {{
                "type": "string (e.g., circular_dependency, improper_abstraction)",
                "description": "string",
                "components": ["string"],
                "confidence": float,
                "architectural_suggestion": "string"
            }}
        ],
        "scalability_concerns": [
            {{
                "aspect": "string (e.g., database, caching, load_distribution)",
                "current_approach": "string",
                "limitations": ["string"],
                "confidence": float,
                "scalability_improvements": "string"
            }}
        ]
    }},
    "formatting_analysis": {{
        "style_violations": [
            {{
                "rule": "string (e.g., PEP8, Google Style)",
                "description": "string",
                "line": number,
                "confidence": float,
                "correction": "string"
            }}
        ],
        "consistency_issues": [
            {{
                "inconsistency_type": "string",
                "examples": ["string"],
                "confidence": float,
                "standardization_suggestion": "string"
            }}
        ]
    }},
    "overall_assessment": {{
        "overall_score": float,
        "confidence_score": float,
        "grade": "string (A+, A, B+, B, C+, C, D, F)",
        "summary": "string (2-3 sentences professional assessment)",
        "critical_issues_count": number,
        "high_priority_fixes": ["string"],
        "estimated_effort": "string (e.g., 2-3 days)",
        "recommendations": ["string"],
        "code_review_priority": "urgent|high|medium|low"
    }}
}}

PROFESSIONAL ANALYSIS GUIDELINES:

1. **Be Thorough and Critical**: Identify every potential issue, no matter how small. Professional code review leaves no stone unturned.

2. **Provide Specific Line Numbers**: Always reference exact line numbers for issues. Count lines starting from 1.

3. **Confidence Scoring**: Use precise confidence scores (0.0-1.0). Be conservative - only score high (0.8+) when absolutely certain.

4. **Actionable Suggestions**: Every issue must include a specific, implementable solution with code examples where helpful.

5. **Industry Standards**: Apply current {language} industry best practices, design patterns, and security standards.

6. **Impact Assessment**: Evaluate the business impact, maintenance cost, and risk level of each issue.

7. **Code Examples**: Provide corrected code snippets for complex fixes, following proper {language} syntax.

8. **Cross-Cutting Concerns**: Look for issues that span multiple categories (e.g., security-performance tradeoffs).

9. **Context Awareness**: Consider the codebase purpose, scale, and deployment environment in your analysis.

10. **Prioritization**: Rank issues by severity, likelihood, and impact. Focus on critical issues first.

11. **Language-Specific Expertise**: Apply deep knowledge of {language} idioms, standard library, and common pitfalls.

12. **Testing Mindset**: Think about how code will be tested, debugged, and maintained.

13. **Future-Proofing**: Consider scalability, maintainability, and adaptability for future changes.

14. **Documentation Standards**: Evaluate inline comments, docstrings, and external documentation completeness.

15. **Error Scenarios**: Identify edge cases, error conditions, and failure modes not properly handled.

Remember: This analysis will be used by development teams to improve code quality. Be professional, thorough, and constructive in your feedback.
"""
        return prompt
    
    def _make_api_request(self, prompt: str) -> Dict[str, Any]:
        """Make API request to Groq."""
        payload = {
            "model": "llama-3.1-70b-versatile",
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.3,
            "max_tokens": 4000,
            "top_p": 0.9
        }
        
        try:
            response = requests.post(
                self.base_url,
                headers=self.headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            raise
    
    def _parse_analysis_response(self, response: Dict[str, Any], code: str, language: str) -> Dict[str, Any]:
        """Parse and structure the API response."""
        try:
            # Extract the content from the response
            content = response.get("choices", [{}])[0].get("message", {}).get("content", "")
            
            # Try to parse JSON from the response
            try:
                analysis_data = json.loads(content)
            except json.JSONDecodeError:
                # If JSON parsing fails, create a basic structure
                analysis_data = self._create_fallback_analysis(content)
            
            # Structure the final result
            result = {
                "code_hash": self._generate_code_hash(code),
                "timestamp": datetime.now().isoformat(),
                "language": language,
                "raw_response": content,
                "analysis": analysis_data,
                "issues": self._extract_issues(analysis_data),
                "confidence_scores": self._extract_confidence_scores(analysis_data),
                "api_usage": {
                    "prompt_tokens": response.get("usage", {}).get("prompt_tokens", 0),
                    "completion_tokens": response.get("usage", {}).get("completion_tokens", 0),
                    "total_tokens": response.get("usage", {}).get("total_tokens", 0)
                }
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error parsing analysis response: {e}")
            return self._create_error_result(str(e), code, language)
    
    def _extract_issues(self, analysis_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract all issues from analysis data into a unified list."""
        issues = []

        # Extract syntax errors
        syntax_analysis = analysis_data.get("syntax_analysis", {})
        for error in syntax_analysis.get("parsing_errors", []):
            issues.append({
                "category": "syntax",
                "type": "parsing_error",
                "line": error.get("line"),
                "message": error.get("message"),
                "severity": error.get("severity", "error"),
                "confidence": error.get("confidence", 0.9),
                "suggestion": error.get("suggestion", "")
            })

        for error in syntax_analysis.get("language_specific_errors", []):
            issues.append({
                "category": "syntax",
                "type": "language_specific",
                "line": error.get("line"),
                "message": error.get("description"),
                "severity": "warning",
                "confidence": error.get("confidence", 0.8),
                "suggestion": error.get("fix", "")
            })

        # Extract code quality issues
        quality_analysis = analysis_data.get("quality_analysis", {})
        for smell in quality_analysis.get("code_smells", []):
            impact = smell.get("impact", "medium")
            severity_map = {"high": "high", "medium": "medium", "low": "low"}
            issues.append({
                "category": "quality",
                "type": "code_smell",
                "line": smell.get("line"),
                "message": smell.get("description"),
                "severity": severity_map.get(impact, "medium"),
                "confidence": smell.get("confidence", 0.7),
                "suggestion": smell.get("refactoring_suggestion", "")
            })

        for opportunity in quality_analysis.get("refactoring_opportunities", []):
            issues.append({
                "category": "quality",
                "type": "refactoring_opportunity",
                "line": opportunity.get("lines", [0])[0] if opportunity.get("lines") else 0,
                "message": opportunity.get("description"),
                "severity": "info",
                "confidence": opportunity.get("confidence", 0.6),
                "suggestion": opportunity.get("benefit", "")
            })

        for complexity in quality_analysis.get("complexity_issues", []):
            issues.append({
                "category": "quality",
                "type": "complexity",
                "line": complexity.get("line"),
                "message": f"High complexity in {complexity.get('function', 'function')}",
                "severity": "medium",
                "confidence": complexity.get("confidence", 0.8),
                "suggestion": complexity.get("simplification_suggestion", "")
            })

        # Extract performance issues
        performance_analysis = analysis_data.get("performance_analysis", {})
        for inefficiency in performance_analysis.get("algorithmic_inefficiencies", []):
            issues.append({
                "category": "performance",
                "type": "algorithmic_inefficiency",
                "line": inefficiency.get("line"),
                "message": inefficiency.get("bottleneck_description"),
                "severity": "high",
                "confidence": inefficiency.get("confidence", 0.8),
                "suggestion": inefficiency.get("optimization_suggestion", "")
            })

        for memory_issue in performance_analysis.get("memory_issues", []):
            severity = memory_issue.get("severity", "medium")
            issues.append({
                "category": "performance",
                "type": "memory_issue",
                "line": memory_issue.get("line"),
                "message": memory_issue.get("description"),
                "severity": severity,
                "confidence": memory_issue.get("confidence", 0.7),
                "suggestion": memory_issue.get("fix", "")
            })

        for resource_issue in performance_analysis.get("resource_management", []):
            issues.append({
                "category": "performance",
                "type": "resource_management",
                "line": resource_issue.get("line"),
                "message": resource_issue.get("issue"),
                "severity": "medium",
                "confidence": resource_issue.get("confidence", 0.6),
                "suggestion": resource_issue.get("proper_pattern", "")
            })

        # Extract security issues
        security_analysis = analysis_data.get("security_analysis", {})
        for vuln in security_analysis.get("vulnerabilities", []):
            severity = vuln.get("severity", "medium")
            issues.append({
                "category": "security",
                "type": "vulnerability",
                "line": vuln.get("line"),
                "message": vuln.get("description"),
                "severity": severity,
                "confidence": vuln.get("confidence", 0.8),
                "suggestion": vuln.get("mitigation", "")
            })

        for practice in security_analysis.get("security_best_practices", []):
            issues.append({
                "category": "security",
                "type": "best_practice_violation",
                "line": 0,  # No specific line
                "message": practice.get("recommendation"),
                "severity": "low",
                "confidence": practice.get("confidence", 0.6),
                "suggestion": practice.get("implementation", "")
            })

        # Extract maintainability issues
        maintainability_analysis = analysis_data.get("maintainability_analysis", {})
        for debt in maintainability_analysis.get("technical_debt", []):
            priority = debt.get("refactoring_priority", "medium")
            severity_map = {"high": "high", "medium": "medium", "low": "low"}
            issues.append({
                "category": "maintainability",
                "type": "technical_debt",
                "line": debt.get("lines", [0])[0] if debt.get("lines") else 0,
                "message": debt.get("description"),
                "severity": severity_map.get(priority, "medium"),
                "confidence": debt.get("confidence", 0.7),
                "suggestion": f"Estimated effort: {debt.get('debt_estimate', 'unknown')}"
            })

        for modularity in maintainability_analysis.get("modularity_issues", []):
            issues.append({
                "category": "maintainability",
                "type": "modularity_issue",
                "line": modularity.get("line"),
                "message": modularity.get("description"),
                "severity": "medium",
                "confidence": modularity.get("confidence", 0.6),
                "suggestion": modularity.get("suggested_structure", "")
            })

        # Extract readability issues
        readability_analysis = analysis_data.get("readability_analysis", {})
        for naming in readability_analysis.get("naming_issues", []):
            issues.append({
                "category": "readability",
                "type": "naming_issue",
                "line": naming.get("line"),
                "message": f"Poor naming: {naming.get('identifier')}",
                "severity": "low",
                "confidence": naming.get("confidence", 0.7),
                "suggestion": f"Better name: {naming.get('better_name', 'N/A')}"
            })

        for structure in readability_analysis.get("structure_issues", []):
            issues.append({
                "category": "readability",
                "type": "structure_issue",
                "line": structure.get("line"),
                "message": structure.get("description"),
                "severity": "low",
                "confidence": structure.get("confidence", 0.6),
                "suggestion": structure.get("improvement", "")
            })

        # Extract error handling issues
        error_handling_analysis = analysis_data.get("error_handling_analysis", {})
        for missing in error_handling_analysis.get("missing_error_handling", []):
            issues.append({
                "category": "error_handling",
                "type": "missing_error_handling",
                "line": missing.get("line"),
                "message": f"Missing error handling for: {missing.get('operation')}",
                "severity": "medium",
                "confidence": missing.get("confidence", 0.8),
                "suggestion": missing.get("recommended_handling", "")
            })

        for inadequate in error_handling_analysis.get("inadequate_error_handling", []):
            issues.append({
                "category": "error_handling",
                "type": "inadequate_error_handling",
                "line": inadequate.get("line"),
                "message": f"Inadequate error handling: {inadequate.get('issues', [''])[0]}",
                "severity": "medium",
                "confidence": inadequate.get("confidence", 0.7),
                "suggestion": inadequate.get("improved_handling", "")
            })

        # Extract testing issues
        testing_analysis = analysis_data.get("testing_analysis", {})
        for gap in testing_analysis.get("coverage_gaps", []):
            issues.append({
                "category": "testing",
                "type": "coverage_gap",
                "line": 0,  # Function level
                "message": f"Missing test coverage for {gap.get('function')}",
                "severity": "medium",
                "confidence": gap.get("confidence", 0.6),
                "suggestion": gap.get("test_suggestion", "")
            })

        for quality_issue in testing_analysis.get("test_quality_issues", []):
            issues.append({
                "category": "testing",
                "type": "test_quality_issue",
                "line": 0,
                "message": f"Test quality issue in {quality_issue.get('test_file', 'test file')}",
                "severity": "low",
                "confidence": quality_issue.get("confidence", 0.5),
                "suggestion": str(quality_issue.get("improvements", []))
            })

        for testability in testing_analysis.get("testability_concerns", []):
            issues.append({
                "category": "testing",
                "type": "testability_concern",
                "line": 0,
                "message": testability.get("issues", [""])[0],
                "severity": "low",
                "confidence": testability.get("confidence", 0.6),
                "suggestion": testability.get("refactoring_for_testability", "")
            })

        # Extract documentation issues
        documentation_analysis = analysis_data.get("documentation_analysis", {})
        for missing in documentation_analysis.get("missing_documentation", []):
            issues.append({
                "category": "documentation",
                "type": "missing_documentation",
                "line": missing.get("line"),
                "message": f"Missing documentation for {missing.get('element')}: {missing.get('name')}",
                "severity": "low",
                "confidence": missing.get("confidence", 0.7),
                "suggestion": missing.get("documentation_needed", "")
            })

        for inadequate in documentation_analysis.get("inadequate_documentation", []):
            issues.append({
                "category": "documentation",
                "type": "inadequate_documentation",
                "line": 0,
                "message": f"Inadequate documentation: {inadequate.get('issues', [''])[0]}",
                "severity": "low",
                "confidence": inadequate.get("confidence", 0.6),
                "suggestion": inadequate.get("improved_documentation", "")
            })

        # Extract architecture issues
        architecture_analysis = analysis_data.get("architecture_analysis", {})
        for design_issue in architecture_analysis.get("design_issues", []):
            issues.append({
                "category": "architecture",
                "type": "design_issue",
                "line": 0,
                "message": design_issue.get("description"),
                "severity": "high",
                "confidence": design_issue.get("confidence", 0.7),
                "suggestion": design_issue.get("architectural_suggestion", "")
            })

        for scalability in architecture_analysis.get("scalability_concerns", []):
            issues.append({
                "category": "architecture",
                "type": "scalability_concern",
                "line": 0,
                "message": f"Scalability concern: {scalability.get('aspect')}",
                "severity": "medium",
                "confidence": scalability.get("confidence", 0.6),
                "suggestion": scalability.get("scalability_improvements", "")
            })

        # Extract formatting issues
        formatting_analysis = analysis_data.get("formatting_analysis", {})
        for violation in formatting_analysis.get("style_violations", []):
            issues.append({
                "category": "formatting",
                "type": "style_violation",
                "line": violation.get("line"),
                "message": violation.get("description"),
                "severity": "info",
                "confidence": violation.get("confidence", 0.8),
                "suggestion": violation.get("correction", "")
            })

        for consistency in formatting_analysis.get("consistency_issues", []):
            issues.append({
                "category": "formatting",
                "type": "consistency_issue",
                "line": 0,
                "message": consistency.get("inconsistency_type"),
                "severity": "low",
                "confidence": consistency.get("confidence", 0.6),
                "suggestion": consistency.get("standardization_suggestion", "")
            })

        return issues
    
    def _extract_confidence_scores(self, analysis_data: Dict[str, Any]) -> Dict[str, float]:
        """Extract confidence scores from analysis data."""
        scores = {}

        # Overall confidence
        overall = analysis_data.get("overall_assessment", {})
        scores["overall"] = overall.get("confidence_score", 0.5)

        # Category-specific scores
        categories = [
            "syntax", "quality", "performance", "security", "maintainability",
            "readability", "error_handling", "testing", "documentation",
            "architecture", "formatting"
        ]
        for category in categories:
            category_data = analysis_data.get(f"{category}_analysis", {})
            if category_data:
                # Calculate average confidence for this category
                confidences = []
                for key, value in category_data.items():
                    if isinstance(value, list):
                        for item in value:
                            if isinstance(item, dict) and "confidence" in item:
                                confidences.append(item["confidence"])
                    elif isinstance(value, dict) and "confidence" in value:
                        confidences.append(value["confidence"])

                if confidences:
                    scores[category] = sum(confidences) / len(confidences)
                else:
                    scores[category] = 0.5

        return scores
    
    def _create_fallback_analysis(self, content: str) -> Dict[str, Any]:
        """Create fallback analysis structure when JSON parsing fails."""
        return {
            "syntax_analysis": {
                "has_errors": False,
                "parsing_errors": [],
                "language_specific_errors": []
            },
            "quality_analysis": {
                "code_smells": [],
                "refactoring_opportunities": [],
                "complexity_issues": []
            },
            "performance_analysis": {
                "algorithmic_inefficiencies": [],
                "memory_issues": [],
                "resource_management": []
            },
            "security_analysis": {
                "vulnerabilities": [],
                "security_best_practices": []
            },
            "maintainability_analysis": {
                "technical_debt": [],
                "modularity_issues": []
            },
            "readability_analysis": {
                "naming_issues": [],
                "structure_issues": []
            },
            "error_handling_analysis": {
                "missing_error_handling": [],
                "inadequate_error_handling": []
            },
            "testing_analysis": {
                "coverage_gaps": [],
                "test_quality_issues": [],
                "testability_concerns": []
            },
            "documentation_analysis": {
                "missing_documentation": [],
                "inadequate_documentation": []
            },
            "architecture_analysis": {
                "design_issues": [],
                "scalability_concerns": []
            },
            "formatting_analysis": {
                "style_violations": [],
                "consistency_issues": []
            },
            "overall_assessment": {
                "overall_score": 70.0,
                "confidence_score": 0.3,
                "grade": "C",
                "summary": "Analysis completed with limited confidence due to parsing issues",
                "critical_issues_count": 0,
                "high_priority_fixes": [],
                "estimated_effort": "Unknown",
                "recommendations": ["Manual review recommended"],
                "code_review_priority": "medium"
            }
        }
    
    def _create_error_result(self, error_message: str, code: str, language: str) -> Dict[str, Any]:
        """Create error result structure."""
        return {
            "code_hash": self._generate_code_hash(code),
            "timestamp": datetime.now().isoformat(),
            "language": language,
            "error": error_message,
            "analysis": {},
            "issues": [],
            "confidence_scores": {"overall": 0.0}
        }
    
    def _generate_code_hash(self, code: str) -> str:
        """Generate hash for code content."""
        import hashlib
        return hashlib.md5(code.encode('utf-8')).hexdigest()
    
    def _store_analysis_result(self, result: Dict[str, Any]) -> None:
        """Store analysis result (placeholder for future database integration)."""
        # For now, just log the result
        logger.info(f"Analysis result stored for code hash: {result.get('code_hash')}")
    
    def store_user_feedback(self, code_hash: str, feedback: Dict[str, Any]) -> bool:
        """Store user feedback on analysis results."""
        try:
            feedback_data = {
                "code_hash": code_hash,
                "timestamp": datetime.now().isoformat(),
                "feedback": feedback
            }
            
            # Store feedback (placeholder for future database integration)
            logger.info(f"User feedback stored for code hash: {code_hash}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing user feedback: {e}")
            return False
    
    def get_analysis_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get analysis history (placeholder for future database integration)."""
        # Return empty list for now
        return []
    
    def get_similar_code_analyses(self, code_hash: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get similar code analyses (placeholder for future database integration)."""
        # Return empty list for now
        return []

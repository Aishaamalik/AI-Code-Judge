"""
Testing Analysis Module

This module provides test coverage analysis and testing quality assessment
for code submissions.
"""

import re
import ast
import logging
from typing import Dict, List, Optional, Any, Tuple
from app.config import config

# Set up logging
logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)

class TestingAnalyzer:
    """Testing analyzer for test coverage and quality assessment."""
    
    def __init__(self):
        """Initialize the testing analyzer."""
        self.test_patterns = self._initialize_test_patterns()
        self.testing_frameworks = self._initialize_testing_frameworks()
    
    def _initialize_test_patterns(self) -> Dict[str, Dict[str, str]]:
        """Initialize test detection patterns for different languages."""
        return {
            "python": {
                "test_function": r"def\s+test_\w+",
                "test_class": r"class\s+Test\w+",
                "assert_statement": r"assert\s+",
                "unittest_import": r"import\s+unittest|from\s+unittest",
                "pytest_import": r"import\s+pytest|from\s+pytest",
                "mock_usage": r"from\s+unittest\.mock|import\s+mock",
                "fixture_usage": r"@pytest\.fixture",
                "parametrize": r"@pytest\.mark\.parametrize"
            },
            "javascript": {
                "test_function": r"it\s*\(\s*['\"].*['\"].*\)|test\s*\(\s*['\"].*['\"]",
                "describe_block": r"describe\s*\(\s*['\"].*['\"]",
                "before_each": r"beforeEach\s*\(",
                "after_each": r"afterEach\s*\(",
                "expect_assertion": r"expect\s*\(",
                "assert_statement": r"assert\s*\(",
                "jest_import": r"import.*jest|require.*jest",
                "mocha_import": r"import.*mocha|require.*mocha"
            },
            "java": {
                "test_method": r"@Test\s*\n.*public\s+void\s+test\w+",
                "junit_import": r"import\s+org\.junit|import\s+junit",
                "test_class": r"class\s+\w+Test\s*\{",
                "assert_method": r"Assert\.\w+\(",
                "before_method": r"@Before\s*\n.*public\s+void",
                "after_method": r"@After\s*\n.*public\s+void",
                "mockito_import": r"import.*mockito|import.*Mockito"
            }
        }
    
    def _initialize_testing_frameworks(self) -> Dict[str, List[str]]:
        """Initialize supported testing frameworks for different languages."""
        return {
            "python": ["unittest", "pytest", "nose", "doctest"],
            "javascript": ["jest", "mocha", "jasmine", "tape", "ava"],
            "java": ["junit", "testng", "mockito", "powermock"]
        }
    
    def analyze_testing(self, code: str, language: str) -> Dict[str, Any]:
        """
        Analyze test coverage and testing quality.
        
        Args:
            code: The code to analyze
            language: Programming language
            
        Returns:
            Dictionary containing testing analysis results
        """
        try:
            analysis_result = {
                "has_tests": False,
                "test_frameworks_detected": [],
                "test_coverage_assessment": {},
                "test_quality_analysis": {},
                "missing_test_categories": [],
                "testing_recommendations": [],
                "confidence": 0.8
            }
            
            # Detect if code contains tests
            has_tests = self._detect_tests(code, language)
            analysis_result["has_tests"] = has_tests
            
            # Detect testing frameworks
            frameworks = self._detect_testing_frameworks(code, language)
            analysis_result["test_frameworks_detected"] = frameworks
            
            # Assess test coverage
            coverage_assessment = self._assess_test_coverage(code, language)
            analysis_result["test_coverage_assessment"] = coverage_assessment
            
            # Analyze test quality
            quality_analysis = self._analyze_test_quality(code, language)
            analysis_result["test_quality_analysis"] = quality_analysis
            
            # Identify missing test categories
            missing_tests = self._identify_missing_tests(code, language)
            analysis_result["missing_test_categories"] = missing_tests
            
            # Generate recommendations
            recommendations = self._generate_testing_recommendations(
                has_tests, frameworks, coverage_assessment, quality_analysis, language
            )
            analysis_result["testing_recommendations"] = recommendations
            
            # Adjust confidence based on findings
            confidence = 0.8
            if not has_tests:
                confidence = 0.9  # High confidence when no tests are found
            elif len(frameworks) > 0:
                confidence = 0.85  # Good confidence when frameworks are detected
            
            analysis_result["confidence"] = confidence
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error in testing analysis: {e}")
            return {
                "has_tests": False,
                "test_frameworks_detected": [],
                "test_coverage_assessment": {"score": 0, "confidence": 0.1},
                "test_quality_analysis": {},
                "missing_test_categories": [],
                "testing_recommendations": [],
                "confidence": 0.1,
                "error": str(e)
            }
    
    def _detect_tests(self, code: str, language: str) -> bool:
        """Detect if the code contains test functions or test classes."""
        patterns = self.test_patterns.get(language, {})
        
        # Check for test functions
        test_function_pattern = patterns.get("test_function", "")
        if test_function_pattern and re.search(test_function_pattern, code, re.MULTILINE):
            return True
        
        # Check for test classes
        test_class_pattern = patterns.get("test_class", "")
        if test_class_pattern and re.search(test_class_pattern, code, re.MULTILINE):
            return True
        
        # Check for describe blocks (JavaScript)
        if language == "javascript":
            describe_pattern = patterns.get("describe_block", "")
            if describe_pattern and re.search(describe_pattern, code, re.MULTILINE):
                return True
        
        # Check for test methods (Java)
        if language == "java":
            test_method_pattern = patterns.get("test_method", "")
            if test_method_pattern and re.search(test_method_pattern, code, re.MULTILINE):
                return True
        
        return False
    
    def _detect_testing_frameworks(self, code: str, language: str) -> List[str]:
        """Detect which testing frameworks are being used."""
        frameworks = []
        patterns = self.test_patterns.get(language, {})
        supported_frameworks = self.testing_frameworks.get(language, [])
        
        for framework in supported_frameworks:
            # Check for imports
            import_pattern = patterns.get(f"{framework}_import", "")
            if import_pattern and re.search(import_pattern, code, re.IGNORECASE):
                frameworks.append(framework)
            
            # Check for framework-specific patterns
            if framework == "pytest" and language == "python":
                if re.search(r"@pytest\.", code):
                    if "pytest" not in frameworks:
                        frameworks.append("pytest")
            
            elif framework == "jest" and language == "javascript":
                if re.search(r"expect\s*\(", code):
                    if "jest" not in frameworks:
                        frameworks.append("jest")
            
            elif framework == "junit" and language == "java":
                if re.search(r"@Test", code):
                    if "junit" not in frameworks:
                        frameworks.append("junit")
        
        return frameworks
    
    def _assess_test_coverage(self, code: str, language: str) -> Dict[str, Any]:
        """Assess test coverage based on code structure."""
        lines = code.split('\n')
        non_empty_lines = [line for line in lines if line.strip()]
        
        # Count test-related lines
        test_lines = 0
        patterns = self.test_patterns.get(language, {})
        
        for pattern_name, pattern in patterns.items():
            matches = re.findall(pattern, code, re.MULTILINE)
            test_lines += len(matches)
        
        # Estimate coverage based on test presence
        if test_lines == 0:
            coverage_score = 0
            confidence = 0.9
        elif test_lines < 5:
            coverage_score = 20
            confidence = 0.8
        elif test_lines < 15:
            coverage_score = 50
            confidence = 0.7
        elif test_lines < 30:
            coverage_score = 75
            confidence = 0.6
        else:
            coverage_score = 90
            confidence = 0.5
        
        return {
            "estimated_coverage": coverage_score,
            "confidence": confidence,
            "test_lines_found": test_lines,
            "total_lines": len(non_empty_lines),
            "test_density": test_lines / len(non_empty_lines) if non_empty_lines else 0
        }
    
    def _analyze_test_quality(self, code: str, language: str) -> Dict[str, Any]:
        """Analyze the quality of existing tests."""
        quality_metrics = {
            "has_assertions": False,
            "has_setup_teardown": False,
            "has_parametrized_tests": False,
            "has_mocking": False,
            "test_naming_conventions": False,
            "has_edge_cases": False,
            "quality_score": 0
        }
        
        patterns = self.test_patterns.get(language, {})
        
        # Check for assertions
        assert_pattern = patterns.get("assert_statement", "")
        if assert_pattern and re.search(assert_pattern, code, re.MULTILINE):
            quality_metrics["has_assertions"] = True
        
        # Check for setup/teardown
        if language == "python":
            if re.search(r"setUp\s*\(", code) or re.search(r"tearDown\s*\(", code):
                quality_metrics["has_setup_teardown"] = True
        elif language == "javascript":
            if re.search(r"beforeEach\s*\(", code) or re.search(r"afterEach\s*\(", code):
                quality_metrics["has_setup_teardown"] = True
        elif language == "java":
            if re.search(r"@Before", code) or re.search(r"@After", code):
                quality_metrics["has_setup_teardown"] = True
        
        # Check for parametrized tests
        parametrize_pattern = patterns.get("parametrize", "")
        if parametrize_pattern and re.search(parametrize_pattern, code):
            quality_metrics["has_parametrized_tests"] = True
        
        # Check for mocking
        mock_pattern = patterns.get("mock_usage", "")
        if mock_pattern and re.search(mock_pattern, code, re.IGNORECASE):
            quality_metrics["has_mocking"] = True
        
        # Check test naming conventions
        test_function_pattern = patterns.get("test_function", "")
        if test_function_pattern:
            test_functions = re.findall(test_function_pattern, code, re.MULTILINE)
            if test_functions:
                quality_metrics["test_naming_conventions"] = True
        
        # Check for edge cases (simple heuristic)
        edge_case_keywords = ["edge", "boundary", "empty", "null", "zero", "max", "min"]
        if any(keyword in code.lower() for keyword in edge_case_keywords):
            quality_metrics["has_edge_cases"] = True
        
        # Calculate quality score
        quality_score = sum([
            quality_metrics["has_assertions"],
            quality_metrics["has_setup_teardown"],
            quality_metrics["has_parametrized_tests"],
            quality_metrics["has_mocking"],
            quality_metrics["test_naming_conventions"],
            quality_metrics["has_edge_cases"]
        ]) * (100 / 6)
        
        quality_metrics["quality_score"] = quality_score
        
        return quality_metrics
    
    def _identify_missing_tests(self, code: str, language: str) -> List[str]:
        """Identify missing test categories."""
        missing_tests = []
        
        # Analyze code structure to identify what should be tested
        lines = code.split('\n')
        
        # Check for functions that need testing
        functions = self._extract_functions(code, language)
        if functions and not self._detect_tests(code, language):
            missing_tests.append("Unit tests for functions")
        
        # Check for classes that need testing
        classes = self._extract_classes(code, language)
        if classes and not self._detect_tests(code, language):
            missing_tests.append("Unit tests for classes")
        
        # Check for error handling
        if re.search(r"try\s*\{|except\s*\(|catch\s*\(", code):
            missing_tests.append("Error handling tests")
        
        # Check for input validation
        if re.search(r"if.*input|validate|check", code, re.IGNORECASE):
            missing_tests.append("Input validation tests")
        
        # Check for edge cases
        missing_tests.append("Edge case tests")
        
        # Check for integration tests
        if len(lines) > 50:  # Arbitrary threshold for "complex" code
            missing_tests.append("Integration tests")
        
        return missing_tests
    
    def _extract_functions(self, code: str, language: str) -> List[str]:
        """Extract function names from code."""
        functions = []
        
        if language == "python":
            function_pattern = r"def\s+(\w+)\s*\("
            functions = re.findall(function_pattern, code)
        elif language == "javascript":
            function_pattern = r"function\s+(\w+)\s*\(|const\s+(\w+)\s*=\s*\(|let\s+(\w+)\s*=\s*\("
            matches = re.findall(function_pattern, code)
            functions = [match[0] or match[1] or match[2] for match in matches if any(match)]
        elif language == "java":
            method_pattern = r"(?:public|private|protected)?\s*(?:static\s+)?\w+\s+(\w+)\s*\("
            functions = re.findall(method_pattern, code)
        
        return [f for f in functions if not f.startswith('_') and f not in ['__init__', 'main']]
    
    def _extract_classes(self, code: str, language: str) -> List[str]:
        """Extract class names from code."""
        classes = []
        
        if language == "python":
            class_pattern = r"class\s+(\w+)\s*(?:\([^)]*\))?:"
            classes = re.findall(class_pattern, code)
        elif language == "javascript":
            class_pattern = r"class\s+(\w+)\s*(?:extends\s+\w+)?\s*\{"
            classes = re.findall(class_pattern, code)
        elif language == "java":
            class_pattern = r"(?:public\s+)?class\s+(\w+)\s*(?:extends\s+\w+)?\s*(?:implements\s+[^{]*)?\s*\{"
            classes = re.findall(class_pattern, code)
        
        return [c for c in classes if not c.startswith('_')]
    
    def _generate_testing_recommendations(self, has_tests: bool, frameworks: List[str], 
                                        coverage_assessment: Dict, quality_analysis: Dict, 
                                        language: str) -> List[str]:
        """Generate testing recommendations based on analysis."""
        recommendations = []
        
        if not has_tests:
            recommendations.append(f"Add unit tests using a testing framework like {', '.join(self.testing_frameworks.get(language, ['unittest']))}")
            recommendations.append("Start with testing the main functions and edge cases")
            recommendations.append("Include both positive and negative test cases")
        else:
            coverage = coverage_assessment.get("estimated_coverage", 0)
            if coverage < 70:
                recommendations.append(f"Increase test coverage from {coverage}% to at least 70%")
            
            if not quality_analysis.get("has_assertions"):
                recommendations.append("Add proper assertions to verify test outcomes")
            
            if not quality_analysis.get("has_setup_teardown"):
                recommendations.append("Add setup and teardown methods for test isolation")
            
            if not quality_analysis.get("has_mocking"):
                recommendations.append("Consider adding mocks for external dependencies")
            
            if not quality_analysis.get("has_edge_cases"):
                recommendations.append("Add tests for edge cases and boundary conditions")
        
        # Language-specific recommendations
        if language == "python":
            recommendations.append("Consider using pytest for more advanced testing features")
            recommendations.append("Use fixtures for test data and setup")
        elif language == "javascript":
            recommendations.append("Consider using Jest for comprehensive testing")
            recommendations.append("Add snapshot testing for UI components")
        elif language == "java":
            recommendations.append("Use JUnit 5 for modern testing features")
            recommendations.append("Consider TestContainers for integration testing")
        
        return recommendations[:8]  # Limit to top 8 recommendations

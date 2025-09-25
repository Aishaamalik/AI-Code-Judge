"""
Security Scanner Module

This module provides security vulnerability detection and analysis
for common security issues in code.
"""

import re
import logging
from typing import Dict, List, Optional, Any, Tuple
from app.config import config

# Set up logging
logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)

class SecurityScanner:
    """Security scanner for vulnerability detection and analysis."""
    
    def __init__(self):
        """Initialize the security scanner."""
        self.vulnerability_patterns = self._initialize_vulnerability_patterns()
        self.severity_levels = {
            "critical": 1,
            "high": 2,
            "medium": 3,
            "low": 4,
            "info": 5
        }
    
    def _initialize_vulnerability_patterns(self) -> Dict[str, Dict[str, Dict]]:
        """Initialize vulnerability detection patterns for different languages."""
        return {
            "python": {
                "sql_injection": {
                    "patterns": [
                        r"execute\s*\(\s*['\"].*%.*['\"]\s*%\s*\w+",
                        r"execute\s*\(\s*f['\"].*\{.*\}.*['\"]",
                        r"execute\s*\(\s*['\"].*\+.*\+.*['\"]"
                    ],
                    "severity": "critical",
                    "description": "SQL injection vulnerability detected"
                },
                "command_injection": {
                    "patterns": [
                        r"os\.system\s*\(\s*\w+",
                        r"subprocess\.call\s*\(\s*\[\s*['\"].*['\"].*\]",
                        r"eval\s*\(",
                        r"exec\s*\("
                    ],
                    "severity": "critical",
                    "description": "Command injection vulnerability detected"
                },
                "path_traversal": {
                    "patterns": [
                        r"open\s*\(\s*['\"].*\.\./.*['\"]",
                        r"open\s*\(\s*\w+.*\+.*['\"]\.\./",
                        r"file\s*\(\s*['\"].*\.\./.*['\"]"
                    ],
                    "severity": "high",
                    "description": "Path traversal vulnerability detected"
                },
                "hardcoded_secrets": {
                    "patterns": [
                        r"password\s*=\s*['\"][^'\"]{8,}['\"]",
                        r"api_key\s*=\s*['\"][^'\"]{16,}['\"]",
                        r"secret\s*=\s*['\"][^'\"]{8,}['\"]",
                        r"token\s*=\s*['\"][^'\"]{16,}['\"]"
                    ],
                    "severity": "high",
                    "description": "Hardcoded secrets detected"
                },
                "weak_crypto": {
                    "patterns": [
                        r"hashlib\.md5\s*\(",
                        r"hashlib\.sha1\s*\(",
                        r"DES\s*\(",
                        r"MD5\s*\("
                    ],
                    "severity": "medium",
                    "description": "Weak cryptographic algorithm used"
                },
                "insecure_random": {
                    "patterns": [
                        r"random\.random\s*\(",
                        r"random\.randint\s*\(",
                        r"random\.choice\s*\("
                    ],
                    "severity": "medium",
                    "description": "Insecure random number generation"
                }
            },
            "javascript": {
                "xss_vulnerability": {
                    "patterns": [
                        r"innerHTML\s*=\s*\w+",
                        r"document\.write\s*\(\s*\w+",
                        r"eval\s*\(\s*\w+",
                        r"setTimeout\s*\(\s*['\"].*['\"]"
                    ],
                    "severity": "high",
                    "description": "Cross-site scripting (XSS) vulnerability detected"
                },
                "dom_based_xss": {
                    "patterns": [
                        r"location\.href\s*=\s*\w+",
                        r"location\.search\s*\[",
                        r"window\.name\s*\["
                    ],
                    "severity": "high",
                    "description": "DOM-based XSS vulnerability detected"
                },
                "prototype_pollution": {
                    "patterns": [
                        r"__proto__\s*=",
                        r"constructor\.prototype\s*=",
                        r"Object\.prototype\s*="
                    ],
                    "severity": "medium",
                    "description": "Prototype pollution vulnerability detected"
                },
                "cors_misconfiguration": {
                    "patterns": [
                        r"Access-Control-Allow-Origin:\s*\*",
                        r"cors\s*\(\s*\{\s*origin:\s*true"
                    ],
                    "severity": "medium",
                    "description": "CORS misconfiguration detected"
                },
                "insecure_http": {
                    "patterns": [
                        r"http://",
                        r"fetch\s*\(\s*['\"]http://",
                        r"XMLHttpRequest.*http://"
                    ],
                    "severity": "medium",
                    "description": "Insecure HTTP connection detected"
                }
            },
            "java": {
                "sql_injection": {
                    "patterns": [
                        r"PreparedStatement.*\+.*\+",
                        r"Statement\.executeQuery\s*\(\s*['\"].*\+.*['\"]",
                        r"String\.format\s*\(\s*['\"].*%.*['\"]"
                    ],
                    "severity": "critical",
                    "description": "SQL injection vulnerability detected"
                },
                "path_traversal": {
                    "patterns": [
                        r"new File\s*\(\s*['\"].*\.\./.*['\"]",
                        r"FileInputStream\s*\(\s*['\"].*\.\./.*['\"]",
                        r"FileReader\s*\(\s*['\"].*\.\./.*['\"]"
                    ],
                    "severity": "high",
                    "description": "Path traversal vulnerability detected"
                },
                "deserialization": {
                    "patterns": [
                        r"ObjectInputStream\s*\(",
                        r"readObject\s*\(",
                        r"XMLDecoder\s*\("
                    ],
                    "severity": "critical",
                    "description": "Insecure deserialization detected"
                },
                "weak_encryption": {
                    "patterns": [
                        r"DES\s*\(",
                        r"MD5\s*\(",
                        r"SHA1\s*\(",
                        r"RC4\s*\("
                    ],
                    "severity": "medium",
                    "description": "Weak encryption algorithm used"
                },
                "hardcoded_secrets": {
                    "patterns": [
                        r"String\s+password\s*=\s*['\"][^'\"]{8,}['\"]",
                        r"String\s+apiKey\s*=\s*['\"][^'\"]{16,}['\"]",
                        r"String\s+secret\s*=\s*['\"][^'\"]{8,}['\"]"
                    ],
                    "severity": "high",
                    "description": "Hardcoded secrets detected"
                }
            }
        }
    
    def scan_for_vulnerabilities(self, code: str, language: str) -> Dict[str, Any]:
        """
        Scan code for security vulnerabilities.
        
        Args:
            code: The code to scan
            language: Programming language
            
        Returns:
            Dictionary containing security analysis results
        """
        try:
            vulnerabilities = []
            patterns = self.vulnerability_patterns.get(language, {})
            
            for vuln_type, vuln_info in patterns.items():
                vuln_matches = self._scan_vulnerability_type(code, vuln_type, vuln_info)
                vulnerabilities.extend(vuln_matches)
            
            # Sort vulnerabilities by severity
            vulnerabilities.sort(key=lambda x: self.severity_levels.get(x.get("severity", "info"), 5))
            
            # Calculate overall security score
            security_score = self._calculate_security_score(vulnerabilities)
            
            # Generate recommendations
            recommendations = self._generate_security_recommendations(vulnerabilities, language)
            
            return {
                "vulnerabilities": vulnerabilities,
                "security_score": security_score,
                "recommendations": recommendations,
                "total_vulnerabilities": len(vulnerabilities),
                "critical_count": len([v for v in vulnerabilities if v.get("severity") == "critical"]),
                "high_count": len([v for v in vulnerabilities if v.get("severity") == "high"]),
                "medium_count": len([v for v in vulnerabilities if v.get("severity") == "medium"]),
                "confidence": 0.8
            }
            
        except Exception as e:
            logger.error(f"Error in security scanning: {e}")
            return {
                "vulnerabilities": [],
                "security_score": 0,
                "recommendations": [],
                "total_vulnerabilities": 0,
                "critical_count": 0,
                "high_count": 0,
                "medium_count": 0,
                "confidence": 0.1,
                "error": str(e)
            }
    
    def _scan_vulnerability_type(self, code: str, vuln_type: str, vuln_info: Dict) -> List[Dict[str, Any]]:
        """Scan for a specific vulnerability type."""
        vulnerabilities = []
        patterns = vuln_info.get("patterns", [])
        
        for pattern in patterns:
            matches = re.finditer(pattern, code, re.IGNORECASE | re.MULTILINE)
            
            for match in matches:
                line_num = code[:match.start()].count('\n') + 1
                
                vulnerability = {
                    "type": vuln_type,
                    "line": line_num,
                    "description": vuln_info.get("description", f"{vuln_type} vulnerability detected"),
                    "severity": vuln_info.get("severity", "medium"),
                    "confidence": 0.8,
                    "code_snippet": match.group(0).strip(),
                    "mitigation": self._get_mitigation_suggestion(vuln_type),
                    "cwe_id": self._get_cwe_id(vuln_type),
                    "owasp_category": self._get_owasp_category(vuln_type)
                }
                vulnerabilities.append(vulnerability)
        
        return vulnerabilities
    
    def _calculate_security_score(self, vulnerabilities: List[Dict[str, Any]]) -> float:
        """Calculate overall security score based on vulnerabilities."""
        if not vulnerabilities:
            return 100.0
        
        # Penalty points by severity
        penalty_points = 0
        for vuln in vulnerabilities:
            severity = vuln.get("severity", "medium")
            penalty_map = {
                "critical": 25,
                "high": 15,
                "medium": 8,
                "low": 3,
                "info": 1
            }
            penalty_points += penalty_map.get(severity, 8)
        
        # Calculate final score
        final_score = max(0, 100 - penalty_points)
        
        # Apply confidence adjustment
        avg_confidence = sum(v.get("confidence", 0.8) for v in vulnerabilities) / len(vulnerabilities)
        confidence_adjustment = (avg_confidence - 0.5) * 10
        
        return min(100, max(0, final_score + confidence_adjustment))
    
    def _generate_security_recommendations(self, vulnerabilities: List[Dict[str, Any]], language: str) -> List[str]:
        """Generate security recommendations based on found vulnerabilities."""
        recommendations = []
        
        # Group vulnerabilities by type
        vuln_types = {}
        for vuln in vulnerabilities:
            vuln_type = vuln.get("type", "unknown")
            if vuln_type not in vuln_types:
                vuln_types[vuln_type] = []
            vuln_types[vuln_type].append(vuln)
        
        # Generate recommendations for each vulnerability type
        for vuln_type, vulns in vuln_types.items():
            recommendation = self._get_general_recommendation(vuln_type, language, len(vulns))
            if recommendation:
                recommendations.append(recommendation)
        
        # Add general security recommendations
        if vulnerabilities:
            recommendations.extend([
                "Review all user inputs for proper validation and sanitization",
                "Implement proper error handling without exposing sensitive information",
                "Use secure coding practices and follow OWASP guidelines",
                "Regularly update dependencies to patch known vulnerabilities"
            ])
        
        return recommendations[:10]  # Limit to top 10 recommendations
    
    def _get_mitigation_suggestion(self, vuln_type: str) -> str:
        """Get mitigation suggestion for vulnerability type."""
        mitigations = {
            "sql_injection": "Use parameterized queries or prepared statements",
            "command_injection": "Avoid executing user input as commands; use safe APIs",
            "path_traversal": "Validate and sanitize file paths; use allowlists",
            "hardcoded_secrets": "Use environment variables or secure configuration management",
            "weak_crypto": "Use strong cryptographic algorithms (AES-256, SHA-256+)",
            "insecure_random": "Use cryptographically secure random number generators",
            "xss_vulnerability": "Validate and sanitize all user inputs; use Content Security Policy",
            "dom_based_xss": "Avoid using user-controlled data in DOM manipulation",
            "prototype_pollution": "Use Object.create(null) or freeze prototype objects",
            "cors_misconfiguration": "Configure CORS with specific origins, not wildcards",
            "insecure_http": "Use HTTPS for all communications",
            "deserialization": "Avoid deserializing untrusted data; use safe alternatives",
            "weak_encryption": "Use strong encryption algorithms and proper key management"
        }
        return mitigations.get(vuln_type, "Review and implement secure coding practices")
    
    def _get_cwe_id(self, vuln_type: str) -> str:
        """Get CWE ID for vulnerability type."""
        cwe_map = {
            "sql_injection": "CWE-89",
            "command_injection": "CWE-78",
            "path_traversal": "CWE-22",
            "hardcoded_secrets": "CWE-798",
            "weak_crypto": "CWE-327",
            "insecure_random": "CWE-330",
            "xss_vulnerability": "CWE-79",
            "dom_based_xss": "CWE-79",
            "prototype_pollution": "CWE-1321",
            "cors_misconfiguration": "CWE-942",
            "insecure_http": "CWE-319",
            "deserialization": "CWE-502",
            "weak_encryption": "CWE-327"
        }
        return cwe_map.get(vuln_type, "CWE-Other")
    
    def _get_owasp_category(self, vuln_type: str) -> str:
        """Get OWASP Top 10 category for vulnerability type."""
        owasp_map = {
            "sql_injection": "A03:2021 - Injection",
            "command_injection": "A03:2021 - Injection",
            "path_traversal": "A01:2021 - Broken Access Control",
            "hardcoded_secrets": "A07:2021 - Identification and Authentication Failures",
            "weak_crypto": "A02:2021 - Cryptographic Failures",
            "insecure_random": "A02:2021 - Cryptographic Failures",
            "xss_vulnerability": "A03:2021 - Injection",
            "dom_based_xss": "A03:2021 - Injection",
            "prototype_pollution": "A05:2021 - Security Misconfiguration",
            "cors_misconfiguration": "A05:2021 - Security Misconfiguration",
            "insecure_http": "A02:2021 - Cryptographic Failures",
            "deserialization": "A08:2021 - Software and Data Integrity Failures",
            "weak_encryption": "A02:2021 - Cryptographic Failures"
        }
        return owasp_map.get(vuln_type, "Other")
    
    def _get_general_recommendation(self, vuln_type: str, language: str, count: int) -> str:
        """Get general recommendation for vulnerability type."""
        recommendations = {
            "sql_injection": f"Found {count} SQL injection vulnerability. Use parameterized queries to prevent injection attacks.",
            "command_injection": f"Found {count} command injection vulnerability. Never execute user input as system commands.",
            "path_traversal": f"Found {count} path traversal vulnerability. Validate all file paths and use allowlists.",
            "hardcoded_secrets": f"Found {count} hardcoded secret. Use environment variables or secure configuration management.",
            "weak_crypto": f"Found {count} weak cryptographic usage. Upgrade to strong encryption algorithms.",
            "xss_vulnerability": f"Found {count} XSS vulnerability. Implement proper input validation and output encoding.",
            "dom_based_xss": f"Found {count} DOM-based XSS vulnerability. Avoid using user data in DOM manipulation.",
            "cors_misconfiguration": f"Found {count} CORS misconfiguration. Configure CORS with specific origins.",
            "insecure_http": f"Found {count} insecure HTTP usage. Always use HTTPS for secure communications.",
            "deserialization": f"Found {count} insecure deserialization. Avoid deserializing untrusted data."
        }
        return recommendations.get(vuln_type, f"Found {count} {vuln_type} vulnerability. Review and implement proper security measures.")

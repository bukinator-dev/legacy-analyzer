"""
Analyzer Module
Analyzes Java code to provide insights for testing
"""

from java_parser import JavaClass, Method
from typing import Dict, List


class JavaAnalyzer:
    """Analyzes Java code complexity and testing needs"""
    
    def __init__(self, java_class: JavaClass):
        self.java_class = java_class
    
    def analyze(self) -> Dict:
        """Perform complete analysis"""
        return {
            'class_name': self.java_class.name,
            'package': self.java_class.package,
            'complexity': self._analyze_complexity(),
            'testability': self._analyze_testability(),
            'dependencies': self._analyze_dependencies(),
            'coverage_suggestions': self._suggest_test_coverage(),
            'risk_areas': self._identify_risk_areas()
        }
    
    def _analyze_complexity(self) -> Dict:
        """Analyze overall code complexity"""
        total_methods = len(self.java_class.methods)
        
        simple_methods = 0
        moderate_methods = 0
        complex_methods = 0
        
        for method in self.java_class.methods:
            if method.is_constructor or 'private' in method.modifiers:
                continue
            
            if method.body_lines <= 5:
                simple_methods += 1
            elif method.body_lines <= 15:
                moderate_methods += 1
            else:
                complex_methods += 1
        
        return {
            'total_methods': total_methods,
            'simple': simple_methods,
            'moderate': moderate_methods,
            'complex': complex_methods,
            'average_lines': sum(m.body_lines for m in self.java_class.methods) / max(total_methods, 1)
        }
    
    def _analyze_testability(self) -> Dict:
        """Analyze how testable the code is"""
        issues = []
        score = 100
        
        # Check for constructor injection
        constructor = self._find_constructor()
        if not constructor or len(constructor.parameters) == 0:
            issues.append("No constructor injection detected - may be hard to mock dependencies")
            score -= 20
        
        # Check for field injection
        injected_fields = [f for f in self.java_class.fields if 'private' in f.modifiers]
        if len(injected_fields) > 5:
            issues.append(f"Many dependencies ({len(injected_fields)}) - consider breaking up class")
            score -= 10
        
        # Check for static methods
        static_methods = [m for m in self.java_class.methods if 'static' in m.modifiers]
        if static_methods:
            issues.append(f"{len(static_methods)} static methods - harder to mock")
            score -= 5
        
        # Check for void methods with no parameters (possible side effects)
        void_no_params = [m for m in self.java_class.methods 
                         if m.return_type == 'void' and len(m.parameters) == 0]
        if void_no_params:
            issues.append(f"{len(void_no_params)} void methods with no params - may have side effects")
            score -= 5
        
        return {
            'score': max(score, 0),
            'rating': self._get_testability_rating(max(score, 0)),
            'issues': issues
        }
    
    def _analyze_dependencies(self) -> Dict:
        """Analyze external dependencies"""
        dependencies = []
        
        for field in self.java_class.fields:
            if 'private' in field.modifiers:
                dependencies.append({
                    'name': field.name,
                    'type': field.type,
                    'mockable': not field.type in ['String', 'int', 'boolean', 'long', 'double']
                })
        
        mockable = [d for d in dependencies if d['mockable']]
        
        return {
            'total': len(dependencies),
            'mockable': len(mockable),
            'details': dependencies
        }
    
    def _suggest_test_coverage(self) -> List[str]:
        """Suggest what tests to write"""
        suggestions = []
        
        # Suggest tests for public methods
        public_methods = [m for m in self.java_class.methods 
                         if 'public' in m.modifiers and not m.is_constructor]
        
        if public_methods:
            suggestions.append(f"Write tests for {len(public_methods)} public methods")
        
        # Suggest tests for methods with exceptions
        exception_methods = [m for m in self.java_class.methods if m.throws]
        if exception_methods:
            suggestions.append(f"Test exception handling in {len(exception_methods)} methods")
        
        # Suggest tests for complex methods
        complex_methods = [m for m in self.java_class.methods if m.body_lines > 15]
        if complex_methods:
            suggestions.append(f"Focus on {len(complex_methods)} complex methods:")
            for m in complex_methods[:3]:
                suggestions.append(f"  - {m.name}() - {m.body_lines} lines")
        
        # Suggest edge cases
        validation_methods = [m for m in self.java_class.methods 
                             if 'valid' in m.name.lower() or any('String' in p.type for p in m.parameters)]
        if validation_methods:
            suggestions.append(f"Test edge cases for {len(validation_methods)} validation/string methods")
        
        return suggestions
    
    def _identify_risk_areas(self) -> List[str]:
        """Identify risky areas that need testing"""
        risks = []
        
        # Check for database/connection usage
        if any('Connection' in f.type or 'Database' in f.type for f in self.java_class.fields):
            risks.append("Database access detected - mock database calls")
        
        # Check for external service calls
        if any('Service' in f.type or 'Gateway' in f.type for f in self.java_class.fields):
            risks.append("External service dependencies - mock API calls")
        
        # Check for methods with many parameters
        complex_params = [m for m in self.java_class.methods if len(m.parameters) > 4]
        if complex_params:
            risks.append(f"{len(complex_params)} methods with many parameters - test various combinations")
        
        # Check for exception handling
        try_catch_methods = [m for m in self.java_class.methods if m.throws]
        if try_catch_methods:
            risks.append(f"{len(try_catch_methods)} methods throw exceptions - test error paths")
        
        # Check for complex business logic
        complex_methods = [m for m in self.java_class.methods if m.body_lines > 20]
        if complex_methods:
            risks.append(f"{len(complex_methods)} very complex methods - high risk of bugs")
        
        return risks
    
    def _find_constructor(self):
        """Find the constructor"""
        for method in self.java_class.methods:
            if method.is_constructor:
                return method
        return None
    
    def _get_testability_rating(self, score: int) -> str:
        """Convert testability score to rating"""
        if score >= 80:
            return "Good"
        elif score >= 60:
            return "Fair"
        else:
            return "Needs Improvement"

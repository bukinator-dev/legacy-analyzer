"""
Output Formatter Module
Formats analysis results for console display
"""

from typing import Dict, List


class ConsoleFormatter:
    """Formats output for console"""
    
    COLORS = {
        'HEADER': '\033[95m',
        'BLUE': '\033[94m',
        'CYAN': '\033[96m',
        'GREEN': '\033[92m',
        'YELLOW': '\033[93m',
        'RED': '\033[91m',
        'ENDC': '\033[0m',
        'BOLD': '\033[1m',
    }
    
    def __init__(self, use_colors: bool = True):
        self.use_colors = use_colors
    
    def color(self, text: str, color: str) -> str:
        """Apply color to text"""
        if not self.use_colors:
            return text
        return f"{self.COLORS.get(color, '')}{text}{self.COLORS['ENDC']}"
    
    def print_analysis(self, analysis: Dict, java_class):
        """Print formatted analysis results"""
        print()
        print(self.color("=" * 80, 'BOLD'))
        print(self.color(f"Java Legacy Analyzer - Analysis Report", 'HEADER'))
        print(self.color("=" * 80, 'BOLD'))
        print()
        
        # Class info
        print(self.color(f"Class: {analysis['class_name']}", 'BLUE'))
        print(f"   Package: {analysis['package']}")
        print()
        
        # Complexity analysis
        self._print_complexity(analysis['complexity'])
        
        # Dependencies
        self._print_dependencies(analysis['dependencies'])
        
        # Testability
        self._print_testability(analysis['testability'])
        
        # Test suggestions
        self._print_suggestions(analysis['coverage_suggestions'])
        
        # Risk areas
        self._print_risks(analysis['risk_areas'])
        
        # Methods summary
        self._print_methods(java_class)
        
        print(self.color("=" * 80, 'BOLD'))
        print()
    
    def _print_complexity(self, complexity: Dict):
        """Print complexity analysis"""
        print(self.color("Complexity Analysis", 'CYAN'))
        print("-" * 40)
        print(f"  Total methods: {complexity['total_methods']}")
        print(f"  [Simple]:    {complexity['simple']}")
        print(f"  [Moderate]:  {complexity['moderate']}")
        print(f"  [Complex]:   {complexity['complex']}")
        print(f"  Average lines per method: {complexity['average_lines']:.1f}")
        print()
    
    def _print_dependencies(self, dependencies: Dict):
        """Print dependency analysis"""
        print(self.color("Dependencies", 'CYAN'))
        print("-" * 40)
        print(f"  Total: {dependencies['total']}")
        print(f"  Mockable: {dependencies['mockable']}")

        if dependencies['details']:
            print(f"\n  Fields to mock:")
            for dep in dependencies['details']:
                if dep['mockable']:
                    print(f"    - {dep['type']} {dep['name']}")
        print()

    def _print_testability(self, testability: Dict):
        """Print testability analysis"""
        print(self.color("Testability", 'CYAN'))
        print("-" * 40)
        
        score = testability['score']
        rating = testability['rating']
        
        if score >= 80:
            color = 'GREEN'
        elif score >= 60:
            color = 'YELLOW'
        else:
            color = 'RED'
        
        print(f"  Score: {self.color(str(score) + '/100', color)} - {rating}")
        
        if testability['issues']:
            print(f"\n  Issues:")
            for issue in testability['issues']:
                print(f"    ! {issue}")
        print()

    def _print_suggestions(self, suggestions: List[str]):
        """Print test coverage suggestions"""
        if not suggestions:
            return

        print(self.color("Test Coverage Suggestions", 'CYAN'))
        print("-" * 40)
        for suggestion in suggestions:
            if suggestion.startswith(' '):
                print(f"  {suggestion}")
            else:
                print(f"  - {suggestion}")
        print()

    def _print_risks(self, risks: List[str]):
        """Print risk areas"""
        if not risks:
            return

        print(self.color("Risk Areas", 'YELLOW'))
        print("-" * 40)
        for risk in risks:
            print(f"  - {risk}")
        print()

    def _print_methods(self, java_class):
        """Print methods summary"""
        public_methods = [m for m in java_class.methods
                         if 'public' in m.modifiers and not m.is_constructor]

        if not public_methods:
            return

        print(self.color("Public Methods to Test", 'CYAN'))
        print("-" * 40)
        
        for method in public_methods[:10]:  # Show first 10
            params = ", ".join([f"{p.type} {p.name}" for p in method.parameters])
            complexity_icon = self._get_complexity_icon(method.body_lines)
            
            print(f"  {complexity_icon} {method.return_type} {method.name}({params})")
            
            if method.throws:
                print(f"      throws: {', '.join(method.throws)}")
        
        if len(public_methods) > 10:
            print(f"  ... and {len(public_methods) - 10} more methods")
        print()
    
    def _get_complexity_icon(self, lines: int) -> str:
        """Get complexity indicator icon"""
        if lines <= 5:
            return "[S]"  # Simple
        elif lines <= 15:
            return "[M]"  # Moderate
        else:
            return "[C]"  # Complex

    def print_generation_complete(self, output_file: str):
        """Print generation completion message"""
        print()
        print(self.color("[OK] Test class generated successfully!", 'GREEN'))
        print(f"   Output: {output_file}")
        print()
        print("Next steps:")
        print("  1. Review the generated test class")
        print("  2. Customize mock behavior (when/thenReturn)")
        print("  3. Add specific assertions for your use cases")
        print("  4. Add edge cases and error scenarios")
        print()

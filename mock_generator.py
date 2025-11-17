"""
Mock Generator Module
Generates Mockito mock code from Java class analysis
"""

from java_parser import JavaClass, Method, Field
from typing import List, Set
from datetime import datetime


class MockitoGenerator:
    """Generates Mockito mock code"""
    
    def __init__(self, java_class: JavaClass):
        self.java_class = java_class
        self.indent = "    "
    
    def generate_test_class(self, include_setup: bool = True) -> str:
        """Generate a complete test class with mocks"""
        output = []
        
        # Add header comment
        output.append(self._generate_header())
        
        # Add package
        if self.java_class.package:
            test_package = self.java_class.package.replace('.service', '.test')
            test_package = test_package.replace('.payment', '.test')
            output.append(f"package {test_package};")
            output.append("")
        
        # Add imports
        output.append(self._generate_imports())
        
        # Add test class
        output.append(self._generate_test_class_declaration())
        
        # Add fields (mocks and instance under test)
        output.append(self._generate_mock_fields())
        
        # Add setup method
        if include_setup:
            output.append(self._generate_setup_method())
        
        # Add test methods
        output.append(self._generate_test_methods())
        
        # Close class
        output.append("}")
        
        return "\n".join(output)
    
    def _generate_header(self) -> str:
        """Generate file header"""
        return f"""/**
 * Auto-generated test class for {self.java_class.name}
 * Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
 * 
 * This is a starting point - customize the tests as needed:
 * 1. Add actual assertions
 * 2. Set up mock behavior with when/thenReturn
 * 3. Add edge cases and error scenarios
 */"""
    
    def _generate_imports(self) -> str:
        """Generate import statements"""
        imports = [
            "import org.junit.Before;",
            "import org.junit.Test;",
            "import org.junit.runner.RunWith;",
            "import org.mockito.InjectMocks;",
            "import org.mockito.Mock;",
            "import org.mockito.junit.MockitoJUnitRunner;",
            "import static org.mockito.Mockito.*;",
            "import static org.junit.Assert.*;",
            ""
        ]
        
        # Add imports for the class under test
        if self.java_class.package:
            imports.append(f"import {self.java_class.package}.{self.java_class.name};")
        
        # Add imports for dependencies
        for imp in self.java_class.imports:
            if not imp.startswith('java.'):
                imports.append(f"import {imp};")
        
        imports.append("")
        return "\n".join(imports)
    
    def _generate_test_class_declaration(self) -> str:
        """Generate test class declaration"""
        return f"""@RunWith(MockitoJUnitRunner.class)
public class {self.java_class.name}Test {{
"""
    
    def _generate_mock_fields(self) -> str:
        """Generate mock field declarations"""
        output = []
        output.append(f"{self.indent}// Mocked dependencies")
        
        for field in self.java_class.fields:
            # Skip logger and simple types
            if 'Logger' in field.type or field.type in ['String', 'int', 'boolean']:
                continue
            
            output.append(f"{self.indent}@Mock")
            output.append(f"{self.indent}private {field.type} {field.name};")
            output.append("")
        
        output.append(f"{self.indent}// Class under test")
        output.append(f"{self.indent}@InjectMocks")
        output.append(f"{self.indent}private {self.java_class.name} {self._to_camel_case(self.java_class.name)};")
        output.append("")
        
        return "\n".join(output)
    
    def _generate_setup_method(self) -> str:
        """Generate setUp method"""
        output = []
        output.append(f"{self.indent}@Before")
        output.append(f"{self.indent}public void setUp() {{")
        output.append(f"{self.indent * 2}// Additional setup can go here")
        output.append(f"{self.indent}}}")
        output.append("")
        
        return "\n".join(output)
    
    def _generate_test_methods(self) -> str:
        """Generate test method stubs"""
        output = []
        
        for method in self.java_class.methods:
            # Skip constructors and private methods
            if method.is_constructor or 'private' in method.modifiers:
                continue
            
            output.append(self._generate_single_test_method(method))
        
        return "\n".join(output)
    
    def _generate_single_test_method(self, method: Method) -> str:
        """Generate a single test method"""
        output = []
        
        test_name = f"test{method.name.capitalize()}"
        
        # Add success test
        output.append(f"{self.indent}@Test")
        output.append(f"{self.indent}public void {test_name}_Success() {{")
        output.append(f"{self.indent * 2}// Arrange")
        
        # Generate mock setup
        mock_setup = self._generate_mock_setup_for_method(method)
        output.append(mock_setup)
        
        # Generate method call
        output.append(f"{self.indent * 2}// Act")
        method_call = self._generate_method_call(method)
        output.append(method_call)
        
        # Generate assertion
        output.append(f"{self.indent * 2}// Assert")
        assertion = self._generate_assertion(method)
        output.append(assertion)
        
        output.append(f"{self.indent}}}")
        output.append("")
        
        # Add edge case test if method has exceptions
        if method.throws:
            output.append(self._generate_exception_test(method))
        
        return "\n".join(output)
    
    def _generate_mock_setup_for_method(self, method: Method) -> str:
        """Generate mock setup (when/thenReturn) for a method"""
        output = []
        
        # Find which mocked dependencies this method might use
        dependencies = self._find_method_dependencies(method)
        
        if dependencies:
            for dep in dependencies:
                # Generate a simple mock return
                output.append(f"{self.indent * 2}// Mock {dep} behavior")
                mock_return = self._get_mock_return_value(dep)
                output.append(f"{self.indent * 2}when({dep}.someMethod()).thenReturn({mock_return});")
        
        # Generate parameter values
        if method.parameters:
            output.append(f"{self.indent * 2}// Test parameters")
            for param in method.parameters:
                test_value = self._get_test_value(param.type)
                output.append(f"{self.indent * 2}{param.type} {param.name} = {test_value};")
        
        return "\n".join(output) if output else f"{self.indent * 2}// Setup test data"
    
    def _generate_method_call(self, method: Method) -> str:
        """Generate the method call"""
        params = ", ".join([p.name for p in method.parameters])
        instance_name = self._to_camel_case(self.java_class.name)
        
        if method.return_type == 'void':
            return f"{self.indent * 2}{instance_name}.{method.name}({params});"
        else:
            return f"{self.indent * 2}{method.return_type} result = {instance_name}.{method.name}({params});"
    
    def _generate_assertion(self, method: Method) -> str:
        """Generate assertion based on return type"""
        if method.return_type == 'void':
            # Verify method was called
            instance_name = self._to_camel_case(self.java_class.name)
            return f"{self.indent * 2}// Verify interactions\n{self.indent * 2}// verify(mockDependency).someMethod();"
        elif method.return_type == 'boolean':
            return f"{self.indent * 2}assertTrue(result);"
        elif method.return_type in ['int', 'long', 'Integer', 'Long']:
            return f"{self.indent * 2}assertNotNull(result);\n{self.indent * 2}assertTrue(result > 0);"
        elif method.return_type.startswith('List'):
            return f"{self.indent * 2}assertNotNull(result);\n{self.indent * 2}assertFalse(result.isEmpty());"
        else:
            return f"{self.indent * 2}assertNotNull(result);"
    
    def _generate_exception_test(self, method: Method) -> str:
        """Generate test for exception handling"""
        output = []
        
        exception_type = method.throws[0] if method.throws else "Exception"
        test_name = f"test{method.name.capitalize()}_ThrowsException"
        
        output.append(f"{self.indent}@Test(expected = {exception_type}.class)")
        output.append(f"{self.indent}public void {test_name}() throws {exception_type} {{")
        output.append(f"{self.indent * 2}// Arrange - setup to trigger exception")
        
        # Generate parameters with invalid values
        if method.parameters:
            for param in method.parameters:
                invalid_value = self._get_invalid_test_value(param.type)
                output.append(f"{self.indent * 2}{param.type} {param.name} = {invalid_value};")
        
        # Generate method call
        params = ", ".join([p.name for p in method.parameters])
        instance_name = self._to_camel_case(self.java_class.name)
        
        output.append(f"{self.indent * 2}// Act")
        output.append(f"{self.indent * 2}{instance_name}.{method.name}({params});")
        
        output.append(f"{self.indent}}}")
        output.append("")
        
        return "\n".join(output)
    
    def _find_method_dependencies(self, method: Method) -> List[str]:
        """Find which fields/dependencies a method likely uses"""
        dependencies = []
        
        for field in self.java_class.fields:
            # Skip logger and simple types
            if 'Logger' in field.type or field.type in ['String', 'int', 'boolean']:
                continue
            dependencies.append(field.name)
        
        return dependencies[:2]  # Limit to first 2 for simplicity
    
    def _get_test_value(self, param_type: str) -> str:
        """Get a test value for a parameter type"""
        type_map = {
            'int': '1',
            'Integer': 'Integer.valueOf(1)',
            'long': '1L',
            'Long': 'Long.valueOf(1L)',
            'boolean': 'true',
            'Boolean': 'Boolean.TRUE',
            'String': '"test"',
            'double': '1.0',
            'Double': 'Double.valueOf(1.0)',
            'BigDecimal': 'new BigDecimal("1.0")',
        }
        
        return type_map.get(param_type, 'null')
    
    def _get_invalid_test_value(self, param_type: str) -> str:
        """Get an invalid test value to trigger exceptions"""
        type_map = {
            'int': '-1',
            'Integer': 'Integer.valueOf(-1)',
            'String': 'null',
            'boolean': 'false',
        }
        
        return type_map.get(param_type, 'null')
    
    def _get_mock_return_value(self, dependency_name: str) -> str:
        """Get a mock return value for a dependency"""
        # This is simplified - in reality, you'd need to know the return type
        return 'mock(Object.class)'
    
    def _to_camel_case(self, text: str) -> str:
        """Convert PascalCase to camelCase"""
        if not text:
            return text
        return text[0].lower() + text[1:]
    
    def generate_quick_mocks(self) -> str:
        """Generate quick mock setup code without full test class"""
        output = []
        
        output.append("// Quick Mock Setup for " + self.java_class.name)
        output.append("// Add these to your test class:")
        output.append("")
        
        # Generate @Mock fields
        for field in self.java_class.fields:
            if 'Logger' not in field.type and field.type not in ['String', 'int', 'boolean']:
                output.append(f"@Mock")
                output.append(f"private {field.type} {field.name};")
        
        output.append("")
        output.append("@InjectMocks")
        output.append(f"private {self.java_class.name} {self._to_camel_case(self.java_class.name)};")
        
        return "\n".join(output)

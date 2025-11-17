"""
API Analyzer Module
Analyzes Java projects to identify public APIs and their invocation sequences
"""

import re
from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass, field
from java_parser import JavaParser, JavaClass, Method, Parameter
from pathlib import Path


@dataclass
class MethodCall:
    """Represents a method call in the code"""
    method_name: str
    class_name: Optional[str] = None
    file_path: Optional[str] = None
    parameters: List[str] = field(default_factory=list)
    is_external: bool = False
    line_number: int = 0


@dataclass
class CallSequence:
    """Represents a sequence of method calls"""
    depth: int
    method_call: MethodCall
    children: List['CallSequence'] = field(default_factory=list)


@dataclass
class APIEndpoint:
    """Represents a public API endpoint"""
    class_name: str
    file_path: str
    method: Method
    call_sequences: List[CallSequence] = field(default_factory=list)
    exception_paths: List[str] = field(default_factory=list)
    external_calls: List[MethodCall] = field(default_factory=list)


class ProjectScanner:
    """Scans a project directory for Java files"""

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.java_files: Dict[str, str] = {}  # class_name -> file_path
        self.parsed_classes: Dict[str, JavaClass] = {}  # class_name -> JavaClass

    def scan(self) -> Dict[str, JavaClass]:
        """Scan project and parse all Java files"""
        print(f"Scanning project: {self.project_path}")

        # Find all .java files
        java_file_paths = list(self.project_path.rglob("*.java"))
        print(f"Found {len(java_file_paths)} Java files")

        for file_path in java_file_paths:
            try:
                parser = JavaParser(str(file_path))
                java_class = parser.parse()

                self.java_files[java_class.name] = str(file_path)
                self.parsed_classes[java_class.name] = java_class

            except Exception as e:
                print(f"Warning: Failed to parse {file_path}: {e}")

        return self.parsed_classes

    def get_file_path(self, class_name: str) -> Optional[str]:
        """Get file path for a class name"""
        return self.java_files.get(class_name)


class CallSequenceAnalyzer:
    """Analyzes method call sequences"""

    def __init__(self, parsed_classes: Dict[str, JavaClass], project_scanner: ProjectScanner):
        self.parsed_classes = parsed_classes
        self.project_scanner = project_scanner
        self.max_depth = 4

    def analyze_method(self, method: Method, class_name: str, file_path: str,
                      current_depth: int = 0, visited: Set[str] = None) -> List[CallSequence]:
        """Analyze a method and extract its call sequence"""
        if visited is None:
            visited = set()

        if current_depth >= self.max_depth:
            return []

        # Prevent infinite recursion
        method_sig = f"{class_name}.{method.name}"
        if method_sig in visited:
            return []

        visited.add(method_sig)

        # Get method body to analyze calls
        method_calls = self._extract_method_calls(method, class_name, file_path)

        sequences = []
        for call in method_calls:
            sequence = CallSequence(
                depth=current_depth,
                method_call=call
            )

            # If this is an internal method call, recursively analyze it
            if not call.is_external and call.class_name:
                target_class = self.parsed_classes.get(call.class_name)
                if target_class:
                    # Find the called method
                    target_method = self._find_method(target_class, call.method_name)
                    if target_method:
                        target_file = self.project_scanner.get_file_path(call.class_name)
                        sequence.children = self.analyze_method(
                            target_method,
                            call.class_name,
                            target_file,
                            current_depth + 1,
                            visited.copy()
                        )

            sequences.append(sequence)

        return sequences

    def _extract_method_calls(self, method: Method, class_name: str, file_path: str) -> List[MethodCall]:
        """Extract method calls from a method body"""
        method_calls = []

        # Read the file to get method body
        try:
            with open(file_path, 'r') as f:
                source = f.read()

            # Find method body
            method_body = self._extract_method_body(source, method)
            if not method_body:
                return method_calls

            # Pattern to match method calls: object.method(params) or method(params)
            # Matches: userDAO.findById(userId), logger.info("message"), new User()
            call_pattern = r'(\w+)\.(\w+)\s*\((.*?)\)'

            for match in re.finditer(call_pattern, method_body, re.MULTILINE):
                object_name = match.group(1)
                method_name = match.group(2)
                params_str = match.group(3)

                # Parse parameters
                params = self._parse_call_parameters(params_str)

                # Determine if this is external or internal
                call_class_name = self._resolve_class_name(object_name, class_name)
                is_external = call_class_name not in self.parsed_classes

                # Determine the file path if internal
                call_file_path = None
                if not is_external and call_class_name:
                    call_file_path = self.project_scanner.get_file_path(call_class_name)

                method_call = MethodCall(
                    method_name=method_name,
                    class_name=call_class_name,
                    file_path=call_file_path,
                    parameters=params,
                    is_external=is_external
                )

                method_calls.append(method_call)

            # Also check for standalone method calls (same class)
            standalone_pattern = r'(?<!\.)(\w+)\s*\((.*?)\)'
            for match in re.finditer(standalone_pattern, method_body):
                method_name = match.group(1)

                # Skip keywords and common Java methods
                if method_name in ['if', 'while', 'for', 'switch', 'catch', 'return',
                                   'new', 'throw', 'super', 'this', 'System']:
                    continue

                # Check if this method exists in current class
                current_class = self.parsed_classes.get(class_name)
                if current_class and self._find_method(current_class, method_name):
                    params_str = match.group(2)
                    params = self._parse_call_parameters(params_str)

                    method_call = MethodCall(
                        method_name=method_name,
                        class_name=class_name,
                        file_path=file_path,
                        parameters=params,
                        is_external=False
                    )

                    method_calls.append(method_call)

        except Exception as e:
            print(f"Warning: Could not extract method calls: {e}")

        return method_calls

    def _extract_method_body(self, source: str, method: Method) -> Optional[str]:
        """Extract the body of a method from source code"""
        # Find method declaration
        method_pattern = re.escape(method.name) + r'\s*\([^)]*\)'
        match = re.search(method_pattern, source)

        if not match:
            return None

        # Find opening brace
        start_pos = match.end()
        brace_pos = source.find('{', start_pos)

        if brace_pos == -1:
            return None

        # Find matching closing brace
        depth = 0
        end_pos = brace_pos

        for i, char in enumerate(source[brace_pos:]):
            if char == '{':
                depth += 1
            elif char == '}':
                depth -= 1
                if depth == 0:
                    end_pos = brace_pos + i
                    break

        return source[brace_pos:end_pos]

    def _parse_call_parameters(self, params_str: str) -> List[str]:
        """Parse parameters from a method call"""
        if not params_str or params_str.strip() == '':
            return []

        # Simple split by comma (may not handle nested calls perfectly)
        params = [p.strip() for p in params_str.split(',')]
        return [p for p in params if p]

    def _resolve_class_name(self, object_name: str, current_class: str) -> Optional[str]:
        """Resolve object name to class name"""
        # Check if this is a field in the current class
        java_class = self.parsed_classes.get(current_class)
        if java_class:
            for field in java_class.fields:
                if field.name == object_name:
                    # Return the field's type as class name
                    return field.type

        # Check if object_name itself is a class name
        if object_name in self.parsed_classes:
            return object_name

        return object_name

    def _find_method(self, java_class: JavaClass, method_name: str) -> Optional[Method]:
        """Find a method by name in a class"""
        for method in java_class.methods:
            if method.name == method_name:
                return method
        return None

    def extract_exception_paths(self, method: Method, file_path: str) -> List[str]:
        """Extract exception handling paths from a method"""
        exception_paths = []

        # Add declared throws
        if method.throws:
            for exception in method.throws:
                exception_paths.append(f"Throws: {exception}")

        # Parse method body for try-catch blocks
        try:
            with open(file_path, 'r') as f:
                source = f.read()

            method_body = self._extract_method_body(source, method)
            if method_body:
                # Find catch blocks
                catch_pattern = r'catch\s*\(\s*(\w+)\s+\w+\s*\)'
                for match in re.finditer(catch_pattern, method_body):
                    exception_type = match.group(1)
                    exception_paths.append(f"Catches: {exception_type}")

                # Find throw statements
                throw_pattern = r'throw\s+new\s+(\w+)'
                for match in re.finditer(throw_pattern, method_body):
                    exception_type = match.group(1)
                    exception_paths.append(f"Throws: {exception_type}")

        except Exception as e:
            print(f"Warning: Could not extract exception paths: {e}")

        return exception_paths


class APIAnalyzer:
    """Main API analyzer that orchestrates the analysis"""

    def __init__(self, project_path: str):
        self.project_path = project_path
        self.scanner = ProjectScanner(project_path)
        self.parsed_classes: Dict[str, JavaClass] = {}
        self.api_endpoints: List[APIEndpoint] = []

    def analyze(self) -> List[APIEndpoint]:
        """Perform complete API analysis"""
        print("\n=== Starting API Analysis ===\n")

        # Step 1: Scan project
        self.parsed_classes = self.scanner.scan()

        if not self.parsed_classes:
            print("No Java classes found to analyze")
            return []

        # Step 2: Identify public APIs
        print(f"\nAnalyzing {len(self.parsed_classes)} classes for public APIs...")

        sequence_analyzer = CallSequenceAnalyzer(self.parsed_classes, self.scanner)

        for class_name, java_class in self.parsed_classes.items():
            file_path = self.scanner.get_file_path(class_name)

            # Find all public methods
            public_methods = [m for m in java_class.methods
                            if 'public' in m.modifiers and not m.is_constructor]

            for method in public_methods:
                # Analyze call sequence
                call_sequences = sequence_analyzer.analyze_method(
                    method, class_name, file_path
                )

                # Extract exception paths
                exception_paths = sequence_analyzer.extract_exception_paths(
                    method, file_path
                )

                # Extract external calls
                external_calls = self._extract_external_calls(call_sequences)

                # Create API endpoint
                endpoint = APIEndpoint(
                    class_name=class_name,
                    file_path=file_path,
                    method=method,
                    call_sequences=call_sequences,
                    exception_paths=exception_paths,
                    external_calls=external_calls
                )

                self.api_endpoints.append(endpoint)

        print(f"Found {len(self.api_endpoints)} public API endpoints\n")

        return self.api_endpoints

    def _extract_external_calls(self, sequences: List[CallSequence]) -> List[MethodCall]:
        """Extract all external API calls from sequences"""
        external_calls = []

        def traverse(seq: CallSequence):
            if seq.method_call.is_external:
                external_calls.append(seq.method_call)
            for child in seq.children:
                traverse(child)

        for seq in sequences:
            traverse(seq)

        return external_calls

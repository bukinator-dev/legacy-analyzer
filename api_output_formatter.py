"""
API Output Formatter
Formats API analysis results for console display
"""

from typing import List
from api_analyzer import APIEndpoint, CallSequence, MethodCall
from pathlib import Path


class APIOutputFormatter:
    """Formats API analysis output for console display"""

    def __init__(self):
        self.colors = {
            'header': '\033[95m',
            'blue': '\033[94m',
            'cyan': '\033[96m',
            'green': '\033[92m',
            'yellow': '\033[93m',
            'red': '\033[91m',
            'end': '\033[0m',
            'bold': '\033[1m',
            'underline': '\033[4m',
        }

    def print_api_analysis(self, endpoints: List[APIEndpoint], project_path: str):
        """Print complete API analysis"""
        print("\n" + "=" * 80)
        print(f"{self._color('bold')}API ANALYSIS REPORT{self._color('end')}")
        print(f"Project: {project_path}")
        print("=" * 80 + "\n")

        print(f"{self._color('cyan')}Summary:{self._color('end')}")
        print(f"  Total Public APIs: {len(endpoints)}")

        # Group by class
        classes = {}
        for endpoint in endpoints:
            if endpoint.class_name not in classes:
                classes[endpoint.class_name] = []
            classes[endpoint.class_name].append(endpoint)

        print(f"  Classes with APIs: {len(classes)}")
        print()

        # Print each class
        for class_name, class_endpoints in classes.items():
            self._print_class_apis(class_name, class_endpoints, project_path)

    def _print_class_apis(self, class_name: str, endpoints: List[APIEndpoint], project_path: str):
        """Print APIs for a single class"""
        print(f"\n{self._color('header')}{'-' * 80}{self._color('end')}")
        print(f"{self._color('bold')}{self._color('blue')}Class: {class_name}{self._color('end')}")

        # Print file path (relative to project)
        if endpoints:
            rel_path = self._get_relative_path(endpoints[0].file_path, project_path)
            print(f"File: {rel_path}")

        print(f"{self._color('header')}{'-' * 80}{self._color('end')}\n")

        # Print each API endpoint
        for i, endpoint in enumerate(endpoints, 1):
            self._print_api_endpoint(endpoint, i, project_path)

    def _print_api_endpoint(self, endpoint: APIEndpoint, index: int, project_path: str):
        """Print a single API endpoint"""
        method = endpoint.method

        # Method signature
        print(f"{self._color('green')}[API #{index}]{self._color('end')} "
              f"{self._color('bold')}{method.name}({self._format_parameters(method.parameters)}){self._color('end')}")

        print(f"  Return Type: {method.return_type}")

        if method.modifiers:
            print(f"  Modifiers: {', '.join(method.modifiers)}")

        if method.throws:
            print(f"  Throws: {', '.join(method.throws)}")

        print()

        # Call sequences - Tree view
        if endpoint.call_sequences:
            print(f"  {self._color('cyan')}Call Sequence (Tree View):{self._color('end')}")
            self._print_tree_sequence(endpoint.call_sequences, project_path, indent=0, prefix="    ")
            print()

            # Call sequences - List view
            print(f"  {self._color('cyan')}Call Sequence (Ordered List):{self._color('end')}")
            self._print_list_sequence(endpoint.call_sequences, project_path, indent=4)
            print()
        else:
            print(f"  {self._color('yellow')}No internal method calls detected{self._color('end')}\n")

        # External API calls
        if endpoint.external_calls:
            print(f"  {self._color('yellow')}External API Calls:{self._color('end')}")
            for ext_call in endpoint.external_calls:
                params_str = ', '.join(ext_call.parameters) if ext_call.parameters else ''
                print(f"    {self._color('red')}[EXT]{self._color('end')} "
                      f"{ext_call.class_name}.{ext_call.method_name}({params_str})")
            print()

        # Exception paths
        if endpoint.exception_paths:
            print(f"  {self._color('red')}Exception Paths:{self._color('end')}")
            for exception_path in endpoint.exception_paths:
                print(f"    ! {exception_path}")
            print()

        print(f"  {'-' * 76}\n")

    def _print_tree_sequence(self, sequences: List[CallSequence], project_path: str,
                            indent: int = 0, prefix: str = ""):
        """Print call sequences in tree format"""
        for i, seq in enumerate(sequences):
            is_last = (i == len(sequences) - 1)

            # Determine tree characters based on position (ASCII-safe for Windows)
            if is_last:
                connector = "+-- "
                extension = "    "
            else:
                connector = "|-- "
                extension = "|   "

            # Format the method call
            call_info = self._format_call_info(seq.method_call, project_path, seq.depth)

            # Print with proper indentation
            print(f"{prefix}{connector}{call_info}")

            # Print children with updated prefix
            if seq.children:
                new_prefix = prefix + extension
                self._print_tree_sequence(
                    seq.children,
                    project_path,
                    indent + 1,
                    new_prefix
                )

    def _print_list_sequence(self, sequences: List[CallSequence], project_path: str,
                            indent: int = 0, counter: List[int] = None):
        """Print call sequences in ordered list format"""
        if counter is None:
            counter = [1]

        for seq in sequences:
            depth_prefix = "  " * seq.depth
            call_info = self._format_call_info(seq.method_call, project_path, seq.depth)

            print(f"{' ' * indent}{depth_prefix}{counter[0]}. {call_info}")
            counter[0] += 1

            # Print children
            if seq.children:
                self._print_list_sequence(seq.children, project_path, indent, counter)

    def _format_call_info(self, call: MethodCall, project_path: str, depth: int) -> str:
        """Format a method call for display"""
        # Format parameters
        params_str = ', '.join(call.parameters) if call.parameters else ''

        # Format class and file info
        if call.is_external:
            location = f"{self._color('red')}[EXTERNAL]{self._color('end')} "
            class_info = f"{call.class_name}." if call.class_name else ""
        else:
            if call.file_path:
                rel_path = self._get_relative_path(call.file_path, project_path)
                file_name = Path(rel_path).name
                location = f"[{file_name}] "
            else:
                location = ""

            class_info = f"{call.class_name}." if call.class_name else ""

        # Method signature
        method_sig = f"{class_info}{call.method_name}({params_str})"

        # Add depth indicator
        depth_indicator = f" {self._color('cyan')}(depth: {depth}){self._color('end')}" if depth > 0 else ""

        return f"{location}{method_sig}{depth_indicator}"

    def _format_parameters(self, parameters) -> str:
        """Format method parameters for display"""
        if not parameters:
            return ""

        param_strs = []
        for param in parameters:
            param_strs.append(f"{param.type} {param.name}")

        return ', '.join(param_strs)

    def _get_relative_path(self, file_path: str, project_path: str) -> str:
        """Get relative path from project root"""
        try:
            return str(Path(file_path).relative_to(Path(project_path)))
        except ValueError:
            return file_path

    def _color(self, color_name: str) -> str:
        """Get color code"""
        return self.colors.get(color_name, '')

    def print_summary_table(self, endpoints: List[APIEndpoint]):
        """Print a summary table of all APIs"""
        print("\n" + "=" * 80)
        print(f"{self._color('bold')}API SUMMARY TABLE{self._color('end')}")
        print("=" * 80 + "\n")

        # Table header
        print(f"{'Class':<25} {'Method':<30} {'Return Type':<20}")
        print("-" * 80)

        # Group by class
        classes = {}
        for endpoint in endpoints:
            if endpoint.class_name not in classes:
                classes[endpoint.class_name] = []
            classes[endpoint.class_name].append(endpoint)

        # Print rows
        for class_name, class_endpoints in sorted(classes.items()):
            for i, endpoint in enumerate(class_endpoints):
                class_display = class_name if i == 0 else ""
                method_name = endpoint.method.name
                return_type = endpoint.method.return_type

                print(f"{class_display:<25} {method_name:<30} {return_type:<20}")

            print()

    def export_to_markdown(self, endpoints: List[APIEndpoint], project_path: str, output_file: str):
        """Export API analysis to markdown file"""
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"# API Analysis Report\n\n")
            f.write(f"**Project:** {project_path}\n\n")
            f.write(f"**Total Public APIs:** {len(endpoints)}\n\n")

            # Group by class
            classes = {}
            for endpoint in endpoints:
                if endpoint.class_name not in classes:
                    classes[endpoint.class_name] = []
                classes[endpoint.class_name].append(endpoint)

            f.write(f"**Classes with APIs:** {len(classes)}\n\n")

            # Table of contents
            f.write("## Table of Contents\n\n")
            for class_name in sorted(classes.keys()):
                f.write(f"- [{class_name}](#{class_name.lower()})\n")

            f.write("\n---\n\n")

            # Print each class
            for class_name, class_endpoints in sorted(classes.items()):
                f.write(f"## {class_name}\n\n")

                if class_endpoints:
                    rel_path = self._get_relative_path(class_endpoints[0].file_path, project_path)
                    f.write(f"**File:** `{rel_path}`\n\n")

                for endpoint in class_endpoints:
                    self._write_endpoint_markdown(f, endpoint, project_path)

        print(f"\n{self._color('green')}[OK] Markdown report exported to: {output_file}{self._color('end')}")

    def _write_endpoint_markdown(self, f, endpoint: APIEndpoint, project_path: str):
        """Write a single endpoint to markdown"""
        method = endpoint.method

        f.write(f"### `{method.name}()`\n\n")

        # Method signature
        params = self._format_parameters(method.parameters)
        f.write(f"**Signature:** `{method.return_type} {method.name}({params})`\n\n")

        if method.modifiers:
            f.write(f"**Modifiers:** {', '.join(method.modifiers)}\n\n")

        if method.throws:
            f.write(f"**Throws:** {', '.join(method.throws)}\n\n")

        # Call sequence
        if endpoint.call_sequences:
            f.write("**Call Sequence:**\n\n")
            self._write_sequence_markdown(f, endpoint.call_sequences, project_path)
            f.write("\n")

        # External calls
        if endpoint.external_calls:
            f.write("**External API Calls:**\n\n")
            for ext_call in endpoint.external_calls:
                params_str = ', '.join(ext_call.parameters) if ext_call.parameters else ''
                f.write(f"- `[EXTERNAL] {ext_call.class_name}.{ext_call.method_name}({params_str})`\n")
            f.write("\n")

        # Exception paths
        if endpoint.exception_paths:
            f.write("**Exception Paths:**\n\n")
            for exception_path in endpoint.exception_paths:
                f.write(f"- ⚠ {exception_path}\n")
            f.write("\n")

        f.write("---\n\n")

    def _write_sequence_markdown(self, f, sequences: List[CallSequence], project_path: str,
                                 indent: int = 0):
        """Write call sequences to markdown"""
        for seq in sequences:
            call_info = self._format_call_info_markdown(seq.method_call, project_path, seq.depth)
            f.write(f"{'  ' * indent}- {call_info}\n")

            if seq.children:
                self._write_sequence_markdown(f, seq.children, project_path, indent + 1)

    def _format_call_info_markdown(self, call: MethodCall, project_path: str, depth: int) -> str:
        """Format a method call for markdown"""
        params_str = ', '.join(call.parameters) if call.parameters else ''

        if call.is_external:
            location = "[EXTERNAL] "
            class_info = f"{call.class_name}." if call.class_name else ""
        else:
            if call.file_path:
                rel_path = self._get_relative_path(call.file_path, project_path)
                file_name = Path(rel_path).name
                location = f"[{file_name}] "
            else:
                location = ""

            class_info = f"{call.class_name}." if call.class_name else ""

        method_sig = f"`{class_info}{call.method_name}({params_str})`"

        return f"{location}{method_sig} *(depth: {depth})*"

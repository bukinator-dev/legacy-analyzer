# Java Mock Generator - Project Plan

## Goal
Build a CLI tool that analyzes Java legacy code and generates meaningful mocks for testing.

## Requirements

### Core Features
1. Parse Java source files
2. Extract class information (fields, methods, constructors)
3. Detect dependencies and external calls
4. Generate mock code for popular frameworks:
   - Mockito
   - EasyMock
   - JMockit (optional)

### Analysis Capabilities
- Identify public/private methods
- Extract method signatures with parameters and return types
- Detect method complexity
- Find dependencies (imports, injected classes)
- Identify interfaces vs concrete classes

### Mock Generation
- Generate Mockito mocks with proper annotations
- Create when/thenReturn statements
- Handle different return types appropriately
- Support for void methods
- Handle collections and generics

## Technology Stack
- Python (for the CLI tool)
- Java Parser library (we'll use a simple regex/parsing approach)
- No external Java compilation needed

## Project Structure
```
java-mock-generator/
├── main.py                 # CLI entry point
├── java_parser.py          # Java source code parser
├── analyzer.py             # Code analysis logic
├── mock_generator.py       # Mock code generation
├── output_formatter.py     # Console output
├── examples/
│   ├── LegacyService.java  # Example legacy code
│   ├── UserRepository.java # Example repository
│   └── PaymentProcessor.java # Example complex class
└── README.md
```

## Implementation Steps

### Step 1: Basic Java Parser
- Parse class declarations
- Extract method signatures
- Identify fields and constructors

### Step 2: Code Analyzer
- Analyze method complexity
- Extract dependencies
- Identify patterns (DAO, Service, etc.)

### Step 3: Mock Generator
- Generate Mockito setup code
- Create mock objects
- Generate when/thenReturn statements

### Step 4: CLI Interface
- Command parsing
- File input/output
- Pretty console output

### Step 5: Examples and Testing
- Create sample Java files
- Test the tool
- Validate generated mocks

## Next Steps
Let's start with Step 1 - building the Java parser!

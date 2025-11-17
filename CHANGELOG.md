# Changelog

## [Latest] - 2025-11-17

### Fixed
- **Tree View Display** - Proper ASCII tree structure for call sequences
  - Uses `|--` for non-last items
  - Uses `+--` for last items
  - Uses `|   ` for continuation lines
  - Correctly shows parent-child relationships
  - Children are properly indented under parents

### Improved
- **Cross-Platform Compatibility** - All tree characters are ASCII-safe
  - No Unicode characters that cause Windows encoding errors
  - Works consistently on Windows, Linux, and macOS

### Documentation
- **Comprehensive README** - Complete guide with:
  - Installation instructions
  - Command reference for all 3 commands
  - Detailed explanation of tree view symbols
  - How to interpret API analysis results
  - 4 real-world use cases with examples
  - Best practices for testing and analysis
  - Troubleshooting guide

## [v1.0] - 2025-11-16

### Added
- **API Sequence Analyzer** - Complete project-wide API analysis tool
  - Scans entire Java project directories
  - Identifies all public APIs (public methods)
  - Traces method call sequences up to 4 levels deep
  - Shows cross-file method invocations with file names
  - Highlights external API calls (DB, logging, third-party services)
  - Displays exception handling paths (throws & catches)
  - Shows method parameters in call sequences
  - Tree view and ordered list output formats
  - Markdown export capability

- **Organized Output Directories**
  - `generated-tests/` - All generated test files automatically saved here
  - `api-reports/` - All API analysis markdown reports automatically saved here
  - Directories created automatically when needed
  - Added `.gitignore` to exclude generated directories

### Changed
- **File Organization**
  - `generate` command now saves files to `generated-tests/` directory by default
  - `api-analyze --export` saves markdown reports to `api-reports/` directory by default
  - Absolute paths still work as expected (bypass automatic directory creation)

- **Unicode Compatibility**
  - Removed emoji characters that caused issues on Windows
  - Replaced with ASCII-compatible alternatives (e.g., [OK], [S], [M], [C])
  - Improved cross-platform compatibility

### New Files
- `api_analyzer.py` - Core API analysis logic with project scanning
- `api_output_formatter.py` - Formatting for API analysis output
- `.gitignore` - Ignores Python cache and generated output directories

### Commands

#### New Command: `api-analyze`
```bash
# Analyze entire project
python main.py api-analyze /path/to/project

# Export to markdown
python main.py api-analyze /path/to/project --export api-report.md

# Show summary table only
python main.py api-analyze /path/to/project --summary
```

#### Updated Commands
All existing commands work as before, but with improved output organization:

```bash
# Generate test (saves to generated-tests/ by default)
python main.py generate UserService.java --output UserServiceTest.java

# Use absolute path to save elsewhere
python main.py generate UserService.java --output /path/to/custom/location/Test.java

# Analyze code
python main.py analyze UserService.java

# Generate quick mocks
python main.py generate UserService.java --quick-mocks
```

## Key Features

### API Analysis Output Includes
1. **Summary**: Total APIs and classes analyzed
2. **Per-API Details**:
   - Method signature with parameters and return type
   - Modifiers (public, static, etc.)
   - Throws declarations
3. **Call Sequences**:
   - Tree view with visual hierarchy
   - Ordered list with depth indicators
   - File location for cross-file calls: `[FileName.java] ClassName.method(params)`
4. **External Calls**: Highlighted dependencies (databases, logging, etc.)
5. **Exception Paths**: Both thrown and caught exceptions

### Directory Management
- Smart path handling: relative paths use project subdirectories
- Absolute paths bypass automatic directory structure
- Parent directories created automatically as needed
- Clean separation between source and generated files

## Migration Notes

If you have existing scripts or automation:
- Generated test files now go to `generated-tests/` subdirectory by default
- API reports go to `api-reports/` subdirectory by default
- To preserve old behavior, use absolute paths: `--output /full/path/to/file.java`
- All generated directories are git-ignored automatically

## Technical Details

### New Classes
- `ProjectScanner` - Recursively scans Java projects
- `CallSequenceAnalyzer` - Traces method invocations through code
- `APIAnalyzer` - Main orchestrator for API analysis
- `APIOutputFormatter` - Formats API analysis for console and markdown

### Updated Functions
- `ensure_output_directory()` - Helper for managing output paths
- `handle_api_analyze()` - Handler for new api-analyze command
- Updated emoji handling for cross-platform compatibility

# Java Legacy Analyzer - Quick Start Guide

## 🚀 Get Started in 2 Minutes

### Step 1: Try the Examples

```bash
# Analyze a legacy service
python main.py analyze examples/UserService.java
```

You'll see:
- ✅ Testability score
- 📊 Complexity breakdown
- 🔗 Dependencies to mock
- 💡 Test suggestions

### Step 2: Generate Your First Test

```bash
# Generate a complete test class
python main.py generate examples/UserService.java --output MyFirstTest.java
```

This creates a full JUnit + Mockito test class with:
- All mock dependencies set up
- Test method stubs for each public method
- Basic assertions
- Exception handling tests

### Step 3: Review the Generated Test

Open `MyFirstTest.java` and you'll see:

```java
@RunWith(MockitoJUnitRunner.class)
public class UserServiceTest {
    
    @Mock
    private UserDAO userDAO;
    
    @InjectMocks
    private UserService userService;
    
    @Test
    public void testGetUserById_Success() {
        // Arrange
        when(userDAO.findById(1)).thenReturn(mockUser);
        
        // Act
        User result = userService.getUserById(1);
        
        // Assert
        assertNotNull(result);
    }
}
```

### Step 4: Try With Your Own Code

```bash
# Analyze your Java class
python main.py analyze path/to/YourService.java --verbose

# Generate tests
python main.py generate path/to/YourService.java --output YourServiceTest.java
```

## 📋 Common Workflows

### Workflow 1: Understanding Legacy Code

```bash
# Step 1: Analyze
python main.py analyze LegacyClass.java --verbose

# Step 2: Identify risks (look for 🔴 complex methods)

# Step 3: Generate tests
python main.py generate LegacyClass.java --output tests/LegacyClassTest.java
```

### Workflow 2: Quick Mock Setup

Already have test files but need mock setup?

```bash
# Generate just the @Mock fields
python main.py generate YourClass.java --quick-mocks
```

Copy the output into your existing test class!

### Workflow 3: Batch Analysis

```bash
# Analyze multiple files
for file in src/main/java/com/myapp/service/*.java; do
    echo "Analyzing $file"
    python main.py analyze "$file"
    echo "---"
done
```

## 🎯 What You Get

### Analysis Output
```
📊 Complexity Analysis
  🟢 Simple:    2 methods (easy to test)
  🟡 Moderate:  4 methods (good coverage needed)
  🔴 Complex:   1 method  (high priority!)

🔗 Dependencies
  • UserDAO userDAO (mock this)
  • Connection dbConnection (mock this)

✅ Testability Score: 80/100 - Good

💡 Suggestions
  • Write tests for 6 public methods
  • Focus on createUser() - 18 lines (complex)
```

### Generated Test Class
- ✅ Proper Mockito annotations
- ✅ Test methods for all public methods
- ✅ Exception handling tests
- ✅ Basic assertions
- ✅ Ready to customize

## 💡 Pro Tips

1. **Start with Analysis**
   - Always run `analyze` first to understand the code
   - Look for 🔴 complex methods - test these first!

2. **Customize Generated Tests**
   - Generated tests are starting points
   - Replace `someMethod()` with actual method calls
   - Add specific assertions for your logic

3. **Use Quick Mocks**
   - Perfect for adding mocks to existing tests
   - Copy/paste the output

4. **Focus on Risks**
   - Pay attention to "Risk Areas" in analysis
   - Database, external services, complex logic

5. **Iterate**
   - Generate → Review → Customize → Test → Repeat

## 🔧 Command Cheat Sheet

```bash
# Analyze with details
python main.py analyze MyClass.java --verbose

# Generate full test class
python main.py generate MyClass.java -o MyClassTest.java

# Generate quick mocks
python main.py generate MyClass.java --quick-mocks

# Print test to console
python main.py generate MyClass.java

# Help
python main.py --help
python main.py analyze --help
python main.py generate --help
```

## 📝 Next Steps

1. ✅ Try the examples
2. ✅ Generate a test class
3. ✅ Customize the mocks
4. ✅ Add specific assertions
5. ✅ Run the tests
6. ✅ Achieve coverage!

## 🎓 Learn More

- Read the full **README.md** for detailed documentation
- Check **examples/** folder for sample Java code
- Experiment with different options

## ❓ Troubleshooting

**Problem**: "File not found"
- **Solution**: Check the file path is correct

**Problem**: "Could not find class declaration"
- **Solution**: Make sure it's a valid Java file with a class

**Problem**: Generated test doesn't compile
- **Solution**: Customize the mock setup and imports for your project

---

Happy testing! 🧪✨

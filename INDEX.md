# Java Mock Generator 🧪

**Analyze Java legacy code and generate Mockito test mocks automatically!**

Built step-by-step as a complete CLI tool for testing legacy Java applications.

---

## 🚀 Quick Start (2 minutes)

```bash
# 1. Analyze a legacy class
python main.py analyze examples/UserService.java

# 2. Generate a test class  
python main.py generate examples/UserService.java --output MyTest.java

# 3. Done! You now have a complete test class with mocks
```

---

## 📚 Documentation

Pick where you want to start:

### 🎯 **Just Want to Try It?**
→ **[QUICKSTART.md](QUICKSTART.md)** - Get started in 2 minutes

### 🎬 **Want to See Examples?**
→ **[DEMO.md](DEMO.md)** - Live demos with output examples

### 📖 **Need Full Documentation?**
→ **[README.md](README.md)** - Complete guide with all features

### 📊 **Want Project Overview?**
→ **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - What we built

### 🗺️ **Curious About Development?**
→ **[PLAN.md](PLAN.md)** - Step-by-step build process

---

## 🎯 What This Tool Does

### 1️⃣ **Analyze** Java Code
- Parse Java source files
- Calculate complexity scores
- Identify dependencies
- Assess testability
- Find risk areas

### 2️⃣ **Generate** Test Mocks
- Complete JUnit test classes
- Mockito annotations (@Mock, @InjectMocks)
- Test method stubs
- Exception handling tests
- Quick mock setup mode

### 3️⃣ **Visual** Insights
- Color-coded complexity (🟢🟡🔴)
- Testability scores (0-100)
- Clear recommendations
- Beautiful console output

---

## ⚡ Commands

```bash
# Analyze (shows insights, doesn't generate)
python main.py analyze <java-file> [--verbose]

# Generate full test class
python main.py generate <java-file> --output <test-file>

# Generate quick mocks only
python main.py generate <java-file> --quick-mocks

# Help
python main.py --help
```

---

## 📊 Example Output

### Analysis
```
📦 Class: UserService
   Package: com.legacy.service

📊 Complexity Analysis
  🟢 Simple:    1 method
  🟡 Moderate:  4 methods
  🔴 Complex:   1 method  ← Focus here!

🔗 Dependencies (3 to mock)
  • UserDAO userDAO
  • Connection dbConnection
  • Logger logger

✅ Testability: 80/100 - Good

💡 Suggestions
  • Write tests for 6 public methods
  • Focus on createUser() - 18 lines (complex)
```

### Generated Test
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

---

## 📁 Project Structure

```
java-mock-generator/
├── 📄 README.md              ← Complete documentation
├── 📄 QUICKSTART.md          ← 2-minute start guide
├── 📄 DEMO.md                ← Live examples
├── 📄 PROJECT_SUMMARY.md     ← What we built
├── 📄 PLAN.md                ← Build process
│
├── 🔧 main.py                ← CLI entry point
├── 🔧 java_parser.py         ← Java code parser
├── 🔧 analyzer.py            ← Code analyzer
├── 🔧 mock_generator.py      ← Test generator
├── 🔧 output_formatter.py    ← Console output
│
├── 📁 examples/
│   ├── UserService.java      ← Legacy CRUD service
│   └── PaymentProcessor.java ← Complex payment logic
│
└── 📄 UserServiceTest.java   ← Generated example test
```

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🔍 **Smart Parsing** | Extracts classes, methods, fields, parameters |
| 📊 **Complexity Analysis** | Rates methods as simple/moderate/complex |
| 🎯 **Testability Scoring** | 0-100 score on how easy to test |
| 🔗 **Dependency Detection** | Finds what needs mocking |
| ⚠️ **Risk Assessment** | Identifies database, services, complex logic |
| 🧪 **Mockito Generation** | Complete test classes with mocks |
| ⚡ **Quick Mocks** | Just the mock fields for copy/paste |
| 🎨 **Visual Output** | Color-coded, beautiful console |
| 📦 **Zero Dependencies** | Pure Python, no installs needed |

---

## 🎓 Use Cases

### 1. Adding Tests to Legacy Code
```bash
# You have UserService.java with no tests
python main.py analyze UserService.java          # Understand it
python main.py generate UserService.java -o test.java  # Generate tests
# Customize and run!
```

### 2. Understanding Complex Code
```bash
# New to the codebase?
python main.py analyze ComplexClass.java --verbose
# See complexity, dependencies, what's risky
```

### 3. Quick Mock Setup
```bash
# Already have tests, need mocks?
python main.py generate MyService.java --quick-mocks
# Copy/paste into your test class
```

---

## 🏆 What Makes It Special

- ✅ **Built Step-by-Step** - Created incrementally as requested
- ✅ **Zero Dependencies** - Just Python, no libraries
- ✅ **Actually Useful** - Generates real, compilable test code
- ✅ **Comprehensive** - Analysis + Generation in one tool
- ✅ **Well Documented** - Multiple guides for different needs
- ✅ **Working Examples** - Try it immediately

---

## 💡 Quick Tips

1. **Always analyze first** - Understand before generating
2. **Focus on 🔴 complex methods** - They need tests most
3. **Customize generated tests** - They're starting points
4. **Use quick mocks** - Perfect for existing test classes
5. **Iterate** - Analyze → Generate → Customize → Test

---

## 🎬 Try It Now!

```bash
# See analysis in action
python main.py analyze examples/UserService.java

# Generate your first test
python main.py generate examples/UserService.java -o test.java

# Quick mocks
python main.py generate examples/PaymentProcessor.java --quick-mocks
```

---

## 🚦 Next Steps

1. **New User?** → Start with [QUICKSTART.md](QUICKSTART.md)
2. **Want Examples?** → Check [DEMO.md](DEMO.md)
3. **Need Details?** → Read [README.md](README.md)
4. **Curious How?** → See [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)

---

## 📦 Requirements

- Python 3.7 or higher
- Java source files (.java)
- That's it! No external libraries needed

---

## 🎉 Result

A complete, working CLI tool for analyzing Java legacy code and generating Mockito test mocks - **built step-by-step as requested!**

[View the complete project](computer:///mnt/user-data/outputs/java-mock-generator)

---

**Happy testing! 🧪✨**

*Built with ❤️ for making legacy Java code testable*

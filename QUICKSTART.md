# 🎓 AI Learning Agent - Quick Start Guide

## 🚀 Quick Setup (2 Minutes)

### Step 1: Install Dependencies

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 2: Run the Application

**Windows:**
```bash
python app.py
```

Or simply double-click `run.bat`

**macOS/Linux:**
```bash
python3 app.py
```

Or run:
```bash
bash run.sh
```

### Step 3: Access the Application

Open your browser and go to:
```
http://localhost:5000
```

---

## 📋 First Time Usage

### 1. **Register an Account**
- Navigate to the registration page
- Create a username and password
- Confirm password matches
- Password must be at least 6 characters

### 2. **Login**
- Enter your credentials
- You'll be redirected to your dashboard

### 3. **Create Your First Course**
- Click "Create New Course" button
- Enter a course name (examples):
  - `Python` - Learn Python programming
  - `Machine Learning` - Master ML algorithms
  - `Cyber Security` - Learn cybersecurity basics
  - `Web Development` - Build web apps
  - Or any custom topic!

### 4. **AI Generates Your Course**
- The system automatically creates:
  - 3 modules (or more)
  - 2-3 subtopics per module
  - Learning content for each topic
  - Tasks to complete
  - Quiz questions

### 5. **Learn & Complete Modules**
- Click "Start Learning" on your course
- Select Module 1
- For each subtopic:
  - Read the learning content
  - Complete the task
  - Answer the quiz question
- Submit both task and quiz to pass

### 6. **Module Completion**
- Both task AND quiz must be completed
- You'll see checkmarks when done
- Module 2 unlocks after Module 1 is complete

### 7. **Take Final Exam**
- After all modules are complete
- Return to course page
- Click "Take Final Exam"
- Answer 10 questions
- Score ≥ 60% to pass

### 8. **Download Certificate**
- If you pass the final exam
- Certificate is automatically generated
- Download the PDF certificate
- Shows your name, course, and completion date

---

## 🎯 Example Walkthrough

### Create a Python Course

1. **Register/Login**
   - Username: `john_doe`
   - Password: `secure123`

2. **Create Course**
   - Course Name: `Python`
   - System generates Python fundamentals course

3. **Module 1: Python Basics**
   - Subtopic 1: Introduction to Python
   - Subtopic 2: Variables and Data Types
   - Task: Install Python and run "Hello, World!"
   - Quiz: Who created Python? → Answer: Guido van Rossum

4. **Module 2: Control Flow**
   - Subtopic 1: Conditional Statements
   - Subtopic 2: Loops
   - Task: Create a multiplication table
   - Quiz: What keyword skips an iteration? → Answer: continue

5. **Module 3: Functions and Modules**
   - Subtopic 1: Defining Functions
   - Task: Create factorial function
   - Quiz: What keyword returns a value? → Answer: return

6. **Final Exam**
   - 10 questions from all modules
   - Questions from each module
   - Pass: 60% (6+ correct answers)
   - Get PDF certificate

---

## 🕐 Understanding the Timer

### Task Timer (5 Minutes)
- **Purpose**: Encourage timely task completion
- **Duration**: 5 minutes (300 seconds)
- **Display**: Shows countdown in MM:SS format
- **Warning**: Timer turns red when < 1 minute remains
- **Effect**: You can still submit after time expires

### Why 5 Minutes?
- Realistic constraint for learning
- Encourages focused work
- Simulates exam conditions
- Prevents indefinite task delays

### Timer Tips
- Read the task carefully before starting
- Use your time efficiently
- Submit before time runs out (optional, but encouraged)
- You can still answer after timer expires

---

## 💡 Test Accounts

Try these pre-loaded course examples:

### Python Course
- Learn: Variables, Control Flow, Functions
- Tasks: Write Python code
- Quiz: Python fundamentals
- Difficulty: Beginner

### Machine Learning Course
- Learn: ML fundamentals, applications
- Tasks: Research and analysis
- Quiz: ML concepts
- Difficulty: Intermediate

### Cyber Security Course
- Learn: Security basics, threats, best practices
- Tasks: Create security checklist
- Quiz: CIA triad concepts
- Difficulty: Beginner

### Web Development Course
- Learn: HTML, CSS, JavaScript basics
- Tasks: Build web pages
- Quiz: Web standards
- Difficulty: Beginner

---

## 🔒 Security Notes

- **Passwords are hashed** - Never stored in plain text
- **Session-based authentication** - Secure login
- **CSRF protection ready** - Add tokens for forms if deploying
- **SQL injection prevention** - All queries are parameterized

### Best Practices
- Use strong passwords (8+ characters)
- Don't share your account
- Log out on public computers
- Clear browser cookies periodically

---

## 🐛 Troubleshooting

### "Port 5000 is already in use"
Edit `app.py` line 603:
```python
app.run(debug=True, port=5001)  # Change to 5001 or any free port
```

### "Module not found" error
Ensure virtual environment is activated:
```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### Database issues
Delete the database and restart:
```bash
rm lms.db  # macOS/Linux
del lms.db  # Windows

python app.py
```

### Timer not showing
- Refresh the page
- Clear browser cache
- Check browser console for errors

### Quiz answer not accepted
- Check exact spelling (case-insensitive)
- Remove extra spaces (trimmed automatically)
- Try the suggested answer format

---

## 📚 Course Content Examples

### Task Examples
- "Install Python and take a screenshot"
- "Write 5 points about the topic"
- "Create a MySQL query to fetch users"
- "Explain the concept in 5 lines"
- "Build a simple webpage"

### Quiz Examples
- "What does CPU stand for?" → Answer variations accepted
- "Name one security best practice" → Custom answer checking
- "Define machine learning in 1 sentence"
- "What's the main purpose of this technology?"

---

## 📊 Progress Tracking

### Module Progress Indicators
- ✅ **Task Completed** - Checkmark when submitted
- ✅ **Quiz Passed** - Checkmark when correct answer
- 🔓 **Module Complete** - Both task + quiz done
- 🔒 **Module Locked** - Requires previous module completion

### Course Progress Bar
- Shows overall completion percentage
- Visual progress indicator
- Updated in real-time
- Shows modules completed

---

## 🎓 Certificate Generation

### Certificate Includes
- Student's full name
- Course name completed
- Completion date
- Certificate number (unique)
- Professional design
- Downloadable as PDF

### Certificate Quality
- Professional certificate format
- High-quality PDF output
- Can be printed or shared
- Includes decorative borders
- Official-looking design

---

## 🔗 Important URLs

| Page | URL | Purpose |
|------|-----|---------|
| Login | `http://localhost:5000/login` | User login |
| Register | `http://localhost:5000/register` | New account |
| Dashboard | `http://localhost:5000/dashboard` | My courses |
| Course | `http://localhost:5000/course/1` | Course details |
| Module | `http://localhost:5000/module/1` | Module contents |
| Subtopic | `http://localhost:5000/subtopic/1` | Learning page |
| Final Exam | `http://localhost:5000/final-exam/1` | Take exam |
| Certificate | `http://localhost:5000/certificate/1` | Download cert |

---

## 💻 System Requirements

### Minimum
- Python 3.7+
- 50MB disk space
- 256MB RAM
- Modern web browser

### Recommended
- Python 3.9+
- 200MB disk space
- 1GB RAM
- Chrome, Firefox, Safari, or Edge

---

## 🎨 Browser Compatibility

| Browser | Support | Status |
|---------|---------|--------|
| Chrome | 90+ | ✅ Full |
| Firefox | 88+ | ✅ Full |
| Safari | 14+ | ✅ Full |
| Edge | 90+ | ✅ Full |
| IE 11 | - | ❌ Not supported |

---

## 📱 Mobile Support

- **Responsive design** - Works on tablets and phones
- **Touch-friendly**  - Large buttons and inputs
- **Optimized layout** - Adapts to smaller screens
- **Full functionality** - All features work on mobile

---

## 💪 Next Steps

1. ✅ Set up the application
2. ✅ Create your first course
3. ✅ Complete all modules
4. ✅ Pass the final exam
5. ✅ Download your certificate
6. ✅ Create more courses
7. ✅ Explore different topics
8. ✅ Share your progress

---

## 🎉 Happy Learning!

Enjoy learning with AI-powered courses!

For more help, see the full README.md file.

Questions or issues? Check the troubleshooting section or review the code comments.

**Let's learn something awesome! 🚀**

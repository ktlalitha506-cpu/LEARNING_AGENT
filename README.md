# AI Learning Agent - LMS

A complete AI-powered Learning Management System built with Flask, SQLite, and modern web technologies.

## 🎓 Features

### 1. **User Authentication**
- User registration with password hashing
- Secure login system
- Session management
- Password validation

### 2. **AI Course Generation**
- Automatic course generation based on course name
- Pre-built templates for popular courses:
  - Python Programming
  - Machine Learning
  - Cyber Security
  - Web Development
  - And custom courses for any topic

### 3. **Course Structure**
- **Courses** - Top-level learning paths
- **Modules** - Organized lesson sections
- **Subtopics** - Individual lessons with:
  - Learning content
  - Practical tasks
  - Quiz questions

### 4. **Learning Features**
- **5-Minute Task Timer** - JavaScript-based countdown
- **Task System** - Submit and mark completion
- **Quiz System** - Automatic answer checking
- **Progress Tracking** - Real-time progress updates
- **Module Unlock System** - Sequential module completion

### 5. **Final Exam**
- 10-question comprehensive exam
- 60% passing score requirement
- Automatic scoring
- Instant results

### 6. **Certificate Generation**
- PDF certificate generation using ReportLab
- Professional certificate design
- Student name, course, and completion date
- Downloadable certificates for passed exams

### 7. **Database**
- SQLite database with comprehensive schema
- User management
- Course and module tracking
- Progress monitoring
- Score storage
- Certificate records

## 📁 Project Structure

```
learning_agent/
├── app.py                 # Main Flask application
├── database.py            # Database operations
├── ai_generator.py        # AI course content generation
├── certificate.py         # PDF certificate generation
├── requirements.txt       # Dependencies
├── templates/             # HTML templates
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── course.html
│   ├── module.html
│   ├── subtopic.html
│   ├── final_exam.html
│   ├── 404.html
│   └── 500.html
├── static/               # Static files
│   ├── style.css         # Main stylesheet
│   └── timer.js          # Timer and utility functions
└── certificates/         # Generated PDF certificates
```

## 🚀 Setup Instructions

### 1. **Install Python**
Ensure you have Python 3.7+ installed.

### 2. **Create Virtual Environment**
```bash
python -m venv venv
```

### 3. **Activate Virtual Environment**

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 4. **Install Dependencies**
```bash
pip install -r requirements.txt
```

### 5. **Initialize Database**
The database is automatically initialized when the app starts.

### 6. **Run the Application**
```bash
python app.py
```

The application will start at `http://localhost:5000`

## 🔗 Routes

### Authentication
- `/register` - Register new user
- `/login` - Login to account
- `/logout` - Logout from account

### Learning
- `/dashboard` - View all courses
- `/create-course` - Create new course
- `/course/<id>` - View course modules
- `/module/<id>` - View module subtopics
- `/subtopic/<id>` - Learn and complete subtopic

### Assessment
- `/final-exam/<course_id>` - Take final exam
- `/certificate/<course_id>` - Download certificate

### APIs
- `/api/progress/<course_id>` - Get course progress
- `/api/module-status/<module_id>` - Get module status

## 💾 Database Schema

### Users Table
- id (PRIMARY KEY)
- username (UNIQUE)
- password (hashed)
- email
- created_at

### Courses Table
- id (PRIMARY KEY)
- user_id (FOREIGN KEY)
- course_name
- course_description
- created_at

### Modules Table
- id (PRIMARY KEY)
- course_id (FOREIGN KEY)
- module_name
- module_order

### Subtopics Table
- id (PRIMARY KEY)
- module_id (FOREIGN KEY)
- title
- content
- task
- quiz_question
- quiz_answer

### Progress Table
- id (PRIMARY KEY)
- user_id (FOREIGN KEY)
- module_id (FOREIGN KEY)
- task_completed
- quiz_completed
- quiz_score
- completed
- completed_at

### Scores Table
- id (PRIMARY KEY)
- user_id (FOREIGN KEY)
- course_id (FOREIGN KEY)
- final_exam_score
- passed
- completed_at

### Certificates Table
- id (PRIMARY KEY)
- user_id (FOREIGN KEY)
- course_id (FOREIGN KEY)
- certificate_date

## 🎯 How to Use

### 1. **Register & Login**
- Create a new account with username and password
- Login with your credentials

### 2. **Create a Course**
- From dashboard, click "Create New Course"
- Enter a course name (e.g., "Python", "Machine Learning")
- AI automatically generates modules, subtopics, tasks, and quizzes

### 3. **Learn**
- Browse course modules
- Complete subtopics:
  - Read learning content
  - Submit task (5-minute timer)
  - Answer quiz question
- Module unlocks when task + quiz are complete

### 4. **Take Final Exam**
- After completing all modules
- Take the 10-question final exam
- Score ≥ 60% to pass

### 5. **Get Certificate**
- Upon passing final exam
- Certificate is automatically generated
- Download PDF certificate

## 🔐 Security Features

- Password hashing with werkzeug
- Session management
- CSRF protection ready
- SQL injection prevention with parameterized queries
- User authorization checks

## 🎨 UI/UX Features

- Modern responsive design
- Bootstrap 5 components
- Gradient backgrounds
- Smooth animations
- Progress indicators
- Real-time timer
- Status badges
- Flash messages for feedback

## 📊 Course Templates

### Python
- Python Basics
- Control Flow
- Functions and Modules

### Machine Learning
- ML Fundamentals

### Cyber Security
- Security Basics

### Web Development
- Web Development Basics

### Custom Courses
Generated dynamically for any topic entered by user

## 🧪 Testing

### Test Course Creation
1. Login
2. Create course: "Python" or "Machine Learning"
3. Complete modules and take final exam

### Test Admin Features
- Monitor user progress
- View course analytics
- Download certificates

## 🚨 Troubleshooting

### Port Already in Use
```bash
# Change port in app.py
app.run(debug=True, port=5001)
```

### Database Locked
```bash
# Remove database file and restart
rm lms.db
python app.py
```

### Module Import Error
Ensure all files are in the correct directory structure.

## 📝 Configuration

### Change Secret Key
In `app.py`, line 14:
```python
app.secret_key = 'your-custom-secret-key'
```

### Modify Timer Duration
In `subtopic.html`, line 220:
```python
let timeLeft = 300; // 5 minutes in seconds
```

### Change Passing Score
In `app.py`, line 412:
```python
passed = score >= 60  # Change 60 to desired percentage
```

## 🛠️ Development

### Add New Course Template
Edit `ai_generator.py` and add to `COURSE_TEMPLATES` dictionary:
```python
'course_name': {
    'description': 'Course description',
    'modules': [
        {
            'name': 'Module Name',
            'order': 1,
            'subtopics': [...]
        }
    ]
}
```

### Extend Database Schema
Modify `database.py` `init_db()` function to add new tables.

### Customize UI
Edit CSS in `static/style.css` and HTML templates in `templates/`.

## 📈 Future Enhancements

- [ ] Real AI API integration (OpenAI, Cohere)
- [ ] Video content support
- [ ] Discussion forums
- [ ] Peer review system
- [ ] Badges and achievements
- [ ] Course recommendations
- [ ] Email notifications
- [ ] Mobile app
- [ ] Analytics dashboard
- [ ] Two-factor authentication

## 📄 License

This project is provided as-is for educational purposes.

## 👨‍💻 Author

Created as a comprehensive LMS implementation with AI-powered course generation.

## 💬 Support

For issues or questions:
1. Check the troubleshooting section
2. Review database schema
3. Check browser console for errors
4. Review Flask debug messages

---

**Happy Learning! 🎓**

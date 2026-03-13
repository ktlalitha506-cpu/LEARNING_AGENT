# 🔧 Configuration & Customization Guide

## 📝 Configuration Files

### app.py - Main Application

```python
# Line 14: Change secret key for production
app.secret_key = 'your-secret-key-change-in-production'

# Line 603: Change port if needed
app.run(debug=True, host='0.0.0.0', port=5000)
```

### database.py - Database Settings

```python
# Line 9: Change database filename
DB_FILE = 'lms.db'

# Modify column definitions in init_db() to customize schema
```

### ai_generator.py - Course Content

```python
# Add new course templates to COURSE_TEMPLATES dictionary
# Modify existing templates to customize content
# Add new AI providers for dynamic generation
```

---

## 🎨 Customization Options

### 1. Change Colors & Theme

Edit `static/style.css`:

```css
/* Change primary color (purple) */
.btn-primary {
    background: linear-gradient(135deg, #YOUR_COLOR1 0%, #YOUR_COLOR2 100%);
}

/* Change accent colors */
.navbar {
    background: linear-gradient(135deg, #YOUR_COLOR1 0%, #YOUR_COLOR2 100%);
}
```

### 2. Modify Timer Duration

Edit `subtopic.html` (line ~220):

```javascript
let timeLeft = 600; // Change 300 to 600 for 10 minutes
```

Or globally in `timer.js`:

```javascript
class TaskTimer {
    constructor(elementId = 'timer-display', durationSeconds = 300) {
        // Change 300 to desired duration in seconds
    }
}
```

### 3. Change Passing Score

Edit `app.py` (line ~412):

```python
passed = score >= 70  # Change 60 to 70 for 70% passing score
```

### 4. Modify Task Duration

Edit `database.py` to store custom times, or edit `subtopic.html`:

```javascript
let timeLeft = 900; // 15 minutes instead of 5
```

### 5. Add New Course Templates

Edit `ai_generator.py`:

```python
COURSE_TEMPLATES = {
    'your_course': {
        'description': 'Your course description',
        'modules': [
            {
                'name': 'Module Name',
                'order': 1,
                'subtopics': [
                    {
                        'title': 'Subtopic Title',
                        'content': 'Your content here',
                        'task': 'Your task',
                        'quiz_question': 'Your question?',
                        'quiz_answer': 'Answer'
                    }
                ]
            }
        ]
    }
}
```

### 6. Customize Certificate

Edit `certificate.py` to modify PDF design:

```python
def generate_certificate(student_name, course_name, completion_date, filename):
    # Modify font sizes, colors, layout
    c.setFont("Helvetica-Bold", 48)  # Change font size
    c.setFillColor(colors.HexColor('#YOUR_COLOR'))  # Change color
```

### 7. Modify UI Layout

Edit HTML templates in `templates/`:

- `dashboard.html` - Course grid layout
- `course.html` - Module display
- `subtopic.html` - Learning interface
- `final_exam.html` - Exam layout

### 8. Change Database Schema

Edit `database.py` `init_db()` function:

```python
cursor.execute("""
    CREATE TABLE IF NOT EXISTS your_table (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ... your columns ...
    )
""")
```

---

## 🚀 Performance Optimization

### 1. Enable Production Mode

In `app.py`:

```python
# Production settings
app.run(debug=False)  # Disable debug mode
app.secret_key = 'INSERT_SECURE_RANDOM_KEY'
```

### 2. Add Caching

Install Flask-Caching:

```bash
pip install Flask-Caching
```

In `app.py`:

```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'SimpleCache'})

@app.route('/api/progress/<int:course_id>')
@cache.cached(timeout=300)
def api_progress(course_id):
    # Cached for 5 minutes
```

### 3. Database Optimization

Add indexes in `database.py`:

```python
cursor.execute("CREATE INDEX idx_user_id ON courses(user_id)")
cursor.execute("CREATE INDEX idx_course_id ON modules(course_id)")
```

### 4. CSS & JS Compression

Use external CDNs before production.

---

## 🔐 Security Hardening

### 1. HTTPS/SSL

For production, use a reverse proxy (nginx, Apache) with SSL certificates.

### 2. CSRF Protection

Install Flask-WTF:

```bash
pip install Flask-WTF
```

### 3. Rate Limiting

Install Flask-Limiter:

```bash
pip install Flask-Limiter
```

### 4. SQL Injection Prevention

Already implemented with parameterized queries. Keep it that way.

### 5. XSS Protection

Add to all templates in `<head>`:

```html
<meta http-equiv="X-UA-Compatible" content="IE=edge">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'">
```

### 6. Environment Variables

Create `.env` file:

```
FLASK_ENV=production
SECRET_KEY=your-secure-key
DATABASE_URL=sqlite:///lms.db
```

Install python-dotenv:

```bash
pip install python-dotenv
```

In app.py:

```python
from dotenv import load_dotenv
load_dotenv()
```

---

## 📊 Database Backup

### Automatic Backup

Add to `database.py`:

```python
import shutil
from datetime import datetime

def backup_database():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    shutil.copy('lms.db', f'backups/lms_{timestamp}.db')
```

### Schedule Backup

Use cron (Linux/macOS) or Task Scheduler (Windows).

---

## 🌐 Deployment Options

### 1. Heroku

Create `Procfile`:
```
web: python app.py
```

### 2. AWS

Use Elastic Beanstalk or EC2 with gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 3. DigitalOcean

Deploy with Docker:

Create `Dockerfile`:
```dockerfile
FROM python:3.9
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "app.py"]
```

### 4. Docker

```bash
docker build -t ai-learning-agent .
docker run -p 5000:5000 ai-learning-agent
```

---

## 📈 Scaling Strategies

### 1. Database Scaling
- Switch to PostgreSQL for production
- Add connection pooling
- Implement read replicas

### 2. Cache Layer
- Add Redis for session storage
- Cache frequent queries

### 3. Load Balancing
- Use Nginx/Apache for reverse proxy
- Horizontal scaling with multiple instances

### 4. CDN
- Serve static files from CDN
- Reduce server load

---

## 🧪 Testing

### Unit Tests

Create `test_app.py`:

```python
import unittest
from app import app

class TestApp(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
    
    def test_login(self):
        response = self.app.post('/login', data={
            'username': 'test',
            'password': 'test123'
        })
        self.assertEqual(response.status_code, 302)

if __name__ == '__main__':
    unittest.main()
```

Run tests:
```bash
python -m pytest test_app.py
```

---

## 📝 Logging

Add logging to `app.py`:

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/login', methods=['POST'])
def login():
    logger.info(f"Login attempt for user {username}")
    # ...
```

---

## 🎯 API Extensions

### Add REST API Response

```python
@app.route('/api/courses', methods=['GET'])
def get_courses_api():
    user_id = session['user_id']
    courses = db.get_user_courses(user_id)
    return jsonify([dict(c) for c in courses])
```

### Add CORS Support

```bash
pip install Flask-CORS
```

```python
from flask_cors import CORS
CORS(app)
```

---

## 🤖 AI Integration

### Add OpenAI Integration

```bash
pip install openai
```

```python
import openai

def generate_ai_content(prompt):
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content
```

### Add Cohere Integration

```bash
pip install cohere
```

---

## 📧 Email Integration

```bash
pip install Flask-Mail
```

```python
from flask_mail import Mail, Message

mail = Mail(app)

def send_certificate_email(user_email, course_name):
    msg = Message(
        subject=f'Certificate: {course_name}',
        recipients=[user_email],
        body='Your certificate is ready!'
    )
    mail.send(msg)
```

---

## 📞 Support & Monitoring

### Add Error Tracking

```bash
pip install sentry-sdk
```

---

## 🎊 Customization Examples

### Change Welcome Message

Edit `dashboard.html`:
```html
<p>Custom welcome message here</p>
```

### Modify Registration Requirements

Edit `app.py` validation in `register()` function.

### Add User Profile

Add to `database.py`:
```python
cursor.execute("""
    ALTER TABLE users ADD COLUMN bio TEXT
""")
```

---

## ✅ Maintenance Checklist

- [ ] Regular database backups
- [ ] Monitor server logs
- [ ] Update dependencies monthly
- [ ] Review security settings
- [ ] Test certificate generation
- [ ] Verify timer accuracy
- [ ] Check quiz auto-grading
- [ ] Monitor disk space
- [ ] Review user feedback
- [ ] Update course content

---

**For more help, check README.md and QUICKSTART.md**

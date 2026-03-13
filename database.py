import sqlite3
import os
import json
from datetime import datetime

DB_FILE = 'lms.db'

def _serialize_for_db(value):
    """Convert Python objects (dict/list) into JSON strings for storage."""
    if isinstance(value, (dict, list)):
        try:
            return json.dumps(value)
        except Exception:
            return str(value)
    return value


def _deserialize_from_db(value):
    """Attempt to parse JSON strings back into Python objects."""
    if isinstance(value, str):
        try:
            return json.loads(value)
        except Exception:
            return value
    return value


def _parse_datetime(value):
    """Parse database datetime strings into datetime objects."""
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value)
        except Exception:
            try:
                return datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
            except Exception:
                return value
    return value


def get_connection():
    """Get database connection"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with all required tables"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        email TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    # ensure points/badge columns exist for gamification
    cursor.execute("PRAGMA table_info(users)")
    cols = [r[1] for r in cursor.fetchall()]
    if 'points' not in cols:
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN points INTEGER DEFAULT 0")
        except Exception:
            pass
    if 'badge' not in cols:
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN badge TEXT DEFAULT 'Bronze'")
        except Exception:
            pass
    
    # Courses table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        course_name TEXT NOT NULL,
        course_description TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # Modules table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS modules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_id INTEGER,
        module_name TEXT NOT NULL,
        module_order INTEGER,
        FOREIGN KEY(course_id) REFERENCES courses(id)
    )
    """)
    
    # Subtopics table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS subtopics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        module_id INTEGER,
        title TEXT NOT NULL,
        content TEXT,
        task TEXT,
        quiz_question TEXT,
        quiz_answer TEXT,
        quiz_options TEXT,
        FOREIGN KEY(module_id) REFERENCES modules(id)
    )
    """)
    # make sure existing databases have the quiz_options column
    cursor.execute("PRAGMA table_info(subtopics)")
    cols = [r[1] for r in cursor.fetchall()]
    if 'quiz_options' not in cols:
        try:
            cursor.execute("ALTER TABLE subtopics ADD COLUMN quiz_options TEXT")
        except Exception:
            pass
    
    # Progress table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        module_id INTEGER,
        task_completed BOOLEAN DEFAULT 0,
        quiz_completed BOOLEAN DEFAULT 0,
        quiz_score INTEGER DEFAULT 0,
        completed BOOLEAN DEFAULT 0,
        completed_at TIMESTAMP,
        task_file TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(module_id) REFERENCES modules(id)
    )
    """)
    # ensure unique index for user/module progress and task_file column
    cursor.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_progress_user_module ON progress(user_id, module_id)"
    )
    cursor.execute("PRAGMA table_info(progress)")
    cols = [r[1] for r in cursor.fetchall()]
    if 'task_file' not in cols:
        try:
            cursor.execute("ALTER TABLE progress ADD COLUMN task_file TEXT")
        except Exception:
            pass
    
    # Scores table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS scores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        course_id INTEGER,
        final_exam_score INTEGER,
        passed BOOLEAN DEFAULT 0,
        completed_at TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(course_id) REFERENCES courses(id)
    )
    """)

    # Course points table (for per-course leaderboards)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS course_points (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        course_id INTEGER,
        points INTEGER DEFAULT 0,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(course_id) REFERENCES courses(id)
    )
    """)
    cursor.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_course_points_user_course ON course_points(user_id, course_id)"
    )
    
    # Certificates table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS certificates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        course_id INTEGER,
        certificate_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(course_id) REFERENCES courses(id)
    )
    """)
    
    # Chat history table for AI conversations
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        course_id INTEGER,
        module_id INTEGER,
        message TEXT,
        response TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(course_id) REFERENCES courses(id),
        FOREIGN KEY(module_id) REFERENCES modules(id)
    )
    """)
    
    # Study plans table for Mode 2
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS study_plans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        goal TEXT,
        plan_data TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # Uploaded documents table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS uploaded_documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        filename TEXT,
        file_path TEXT,
        content TEXT,
        analysis TEXT,
        uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    # ensure analysis column exists for processed document data
    cursor.execute("PRAGMA table_info(uploaded_documents)")
    cols = [r[1] for r in cursor.fetchall()]
    if 'analysis' not in cols:
        try:
            cursor.execute("ALTER TABLE uploaded_documents ADD COLUMN analysis TEXT")
        except Exception:
            pass

    conn.commit()
    conn.close()

def add_user(username, password, email=''):
    """Add new user to database"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password, email) VALUES (?, ?, ?)",
            (username, password, email)
        )
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return user_id
    except sqlite3.IntegrityError:
        return None

def get_user(username):
    """Get user by username"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    conn.close()
    return user

def get_user_by_id(user_id):
    """Get user by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    return user

def _compute_badge(points: int) -> str:
    """Determine badge name based on total points."""
    if points >= 1000:
        return 'Master'
    if points >= 500:
        return 'Diamond'
    if points >= 300:
        return 'Platinum'
    if points >= 150:
        return 'Gold'
    if points >= 50:
        return 'Silver'
    return 'Bronze'

def update_user_points(user_id, delta, course_id=None):
    """Add points to a user (and optionally to a course) and update badge."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT points FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return None

    current = row['points'] or 0
    new_points = current + delta

    badge = _compute_badge(new_points)

    cursor.execute(
        "UPDATE users SET points = ?, badge = ? WHERE id = ?",
        (new_points, badge, user_id)
    )

    # Optionally track per-course points for leaderboard
    if course_id is not None:
        cursor.execute(
            "SELECT points FROM course_points WHERE user_id = ? AND course_id = ?",
            (user_id, course_id)
        )
        course_row = cursor.fetchone()
        if course_row:
            course_points = (course_row['points'] or 0) + delta
            cursor.execute(
                "UPDATE course_points SET points = ? WHERE user_id = ? AND course_id = ?",
                (course_points, user_id, course_id)
            )
        else:
            cursor.execute(
                "INSERT INTO course_points (user_id, course_id, points) VALUES (?, ?, ?)",
                (user_id, course_id, delta)
            )

    conn.commit()
    conn.close()

    return {
        'points': new_points,
        'badge': badge
    }

def get_leaderboard(limit=10):
    """Return top users by overall points."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT username, points, badge FROM users ORDER BY points DESC, created_at ASC LIMIT ?",
        (limit,)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_course_leaderboard(course_id, limit=10):
    """Return top users by points within a course."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT u.username, cp.points, u.badge "
        "FROM course_points cp "
        "JOIN users u ON u.id = cp.user_id "
        "WHERE cp.course_id = ? "
        "ORDER BY cp.points DESC LIMIT ?",
        (course_id, limit)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_user_rank(user_id):
    """Return the rank of the user by points."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT points FROM users WHERE id = ?",
        (user_id,)
    )
    row = cursor.fetchone()
    if not row:
        conn.close()
        return None

    points = row['points'] or 0
    cursor.execute(
        "SELECT COUNT(*) as higher FROM users WHERE points > ?",
        (points,)
    )
    higher = cursor.fetchone()['higher']
    conn.close()
    return higher + 1

def add_course(user_id, course_name, description=''):
    """Add new course"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO courses (user_id, course_name, course_description) VALUES (?, ?, ?)",
        (user_id, course_name, description)
    )
    conn.commit()
    course_id = cursor.lastrowid
    conn.close()
    return course_id

def add_module(course_id, module_name, module_order):
    """Add module to course"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO modules (course_id, module_name, module_order) VALUES (?, ?, ?)",
        (course_id, module_name, module_order)
    )
    conn.commit()
    module_id = cursor.lastrowid
    conn.close()
    return module_id

def add_subtopic(module_id, title, content, task, quiz_question, quiz_answer, quiz_options=None):
    """Add subtopic to module"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO subtopics 
        (module_id, title, content, task, quiz_question, quiz_answer, quiz_options) 
        VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (module_id, title, content, task, quiz_question, quiz_answer, quiz_options)
    )
    conn.commit()
    subtopic_id = cursor.lastrowid
    conn.close()
    return subtopic_id

def update_subtopic_quiz_options(subtopic_id, quiz_options_json):
    """Update quiz options for a subtopic"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE subtopics SET quiz_options = ? WHERE id = ?",
        (quiz_options_json, subtopic_id)
    )
    conn.commit()
    conn.close()

def get_user_courses(user_id):
    """Get all courses for user"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM courses WHERE user_id = ?", (user_id,))
    courses = cursor.fetchall()
    conn.close()
    return courses

def get_user_course_by_name(user_id, course_name):
    """Fetch a course by name for a user"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM courses WHERE user_id = ? AND lower(course_name) = lower(?)",
        (user_id, course_name)
    )
    course = cursor.fetchone()
    conn.close()
    return course

def get_course(course_id):
    """Get course by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM courses WHERE id = ?", (course_id,))
    course = cursor.fetchone()
    conn.close()
    return course

def get_course_modules(course_id):
    """Get all modules for course"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM modules WHERE course_id = ? ORDER BY module_order",
        (course_id,)
    )
    modules = cursor.fetchall()
    conn.close()
    return modules

def get_module(module_id):
    """Get module by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM modules WHERE id = ?", (module_id,))
    module = cursor.fetchone()
    conn.close()
    return module

def get_module_subtopics(module_id):
    """Get all subtopics for module"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM subtopics WHERE module_id = ?", (module_id,))
    subtopics = cursor.fetchall()
    conn.close()
    return subtopics

def get_subtopic(subtopic_id):
    """Get subtopic by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM subtopics WHERE id = ?", (subtopic_id,))
    subtopic = cursor.fetchone()
    conn.close()
    return subtopic

def get_user_progress(user_id, course_id):
    """Get user progress for course"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get course modules
    cursor.execute(
        "SELECT id FROM modules WHERE course_id = ? ORDER BY module_order",
        (course_id,)
    )
    modules = cursor.fetchall()
    
    progress_data = []
    for module in modules:
        cursor.execute(
            "SELECT * FROM progress WHERE user_id = ? AND module_id = ?",
            (user_id, module['id'])
        )
        progress = cursor.fetchone()
        progress_data.append({
            'module_id': module['id'],
            'completed': progress['completed'] if progress else False,
            'task_completed': progress['task_completed'] if progress else False,
            'quiz_completed': progress['quiz_completed'] if progress else False,
            'quiz_score': progress['quiz_score'] if progress else 0
        })
    
    conn.close()
    return progress_data

def update_task_completion(user_id, module_id, task_file=None, course_id=None):
    """Mark task as completed, optionally storing file path.

    Awards points on first completion.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT task_completed, quiz_completed FROM progress WHERE user_id = ? AND module_id = ?",
        (user_id, module_id)
    )
    existing = cursor.fetchone()
    already_completed = existing and existing['task_completed']

    if task_file:
        cursor.execute(
            """INSERT INTO progress (user_id, module_id, task_completed, task_file) 
            VALUES (?, ?, 1, ?) ON CONFLICT(user_id, module_id) 
            DO UPDATE SET task_completed = 1, task_file = ?""",
            (user_id, module_id, task_file, task_file)
        )
    else:
        cursor.execute(
            """INSERT INTO progress (user_id, module_id, task_completed) 
            VALUES (?, ?, 1) ON CONFLICT(user_id, module_id) 
            DO UPDATE SET task_completed = 1""",
            (user_id, module_id)
        )

    # Check if both task and quiz are completed
    cursor.execute(
        "SELECT task_completed, quiz_completed FROM progress WHERE user_id = ? AND module_id = ?",
        (user_id, module_id)
    )
    progress = cursor.fetchone()
    if progress and progress['task_completed'] and progress['quiz_completed']:
        cursor.execute(
            "UPDATE progress SET completed = 1 WHERE user_id = ? AND module_id = ?",
            (user_id, module_id)
        )

    conn.commit()
    conn.close()

    # Award points once per task
    if not already_completed:
        update_user_points(user_id, 10, course_id=course_id)
        return 10
    return 0

def update_quiz_completion(user_id, module_id, score, course_id=None):
    """Mark quiz as completed, update score, and award points."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT quiz_completed FROM progress WHERE user_id = ? AND module_id = ?",
        (user_id, module_id)
    )
    existing = cursor.fetchone()
    already_completed = existing and existing['quiz_completed']

    cursor.execute(
        """INSERT INTO progress (user_id, module_id, quiz_completed, quiz_score) 
        VALUES (?, ?, 1, ?) ON CONFLICT(user_id, module_id) 
        DO UPDATE SET quiz_completed = 1, quiz_score = ?""",
        (user_id, module_id, score, score)
    )

    # Check if both task and quiz are completed
    cursor.execute(
        "SELECT task_completed, quiz_completed FROM progress WHERE user_id = ? AND module_id = ?",
        (user_id, module_id)
    )
    progress = cursor.fetchone()
    if progress and progress['task_completed'] and progress['quiz_completed']:
        cursor.execute(
            "UPDATE progress SET completed = 1 WHERE user_id = ? AND module_id = ?",
            (user_id, module_id)
        )

    conn.commit()
    conn.close()

    # Award points once per quiz
    if not already_completed:
        update_user_points(user_id, score, course_id=course_id)
        return score
    return 0
    return 0

def is_module_unlocked(user_id, module_id):
    """Check if module is unlocked (previous modules completed)"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get module info
    cursor.execute("SELECT module_order, course_id FROM modules WHERE id = ?", (module_id,))
    module = cursor.fetchone()
    
    if not module or module['module_order'] == 1:
        conn.close()
        return True
    
    # Check if previous module is completed
    cursor.execute(
        """SELECT completed FROM progress 
        WHERE user_id = ? AND module_id IN 
        (SELECT id FROM modules WHERE course_id = ? AND module_order = ?)""",
        (user_id, module['course_id'], module['module_order'] - 1)
    )
    
    result = cursor.fetchone()
    conn.close()
    
    return result and result['completed']

def add_final_exam_score(user_id, course_id, score, passed):
    """Add final exam score"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO scores (user_id, course_id, final_exam_score, passed, completed_at) 
        VALUES (?, ?, ?, ?, ?)""",
        (user_id, course_id, score, passed, datetime.now())
    )
    conn.commit()
    conn.close()

def add_certificate(user_id, course_id):
    """Add certificate record"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO certificates (user_id, course_id) VALUES (?, ?)",
        (user_id, course_id)
    )
    conn.commit()
    conn.close()

def get_certificate(user_id, course_id):
    """Get certificate if exists"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM certificates WHERE user_id = ? AND course_id = ?",
        (user_id, course_id)
    )
    cert = cursor.fetchone()
    conn.close()
    return cert

# Chat history functions
def save_chat_message(user_id, message, response, course_id=None, module_id=None):
    """Save a chat message and AI response"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO chat_history (user_id, course_id, module_id, message, response) VALUES (?, ?, ?, ?, ?)",
        (user_id, course_id, module_id, message, response)
    )
    conn.commit()
    conn.close()

def get_chat_history(user_id, course_id=None, module_id=None, limit=50):
    """Get chat history for user, optionally filtered by course/module"""
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM chat_history WHERE user_id = ?"
    params = [user_id]
    
    if course_id:
        query += " AND course_id = ?"
        params.append(course_id)
    
    if module_id:
        query += " AND module_id = ?"
        params.append(module_id)
    
    query += " ORDER BY timestamp DESC LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    history = cursor.fetchall()
    conn.close()
    return history

# Study plans functions
def save_study_plan(user_id, goal, plan_data):
    """Save a study plan for user"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO study_plans (user_id, goal, plan_data) VALUES (?, ?, ?)",
        (user_id, goal, _serialize_for_db(plan_data))
    )
    conn.commit()
    plan_id = cursor.lastrowid
    conn.close()
    return plan_id

def get_user_study_plans(user_id):
    """Get all study plans for user"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM study_plans WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()

    plans = []
    for row in rows:
        plan = dict(row)
        plan['created_at'] = _parse_datetime(plan.get('created_at'))
        plan_data = _deserialize_from_db(plan.get('plan_data'))
        plan['plan'] = plan_data if isinstance(plan_data, dict) else {}
        plans.append(plan)
    return plans

def get_study_plan(plan_id):
    """Get a specific study plan"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM study_plans WHERE id = ?", (plan_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return None

    plan = dict(row)
    plan['created_at'] = _parse_datetime(plan.get('created_at'))
    plan_data = _deserialize_from_db(plan.get('plan_data'))
    plan['plan'] = plan_data if isinstance(plan_data, dict) else {}
    return plan

# Document upload functions
def save_uploaded_document(user_id, filename, file_path, content, analysis=None):
    """Save uploaded document info"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO uploaded_documents (user_id, filename, file_path, content, analysis) VALUES (?, ?, ?, ?, ?)",
        (user_id, filename, file_path, content, _serialize_for_db(analysis))
    )
    conn.commit()
    doc_id = cursor.lastrowid
    conn.close()
    return doc_id

def get_user_documents(user_id):
    """Get all documents uploaded by user"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM uploaded_documents WHERE user_id = ? ORDER BY uploaded_at DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()

    docs = []
    for row in rows:
        doc = dict(row)
        analysis = _deserialize_from_db(doc.get('analysis'))
        if isinstance(analysis, dict):
            doc.update(analysis)
        else:
            # Ensure templates can safely access expected keys
            doc.setdefault('summary', '')
            doc.setdefault('key_points', [])
            doc.setdefault('topics', [])
            doc.setdefault('study_questions', [])
        docs.append(doc)
    return docs

def get_document(doc_id):
    """Get a specific document"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM uploaded_documents WHERE id = ?", (doc_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return None

    doc = dict(row)
    analysis = _deserialize_from_db(doc.get('analysis'))
    if isinstance(analysis, dict):
        doc.update(analysis)
    else:
        doc.setdefault('summary', '')
        doc.setdefault('key_points', [])
        doc.setdefault('topics', [])
        doc.setdefault('study_questions', [])
    return doc


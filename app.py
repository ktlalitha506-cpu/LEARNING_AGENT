"""
AI-Powered Learning Management System (LMS)
Flask Application with SQLite Database and AI Course Generation
"""

from flask import Flask, render_template, request, redirect, session, send_file, jsonify, flash, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os
import json
import random
import database as db
import ai_generator as ai
from certificate import generate_certificate
from datetime import datetime

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'

# Create static directories if they don't exist
os.makedirs('static', exist_ok=True)
os.makedirs('certificates', exist_ok=True)

# ==================== DECORATORS ====================

def login_required(f):
    """Decorator to check if user is logged in"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first', 'warning')
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated_function

# ==================== AUTHENTICATION ROUTES ====================

@app.route('/')
def index():
    """Home page - redirect to dashboard if logged in, otherwise to login"""
    if 'user_id' in session:
        return redirect('/dashboard')
    return redirect('/login')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        email = request.form.get('email', '').strip()
        
        # Validation
        if not username or not password:
            flash('Username and password are required', 'danger')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters', 'danger')
            return render_template('register.html')
        
        # Hash password
        hashed_password = generate_password_hash(password)
        
        # Add user to database
        user_id = db.add_user(username, hashed_password, email)
        
        if user_id:
            flash('Registration successful! Please login.', 'success')
            return redirect('/login')
        else:
            flash('Username already exists', 'danger')
            return render_template('register.html')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login - accepts any username/password for demo purposes"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username:
            flash('Username is required', 'danger')
            return render_template('login.html')
        
        # For demo: accept any username/password, create user if not exists
        user = db.get_user(username)
        
        if not user:
            # Create new user with dummy hashed password
            hashed_password = generate_password_hash('demo_password')
            user_id = db.add_user(username, hashed_password, f'{username}@demo.com')
            if user_id:
                user = db.get_user(username)
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash(f'Welcome, {username}!', 'success')
            return redirect('/dashboard')
        else:
            flash('Login failed', 'danger')
            return render_template('login.html')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out', 'info')
    return redirect('/login')

# ==================== DASHBOARD ROUTES ====================

@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard - display all courses"""
    user_id = session['user_id']
    username = session['username']
    
    courses = db.get_user_courses(user_id)
    # remove duplicate names (case insensitive) to avoid clutter
    seen = set()
    unique_courses = []
    for c in courses:
        name = c['course_name'] or ''
        key = name.lower()
        if key not in seen:
            seen.add(key)
            unique_courses.append(c)
    courses = unique_courses

    # provide gamification info
    user = db.get_user_by_id(user_id)
    points = user['points'] if user else 0
    badge = user['badge'] if user else 'Bronze'
    rank = db.get_user_rank(user_id) or 0

    # progress to next badge
    badge_thresholds = [0, 50, 150, 300, 500, 1000]
    next_threshold = next((t for t in badge_thresholds if t > points), None)
    points_to_next = next_threshold - points if next_threshold is not None else 0
    ratio = (points / next_threshold) if next_threshold else 1

    return render_template(
        'dashboard.html',
        username=username,
        courses=courses,
        points=points,
        badge=badge,
        rank=rank,
        next_badge_threshold=next_threshold,
        points_to_next=points_to_next,
        progress_ratio=ratio
    )

@app.route('/leaderboard')
@login_required
def leaderboard():
    """Leaderboard view (global or per-course)"""
    user_id = session['user_id']
    user = db.get_user_by_id(user_id)
    points = user['points'] if user else 0
    badge = user['badge'] if user else 'Bronze'
    rank = db.get_user_rank(user_id) or 0

    course_id = request.args.get('course_id', type=int)
    if course_id:
        leaders = db.get_course_leaderboard(course_id, 10)
        title = 'Course leaderboard'
    else:
        leaders = db.get_leaderboard(10)
        title = 'Global leaderboard'

    return render_template(
        'leaderboard.html',
        leaders=leaders,
        points=points,
        badge=badge,
        rank=rank,
        title=title,
        course_id=course_id
    )

@app.route('/create-course', methods=['GET', 'POST'])
@login_required
def create_course():
    """Create new AI-generated course"""
    if request.method == 'POST':
        course_name = request.form.get('course_name', '').strip()
        
        if not course_name:
            flash('Course name is required', 'danger')
            return render_template('dashboard.html')
        
        user_id = session['user_id']
        # prevent duplicates
        existing = db.get_user_course_by_name(user_id, course_name)
        if existing:
            flash('You already have a course with that name. Redirected to existing course.', 'warning')
            return redirect(f"/course/{existing['id']}")
        
        try:
            # Create course in database
            course_id = db.add_course(user_id, course_name, f'Learn {course_name}')
            
            # Generate course content using AI
            modules_data = ai.generate_course(course_name)
            
            # Add modules and subtopics to database
            for module_data in modules_data:
                module_id = db.add_module(
                    course_id,
                    module_data['name'],
                    module_data['order']
                )
                
                for subtopic_data in module_data['subtopics']:
                    # ensure quiz options list exists
                    options = subtopic_data.get('quiz_options')
                    if not options:
                        # create simple options array with two generic wrong answers
                        corr = subtopic_data.get('quiz_answer','')
                        options = [corr, 'Option A', 'Option B']
                    db.add_subtopic(
                        module_id,
                        subtopic_data['title'],
                        subtopic_data['content'],
                        subtopic_data['task'],
                        subtopic_data['quiz_question'],
                        subtopic_data['quiz_answer'],
                        json.dumps(options)
                    )
            
            flash(f'Course "{course_name}" created successfully!', 'success')
            return redirect(f'/course/{course_id}')
        
        except Exception as e:
            flash(f'Error creating course: {str(e)}', 'danger')
            return redirect('/dashboard')
    
    return render_template('dashboard.html')

# ==================== COURSE ROUTES ====================

@app.route('/course/<int:course_id>')
@login_required
def course(course_id):
    """Display course with modules"""
    user_id = session['user_id']
    
    course = db.get_course(course_id)
    if not course or course['user_id'] != user_id:
        flash('Course not found', 'danger')
        return redirect('/dashboard')
    
    # fetch modules; if none exist yet, auto-generate using AI and store them
    modules = db.get_course_modules(course_id)
    if not modules:
        # this can happen if the course was created before template columns existed or during schema issues
        try:
            modules_data = ai.generate_course(course['course_name'])
            for module_data in modules_data:
                module_id = db.add_module(
                    course_id,
                    module_data['name'],
                    module_data.get('order')
                )
                for subtopic_data in module_data.get('subtopics', []):
                    # Ensure quiz options exist
                    quiz_options = subtopic_data.get('quiz_options')
                    if not quiz_options:
                        correct = subtopic_data.get('quiz_answer', '')
                        quiz_options = [correct, 'Option A', 'Option B', 'Option C']
                        random.shuffle(quiz_options)
                    db.add_subtopic(
                        module_id,
                        subtopic_data['title'],
                        subtopic_data['content'],
                        subtopic_data['task'],
                        subtopic_data['quiz_question'],
                        subtopic_data['quiz_answer'],
                        json.dumps(quiz_options)
                    )
            # reload modules after generation
            modules = db.get_course_modules(course_id)
        except Exception:
            # ignore errors here; modules will remain empty if generation fails
            pass
    
    progress = db.get_user_progress(user_id, course_id)
    
    # Calculate completion percentage
    total_modules = len(modules)
    completed_modules = sum(1 for p in progress if p['completed'])
    completion_percentage = int((completed_modules / total_modules * 100) if total_modules > 0 else 0)
    
    # Check if all modules completed
    all_completed = completed_modules == total_modules
    
    return render_template(
        'course.html',
        course_id=course_id,
        course_name=course['course_name'],
        modules=modules,
        progress=progress,
        completion_percentage=completion_percentage,
        all_completed=all_completed
    )

# ==================== MODULE ROUTES ====================

@app.route('/module/<int:module_id>')
@login_required
def module(module_id):
    """Display module with subtopics"""
    user_id = session['user_id']
    
    module_data = db.get_module(module_id)
    course_id = module_data['course_id']
    
    # Check authorization
    course = db.get_course(course_id)
    if not course or course['user_id'] != user_id:
        flash('Access denied', 'danger')
        return redirect('/dashboard')
    
    # Check if module is unlocked
    if not db.is_module_unlocked(user_id, module_id):
        flash('Complete the previous module first', 'warning')
        return redirect(f'/course/{course_id}')
    
    subtopics = db.get_module_subtopics(module_id)
    
    return render_template(
        'module.html',
        module_id=module_id,
        module_name=module_data['module_name'],
        course_id=course_id,
        subtopics=subtopics
    )

# ==================== SUBTOPIC ROUTES ====================

@app.route('/subtopic/<int:subtopic_id>')
@login_required
def subtopic(subtopic_id):
    """Display subtopic with learning content, task, and quiz"""
    user_id = session['user_id']
    
    subtopic = db.get_subtopic(subtopic_id)
    if not subtopic:
        flash('Subtopic not found', 'danger')
        return redirect('/dashboard')
    
    module = db.get_module(subtopic['module_id'])
    course = db.get_course(module['course_id'])
    
    # Check authorization
    if course['user_id'] != user_id:
        flash('Access denied', 'danger')
        return redirect('/dashboard')
    
    # parse options if present
    quiz_options = []
    if subtopic['quiz_options']:
        try:
            quiz_options = json.loads(subtopic['quiz_options']) or []
        except Exception:
            quiz_options = []

    # Ensure the correct answer is always present in options
    correct_answer = (subtopic['quiz_answer'] or '').strip() if subtopic['quiz_answer'] is not None else ''

    # Replace placeholder options (e.g. "Wrong option 1") with better defaults
    def is_placeholder(opt: str) -> bool:
        if not isinstance(opt, str):
            return False
        return any(p in opt.lower() for p in ['wrong option', 'option a', 'option b', 'correct answer'])

    if correct_answer:
        normalized_options = [opt.strip().lower() for opt in quiz_options if isinstance(opt, str)]

        if correct_answer.lower() not in normalized_options or any(is_placeholder(opt) for opt in quiz_options):
            # Build a small set of plausible wrong answers based on the correct answer
            base = correct_answer.lower()
            wrongs = []
            if 'tuple' in base:
                wrongs = ['list', 'dict', 'set']
            elif 'html' in base:
                wrongs = ['css', 'javascript', 'python']
            elif 'java' in base:
                wrongs = ['python', 'c++', 'javascript']
            elif 'sun microsystems' in base:
                wrongs = ['microsoft', 'google', 'apple']
            elif 'elif' in base:
                wrongs = ['else', 'if', 'switch']
            elif 'continue' in base:
                wrongs = ['break', 'pass', 'return']
            else:
                wrongs = ['Option A', 'Option B', 'Option C']

            quiz_options = [correct_answer] + wrongs[:3]
            random.shuffle(quiz_options)
            db.update_subtopic_quiz_options(subtopic_id, json.dumps(quiz_options))

    # If no options exist, generate some basic ones
    if not quiz_options and correct_answer:
        quiz_options = [correct_answer, 'Option A', 'Option B', 'Option C']
        random.shuffle(quiz_options)
        db.update_subtopic_quiz_options(subtopic_id, json.dumps(quiz_options))

    # If no options, generate some basic ones
    if not quiz_options:
        quiz_options = [correct_answer, 'Option A', 'Option B', 'Option C']
        # Shuffle options to randomize correct answer position
    return render_template(
        'subtopic.html',
        subtopic_id=subtopic_id,
        module_id=subtopic['module_id'],
        course_id=module['course_id'],
        title=subtopic['title'],
        content=subtopic['content'],
        task=subtopic['task'],
        quiz_question=subtopic['quiz_question'],
        quiz_answer=subtopic['quiz_answer'],
        quiz_options=quiz_options
    )

# ==================== TASK ROUTES ====================

@app.route('/submit-task/<int:module_id>', methods=['POST'])
@login_required
def submit_task(module_id):
    """Submit task completion (optionally with file)"""
    user_id = session['user_id']
    try:
        # handle file upload if provided
        file_path = None
        if 'task_file' in request.files:
            f = request.files['task_file']
            if f and f.filename:
                from werkzeug.utils import secure_filename
                filename = secure_filename(f.filename)
                dest = os.path.join('static', 'uploads')
                os.makedirs(dest, exist_ok=True)
                save_path = os.path.join(dest, filename)
                f.save(save_path)
                file_path = save_path
        # Mark task as completed and award points
        module = db.get_module(module_id)
        course_id = module['course_id'] if module else None
        points_awarded = db.update_task_completion(user_id, module_id, task_file=file_path, course_id=course_id)

        msg = 'Task submitted successfully!'
        if points_awarded:
            msg = f'Task submitted successfully! (+{points_awarded} points)'
        return jsonify({
            'success': True,
            'message': msg,
            'points_awarded': points_awarded
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error submitting task: {str(e)}'
        }), 400

# ==================== QUIZ ROUTES ====================

@app.route('/submit-quiz/<int:subtopic_id>', methods=['POST'])
@login_required
def submit_quiz(subtopic_id):
    """Submit quiz answers for a specific subtopic"""
    user_id = session['user_id']

    try:
        user_answer = request.form.get('answer', '').strip().lower()

        # Get correct answer for this subtopic
        subtopic = db.get_subtopic(subtopic_id)
        if not subtopic:
            return jsonify({
                'success': False,
                'message': 'No quiz found'
            }), 400

        correct_answer = (subtopic['quiz_answer'] or '').strip().lower() if subtopic['quiz_answer'] is not None else ''

        # Check answer (normalized)
        is_correct = user_answer == correct_answer
        
        if is_correct:
            # Update quiz completion and award points
            module_id = subtopic['module_id']
            module = db.get_module(module_id)
            course_id = module['course_id'] if module else None
            points_awarded = db.update_quiz_completion(user_id, module_id, 100, course_id=course_id)

            msg = 'Correct! Quiz passed.'
            if points_awarded:
                msg = f'{msg} (+{points_awarded} points)'
            return jsonify({
                'success': True,
                'message': msg,
                'correct': True,
                'points_awarded': points_awarded
            })
        else:
            return jsonify({
                'success': False,
                'message': f'Incorrect. The answer is: {correct_answer}',
                'correct': False,
                'correct_answer': correct_answer
            })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error submitting quiz: {str(e)}'
        }), 400

# ==================== FINAL EXAM ROUTES ====================

@app.route('/final-exam/<int:course_id>')
@login_required
def final_exam(course_id):
    """Display final exam"""
    user_id = session['user_id']
    
    course = db.get_course(course_id)
    if not course or course['user_id'] != user_id:
        flash('Course not found', 'danger')
        return redirect('/dashboard')
    
    # Check if all modules completed
    modules = db.get_course_modules(course_id)
    progress = db.get_user_progress(user_id, course_id)
    
    all_completed = all(p['completed'] for p in progress)
    
    if not all_completed:
        flash('Complete all modules before taking the final exam', 'warning')
        return redirect(f'/course/{course_id}')
    
    # Generate questions
    questions = ai.generate_final_exam_questions(course_id, db)
    
    if not questions:
        flash('No questions available for final exam', 'danger')
        return redirect(f'/course/{course_id}')
    
    return render_template(
        'final.html',
        course_id=course_id,
        course_name=course['course_name'],
        questions=questions,
        total_questions=len(questions)
    )

@app.route('/submit-final-exam/<int:course_id>', methods=['POST'])
@login_required
def submit_final_exam(course_id):
    """Submit final exam"""
    user_id = session['user_id']
    
    try:
        data = request.get_json()
        answers = data.get('answers', {})
        
        # Get questions
        questions = ai.generate_final_exam_questions(course_id, db)
        
        if not questions:
            return jsonify({
                'success': False,
                'message': 'No questions found'
            }), 400
        
        # Check answers
        correct_count = 0
        for subtopic_id, user_answer in answers.items():
            subtopic_id = int(subtopic_id)
            for question in questions:
                if question['id'] == subtopic_id:
                    if user_answer.lower() == question['answer'].lower():
                        correct_count += 1
                    break
        
        # Calculate score
        score = int((correct_count / len(questions)) * 100)
        passed = score >= 60  # 60% is passing score
        
        # Save score
        db.add_final_exam_score(user_id, course_id, score, passed)
        
        if passed:
            # Generate certificate
            course = db.get_course(course_id)
            user = db.get_user(session['username'])
            
            # Add certificate record
            db.add_certificate(user_id, course_id)
            
            return jsonify({
                'success': True,
                'passed': True,
                'score': score,
                'message': f'Congratulations! You passed with {score}%',
                'certificate': True
            })
        else:
            return jsonify({
                'success': True,
                'passed': False,
                'score': score,
                'message': f'You scored {score}%. Pass score is 60%.',
                'certificate': False
            })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error submitting exam: {str(e)}'
        }), 400

# ==================== CERTIFICATE ROUTES ====================

@app.route('/certificate/<int:course_id>')
@login_required
def get_certificate(course_id):
    """Download certificate"""
    user_id = session['user_id']
    username = session['username']
    
    # Verify user has certificate
    cert = db.get_certificate(user_id, course_id)
    if not cert:
        flash('Certificate not found', 'danger')
        return redirect('/dashboard')
    
    course = db.get_course(course_id)
    
    # Generate certificate
    cert_filename = f'certificates/cert_{user_id}_{course_id}.pdf'
    generate_certificate(
        username,
        course['course_name'],
        cert['certificate_date'],
        cert_filename
    )
    
    return send_file(cert_filename, as_attachment=True)

# ==================== API ROUTES ====================

@app.route('/api/progress/<int:course_id>')
@login_required
def api_progress(course_id):
    """Get user progress for course (API)"""
    user_id = session['user_id']
    
    course = db.get_course(course_id)
    if not course or course['user_id'] != user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    progress = db.get_user_progress(user_id, course_id)
    
    return jsonify({
        'progress': progress,
        'total': len(progress),
        'completed': sum(1 for p in progress if p['completed'])
    })

@app.route('/api/module-status/<int:module_id>')
@login_required
def api_module_status(module_id):
    """Get module status (API)"""
    user_id = session['user_id']
    
    module = db.get_module(module_id)
    if not module:
        return jsonify({'error': 'Module not found'}), 404
    
    # Get progress
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM progress WHERE user_id = ? AND module_id = ?",
        (user_id, module_id)
    )
    progress = cursor.fetchone()
    conn.close()
    
    if progress:
        return jsonify({
            'task_completed': progress['task_completed'],
            'quiz_completed': progress['quiz_completed'],
            'completed': progress['completed']
        })
    else:
        return jsonify({
            'task_completed': False,
            'quiz_completed': False,
            'completed': False
        })

# ==================== MODE 2: AI STUDY ASSISTANT ROUTES ====================

@app.route('/study-assistant')
@login_required
def study_assistant():
    """AI Study Assistant dashboard"""
    user_id = session['user_id']
    
    # Get user's study plans
    study_plans = db.get_user_study_plans(user_id)
    
    # Get user's uploaded documents
    documents = db.get_user_documents(user_id)
    
    # Get recent chat history
    chat_history = db.get_chat_history(user_id, limit=10)
    
    return render_template('study_assistant.html',
                         study_plans=study_plans,
                         documents=documents,
                         chat_history=chat_history)

@app.route('/explain-topic', methods=['POST'])
@login_required
def explain_topic():
    """Explain a topic using AI"""
    topic = request.form.get('topic', '').strip()
    
    if not topic:
        flash('Please enter a topic to explain', 'error')
        return redirect('/study-assistant')
    
    try:
        explanation = ai.explain_topic(topic)
        return render_template('topic_explanation.html', 
                             topic=topic, 
                             explanation=explanation)
    except Exception as e:
        flash(f'Error explaining topic: {str(e)}', 'error')
        return redirect('/study-assistant')

@app.route('/ai-chat', methods=['POST'])
@login_required
def ai_chat():
    """AI Chat functionality"""
    user_id = session['user_id']
    message = request.form.get('message', '').strip()
    
    if not message:
        return jsonify({'error': 'Please enter a message'}), 400
    
    try:
        # Get recent context from chat history
        recent_chats = db.get_chat_history(user_id, limit=5)
        context = " ".join([chat['message'] + " " + chat['response'] for chat in recent_chats[-3:]])
        
        response = ai.chat_with_ai(message, context)
        
        # Save to database (no associated course/module in study assistant)
        db.save_chat_message(user_id, message, response, course_id=None, module_id=None)
        
        return jsonify({'response': response})
    except Exception as e:
        return jsonify({'error': f'AI service error: {str(e)}'}), 500

@app.route('/assistant-query', methods=['POST'])
@login_required
def assistant_query():
    """Unified assistant endpoint: chat / explain / study plan"""
    user_id = session['user_id']
    mode = request.form.get('mode', 'chat')
    message = request.form.get('message', '').strip()

    if not message:
        return jsonify({'error': 'Please enter a message'}), 400

    try:
        if mode == 'explain':
            explanation = ai.explain_topic(message)
            return jsonify({'response': explanation.get('explanation', ''), 'details': explanation})

        if mode == 'study':
            study_plan = ai.generate_study_plan(message)
            plan_id = db.save_study_plan(user_id, message, study_plan)
            plan_url = url_for('view_study_plan', plan_id=plan_id)
            return jsonify({'response': 'Study plan created successfully!', 'plan_url': plan_url, 'details': study_plan})

        # Default: chat
        recent_chats = db.get_chat_history(user_id, limit=5)
        context = " ".join([chat['message'] + " " + chat['response'] for chat in recent_chats[-3:]])
        response = ai.chat_with_ai(message, context)
        db.save_chat_message(user_id, message, response, course_id=None, module_id=None)
        return jsonify({'response': response})

    except Exception as e:
        return jsonify({'error': f'AI service error: {str(e)}'}), 500

@app.route('/generate-study-plan', methods=['POST'])
@login_required
def generate_study_plan():
    """Generate a study plan using AI"""
    user_id = session['user_id']
    goal = request.form.get('goal', '').strip()
    
    if not goal:
        flash('Please enter a study goal', 'error')
        return redirect('/study-assistant')
    
    try:
        study_plan = ai.generate_study_plan(goal)
        
        # Save to database
        plan_id = db.save_study_plan(user_id, goal, study_plan)
        
        flash('Study plan generated successfully!', 'success')
        return redirect(f'/study-plan/{plan_id}')
    except Exception as e:
        flash(f'Error generating study plan: {str(e)}', 'error')
        return redirect('/study-assistant')

@app.route('/study-plan/<int:plan_id>')
@login_required
def view_study_plan(plan_id):
    """View a specific study plan"""
    user_id = session['user_id']
    
    plan = db.get_study_plan(plan_id)
    if not plan or plan['user_id'] != user_id:
        flash('Study plan not found', 'error')
        return redirect('/study-assistant')
    
    return render_template('study_plan.html', plan=plan)

@app.route('/upload-document', methods=['POST'])
@login_required
def upload_document():
    """Upload and process a document"""
    user_id = session['user_id']
    
    if 'document' not in request.files:
        flash('No file selected', 'error')
        return redirect('/study-assistant')
    
    file = request.files['document']
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect('/study-assistant')
    
    if file:
        try:
            # Read file content
            content = file.read().decode('utf-8')
            
            # Process with AI
            processed_data = ai.process_document_content(content)
            
            # Save to database
            # Store raw content as `content`, and AI analysis results in `analysis`.
            doc_id = db.save_uploaded_document(
                user_id,
                file.filename,
                file.filename,
                content,
                processed_data
            )

            # If request made via JS (AJAX), return JSON response
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({
                    'success': True,
                    'filename': file.filename,
                    'doc_url': url_for('view_document', doc_id=doc_id),
                    'message': 'Document uploaded and processed successfully!'
                })

            flash('Document uploaded and processed successfully!', 'success')
            return redirect(f'/document/{doc_id}')
        except Exception as e:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({'error': f'Error processing document: {str(e)}'}), 500

            flash(f'Error processing document: {str(e)}', 'error')
            return redirect('/study-assistant')

@app.route('/document/<int:doc_id>')
@login_required
def view_document(doc_id):
    """View processed document"""
    user_id = session['user_id']
    
    document = db.get_document(doc_id)
    if not document or document['user_id'] != user_id:
        flash('Document not found', 'error')
        return redirect('/study-assistant')
    
    return render_template('document_view.html', document=document)

@app.route('/voice-recognition', methods=['GET', 'POST'])
@login_required
def voice_recognition():
    """Voice recognition interface (placeholder)"""
    if request.method == 'POST':
        # Placeholder for voice recognition functionality
        # Would integrate with speech recognition library
        flash('Voice recognition feature coming soon!', 'info')
        return redirect('/study-assistant')
    
    return render_template('voice_recognition.html')

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 errors"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors"""
    return render_template('500.html'), 500

# ==================== CONTEXT PROCESSORS ====================

@app.context_processor
def inject_user():
    """Inject user info into templates"""
    if 'username' in session and 'user_id' in session:
        user = db.get_user_by_id(session['user_id'])
        return {
            'current_user': session['username'],
            'current_points': user['points'] if user else 0,
            'current_badge': user['badge'] if user else 'Bronze'
        }
    return {}

# ==================== MAIN ====================

if __name__ == '__main__':
    # Initialize database
    db.init_db()
    
    # Run Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)
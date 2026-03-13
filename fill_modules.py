import database as db, ai_generator as ai
import json
import random

course_id = 4
course = db.get_course(course_id)
print('course', course)
modules = db.get_course_modules(course_id)
print('before modules count', len(modules))
if not modules:
    modules_data = ai.generate_course(course['course_name'])
    for m in modules_data:
        mid = db.add_module(course_id, m['name'], m['order'])
        print('inserted module', mid, m['name'])
        for s in m['subtopics']:
            quiz_options = s.get('quiz_options')
            if not quiz_options:
                correct = s.get('quiz_answer', '')
                quiz_options = [correct, 'Option A', 'Option B', 'Option C']
                import random
                random.shuffle(quiz_options)
            sid = db.add_subtopic(mid, s['title'], s['content'], s['task'], s['quiz_question'], s['quiz_answer'], json.dumps(quiz_options))
            print('  inserted subtopic', sid, s['title'])
    modules = db.get_course_modules(course_id)
    print('after modules count', len(modules))

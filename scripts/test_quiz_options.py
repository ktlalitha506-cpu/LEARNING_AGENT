import json
import random
import database as db

subtopic_id = 17
subtopic = db.get_subtopic(subtopic_id)
print('Before:', subtopic['quiz_answer'], subtopic['quiz_options'])

quiz_options = []
if subtopic['quiz_options']:
    try:
        quiz_options = json.loads(subtopic['quiz_options']) or []
    except Exception:
        quiz_options = []

correct_answer = (subtopic.get('quiz_answer') or '').strip()
if correct_answer:
    normalized_options = [opt.strip().lower() for opt in quiz_options if isinstance(opt, str)]
    if correct_answer.lower() not in normalized_options:
        quiz_options.append(correct_answer)
        random.shuffle(quiz_options)
        db.update_subtopic_quiz_options(subtopic_id, json.dumps(quiz_options))
        print('Updated options')

subtopic2 = db.get_subtopic(subtopic_id)
print('After:', subtopic2['quiz_answer'], subtopic2['quiz_options'])

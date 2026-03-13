import database as db, ai_generator as ai

user_id = 4
course_name = 'python'
print('Creating course for user', user_id)
course_id = db.add_course(user_id, course_name, 'Learn python')
print('Created course id', course_id)
modules_data = ai.generate_course(course_name)
print('modules_data length', len(modules_data))
for module_data in modules_data:
    mid = db.add_module(course_id, module_data['name'], module_data['order'])
    print('added module', mid, module_data['name'])
    for sub in module_data['subtopics']:
        sid = db.add_subtopic(mid, sub['title'], sub['content'], sub['task'], sub['quiz_question'], sub['quiz_answer'])
        print('added subtopic', sid, sub['title'])

import database as db
import hashlib

# Create or get user 'test'
conn = db.get_connection()
cur = conn.cursor()
cur.execute('SELECT id FROM users WHERE username = ?', ('test',))
row = cur.fetchone()
if row:
    user_id = row['id']
else:
    pw = hashlib.sha256('test'.encode()).hexdigest()
    cur.execute('INSERT INTO users (username, password) VALUES (?, ?)', ('test', pw))
    conn.commit()
    user_id = cur.lastrowid
conn.close()

# Add a course for this user
course_id = db.add_course(user_id, 'test course', 'desc')
print('created course', course_id)

# Use Flask test client to fetch course page
from app import app
client = app.test_client()
client.post('/login', data={'username': 'test', 'password': 'test'})
resp = client.get(f'/course/{course_id}')
print('status', resp.status_code)
print(resp.data.decode('utf-8')[:600])

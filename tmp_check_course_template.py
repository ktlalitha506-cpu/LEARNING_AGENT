import re
path = r'c:\Users\lalit\OneDrive\Desktop\learning_agent\templates\course.html'
text = open(path, 'r', encoding='utf-8').read()
print('{{ count', text.count('{{'), '}} count', text.count('}}'), '{% count', text.count('{%'), '%} count', text.count('%}'))
lines = text.splitlines()
print('line 178:', repr(lines[177]))

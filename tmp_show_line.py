path = r'c:\Users\lalit\OneDrive\Desktop\learning_agent\templates\course.html'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()
line = lines[177].rstrip('\n')
print('line 178 (len', len(line), '):', line)
print('chars:')
for i, ch in enumerate(line, start=1):
    if i in (76, 102):
        print(f'{i}: {repr(ch)}')
print('context around col 70-110:')
print(line[65:115])

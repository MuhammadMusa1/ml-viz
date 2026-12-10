"""Б 12 «Строки»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py."""
PAGE = 'base-str'

# Свои проверки урока (префикс b12_); подписи chk_ / ban_ — в STR страницы
CHECKS = {
    'b12_split': r'\.split\s*\(',
    'b12_replace': r'\.replace\s*\(',
    'b12_case': r'\.(lower|upper)\s*\(',
    'b12_fstr': r'\bf["\'][^"\'\n]*\{',
    'b12_f2': r':\.2f\s*\}',
}

DEMOS = [
    dict(id='s12x', code='''
word = "Душанбе"
n = len(word)
first = word[0]
last = word[-1]
start = word[0:3]
rest = word[3:]
print(n, first, last)
print(start, rest)
'''),
    dict(id='s12y', code='''
phone = " +992 900 12 34 "
phone = phone.strip()
digits = phone.replace(" ", "")
print(digits, len(digits))
print(phone.count(" "), "900" in phone)
city = "Hisor"
print(city.lower(), city.upper())
'''),
    dict(id='s12z', code='''
line = "Хлеб 5 3"
parts = line.split()
name = parts[0]
total = int(parts[1]) * int(parts[2])
print(f"{name}: {total} сомони")
print(f"С каждого из 4: {total / 4:.2f}")
print(" / ".join(parts))
'''),
]

TASKS = [
    # Повторение прошлых уроков трека (сначала — предыдущий)
    dict(id='r12a', type='out', topic='-', recap='base-nested', code='''
count = 0
for i in range(3):
    for j in range(4):
        count = count + 1
print(count)
''', wrong=['7', '4', '16']),
    dict(id='r12b', type='out', topic='-', recap='base-patterns', code='''
best = 0
for t in range(-5, -1):
    if t > best:
        best = t
print(best)
''', wrong=['-2', '-5', '-1']),
    dict(id='r12c', type='errname', topic='-', recap='base-errors', code='''
x = int("2.5")
print(x)
''', wrong=['TypeError', 'SyntaxError', 'NameError']),
    dict(id='s12a', type='out', topic='index', code='''
city = "Худжанд"
print(city[1], city[-2])
''', wrong=['Х н', 'у а', 'Х д']),
    dict(id='s12b', type='out', topic='slice', code='''
word = "программа"
print(word[0:4])
''', wrong=['прогр', 'рогр', 'про']),
    dict(id='s12c', type='out', topic='methods', code='''
s = "  Привет  "
print(len(s), len(s.strip()))
''', wrong=['6 6', '10 10', '8 6']),
    dict(id='s12d', type='out', topic='methods', code='''
text = "мама мыла раму"
print(text.count("ма"), len(text.split()))
''', wrong=['3 3', '2 14', '4 3']),
    dict(id='s12e', type='out', topic='fstr', code='''
price = 7
count = 3
print(f"Итого: {price * count / 2:.2f}")
''', wrong=['Итого: 10.5', 'Итого: {price * count / 2:.2f}', 'Итого: 10']),
    dict(id='s12f', type='out', topic='methods', code='''
name = "Zarina"
print("z" in name, name.lower().count("a"))
''', wrong=['True 2', 'False 1', 'True 1']),
    dict(id='s12g', type='bug', topic='index', code='''
word = "кот"
print(word[0])
print(word[3])
'''),
    dict(id='s12h', type='errname', topic='immutable', code='''
word = "мир"
word[0] = "п"
print(word)
''', wrong=['IndexError', 'NameError', 'SyntaxError']),
    dict(id='s12i', type='parsons', topic='methods', code='''
text = "  Душанбе  "
text = text.strip()
print(text.upper())
print(len(text))
'''),
    dict(id='s12t', type='trace', topic='slice', code='''
s = "  Кот  "
t = s.strip()
n = len(t)
u = t.upper()
end = u[1:]
print(u[0], n, end)
'''),
]

WRITES = [
    dict(id='w12a', level=1, need=['input', 'len', 'print'], starter='word = input()\n',
         runs=[['Душанбе'], ['кот'], ['Python']], solution='''
word = input()
print(word[0], word[-1], len(word))
''', wrong=['''
word = input()
print(word[1], word[-1], len(word))
''', '''
word = input()
print(word[0], word[len(word)], len(word))
''', '''
word = input()
print(word[0], word[-2], len(word))
''']),
    dict(id='w12b', level=1, need=['input', 'b12_case', 'print'], starter='name = input()\n',
         runs=[['aLI'], ['ZARINA'], ['тимур']], solution='''
name = input().strip()
print(name[0].upper() + name[1:].lower())
''', wrong=['''
name = input().strip()
print(name[0].upper() + name[1:])
''', '''
name = input().strip()
print(name.lower())
''', '''
name = input().strip()
print(name[0].upper() + name[2:].lower())
''']),
    dict(id='w12c', level=2, need=['input', 'b12_replace', 'len', 'print'], starter='phone = input()\n',
         runs=[['+992 900-12-34-56'], ['900 12 34 56'], ['+998 90 123-45-67']], solution='''
phone = input()
digits = phone.replace(" ", "").replace("-", "")
print(digits)
print(len(digits), digits[:4] == "+992")
''', wrong=['''
phone = input()
digits = phone.replace(" ", "")
print(digits)
print(len(digits), digits[:4] == "+992")
''', '''
phone = input()
digits = phone.replace(" ", "").replace("-", "")
print(digits)
print(len(phone), digits[:4] == "+992")
''', '''
phone = input()
digits = phone.replace(" ", "").replace("-", "")
print(digits)
print(len(digits), digits[:3] == "+99")
''']),
    dict(id='w12d', level=2, need=['input', 'b12_case', 'print'], starter='word = input()\n',
         runs=[['Шалаш'], ['Тест'], ['кот']], solution='''
word = input().lower()
print(word, word == word[::-1])
''', wrong=['''
word = input()
print(word.lower(), word == word[::-1])
''', '''
word = input().lower()
print(word, word[0] == word[-1])
''', '''
word = input().lower()
print(word, word == word[::1])
''']),
    dict(id='w12e', level=3, need=['input', 'intInput', 'b12_split', 'forIn', 'len', 'print'],
         starter='line = input()\nn = int(input())\n',
         runs=[['мама мыла раму утром', '4'], ['я учу Python каждый день', '3'], ['кот ест', '5']], solution='''
line = input()
n = int(input())
count = 0
for w in line.split():
    if len(w) > n:
        print(w)
        count = count + 1
print("слов:", count)
''', wrong=['''
line = input()
n = int(input())
count = 0
for w in line.split():
    if len(w) >= n:
        print(w)
        count = count + 1
print("слов:", count)
''', '''
line = input()
n = int(input())
count = 0
for w in line:
    if len(w) > n:
        print(w)
        count = count + 1
print("слов:", count)
''', '''
line = input()
n = int(input())
for w in line.split():
    count = 0
    if len(w) > n:
        print(w)
        count = count + 1
print("слов:", count)
''']),
    dict(id='w12f', level=3, need=['intInput', 'b12_split', 'for', 'b12_fstr', 'b12_f2', 'print'],
         starter='n = int(input())\ntotal = 0\n',
         runs=[['2', 'хлеб 4.5 2', 'молоко 12 1'], ['1', 'сыр 33.333 3'], ['3', 'чай 7.25 2', 'сахар 10 0', 'мёд 55.5 1']], solution='''
n = int(input())
total = 0
for i in range(n):
    parts = input().split()
    cost = float(parts[1]) * int(parts[2])
    total = total + cost
    print(f"{parts[0]}: {cost:.2f}")
print(f"Итого: {total:.2f}")
''', wrong=['''
n = int(input())
total = 0
for i in range(n):
    parts = input().split()
    cost = float(parts[1]) * int(parts[2])
    total = total + cost
    print(f"{parts[0]}: {cost}")
print(f"Итого: {total:.2f}")
''', '''
n = int(input())
total = 0
for i in range(n):
    parts = input().split()
    cost = int(parts[1]) * int(parts[2])
    total = total + cost
    print(f"{parts[0]}: {cost:.2f}")
print(f"Итого: {total:.2f}")
''', '''
n = int(input())
for i in range(n):
    total = 0
    parts = input().split()
    cost = float(parts[1]) * int(parts[2])
    total = total + cost
    print(f"{parts[0]}: {cost:.2f}")
print(f"Итого: {total:.2f}")
''']),
]

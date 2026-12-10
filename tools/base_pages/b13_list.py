"""Б 13 «Списки глубже»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py."""
PAGE = 'base-list'

# Свои проверки урока (префикс b13_); подписи chk_ / ban_ — в STR страницы
CHECKS = {
    'b13_split': r'\.split\s*\(',
    'b13_sortAny': r'\.sort\s*\(|\bsorted\s*\(',
    'b13_printSort': r'print\s*\([^\n]*\.sort\s*\(',          # .sort() возвращает None
    'b13_remove': r'\.remove\s*\(',
    'b13_copy': r'\.copy\s*\(|\bsorted\s*\(|\[\s*:\s*\]',     # копия: .copy(), sorted(...) или срез [:]
    'b13_pop': r'\.pop\s*\(',
}

DEMOS = [
    dict(id='l13x', code='''
cart = ["хлеб", "молоко"]
cart.append("сыр")
cart.insert(0, "чай")
cart.remove("молоко")
last = cart.pop()
print(cart, last)
print(len(cart), "чай" in cart)
'''),
    dict(id='l13y', code='''
prices = [30, 5, 12]
new = sorted(prices)
print(prices, new)
res = prices.sort()
print(prices, res)
'''),
    dict(id='l13z', code='''
a = [1, 2, 3]
b = a
c = a.copy()
a.append(4)
print(b)
print(c)
'''),
]

TASKS = [
    # Повторение прошлых уроков трека (сначала — предыдущий)
    dict(id='r13a', type='out', topic='-', recap='base-str', code='''
s = "Душанбе"
print(s[0], s[-1], len(s))
''', wrong=['Д б 7', 'Д е 6', 'у е 7']),
    dict(id='r13b', type='out', topic='-', recap='base-while', code='''
n = 0
total = 0
while n < 5:
    n = n + 1
    if n == 3:
        continue
    total = total + n
print(total)
''', wrong=['15', '10', '9']),
    dict(id='r13c', type='out', topic='-', recap='base-if', code='''
score = 85
if score >= 90:
    print("5")
elif score >= 75:
    print("4")
elif score >= 60:
    print("3")
''', wrong=['5', '4\n3', '3']),
    dict(id='l13a', type='out', topic='slice', code='''
nums = [10, 20, 30, 40, 50]
print(nums[1:3], nums[-2:])
''', wrong=['[20, 30, 40] [40, 50]', '[10, 20, 30] [50]', '[20, 30] [40]']),
    dict(id='l13b', type='out', topic='sort', code='''
nums = [3, 1, 2]
print(nums.sort())
''', wrong=['[1, 2, 3]', '[3, 1, 2]', '[3, 2, 1]']),
    dict(id='l13c', type='out', topic='copy', code='''
a = [1, 2]
b = a
b.append(3)
print(a)
''', wrong=['[1, 2]', '[3]', '[1, 2] [1, 2, 3]']),
    dict(id='l13d', type='out', topic='change', code='''
marks = [5, 3, 5, 4]
marks.remove(5)
print(marks)
''', wrong=['[3, 4]', '[5, 3, 4]', '[5, 3, 5]']),
    dict(id='l13e', type='out', topic='change', code='''
queue = ["Али", "Зарина", "Тимур"]
first = queue.pop(0)
print(first, len(queue))
''', wrong=['Тимур 2', 'Али 3', 'Тимур 3']),
    dict(id='l13f', type='out', topic='search', code='''
days = ["пн", "вт", "ср", "вт"]
print(days.index("вт"), days.count("вт"), "пт" in days)
''', wrong=['3 2 False', '2 2 False', '1 1 False']),
    dict(id='l13g', type='bug', topic='change', code='''
nums = [4, 8, 15]
total = nums[0] + nums[1] + nums[2]
nums.remove(16)
print(total)
'''),
    dict(id='l13h', type='errname', topic='slice', code='''
marks = [5, 4, 3]
print(marks[len(marks)])
''', wrong=['ValueError', 'KeyError', 'TypeError']),
    dict(id='l13i', type='parsons', topic='sort', code='''
prices = [40, 15, 25]
prices.append(10)
prices.sort()
print(prices[0], prices[-1])
'''),
    dict(id='l13t', type='trace', topic='copy', code='''
a = [5, 2]
b = a
a.append(7)
c = a.copy()
c.pop(0)
print(len(a), len(c))
'''),
]

WRITES = [
    dict(id='w13a', level=1, need=['input', 'b13_split', 'len', 'print'], starter='nums = input().split()\n',
         runs=[['4 8 15 16'], ['7'], ['10 20']], solution='''
nums = input().split()
print(len(nums), nums[0], nums[-1])
''', wrong=['''
nums = input().split()
print(len(nums), nums[1], nums[-1])
''', '''
nums = input().split()
print(len(nums), nums[0], nums[len(nums)])
''', '''
nums = input()
print(len(nums), nums[0], nums[-1])
''']),
    dict(id='w13b', level=1, need=['input', 'b13_split', 'append', 'b13_sortAny', 'print'], ban=['b13_printSort'],
         starter='marks = []\nfor x in input().split():\n    marks.append(int(x))\n',
         runs=[['5 3 4', '2'], ['4 4', '5'], ['10 9 2', '3']], solution='''
marks = []
for x in input().split():
    marks.append(int(x))
marks.append(int(input()))
marks.sort()
print(marks)
''', wrong=['''
marks = input().split()
marks.append(input())
marks.sort()
print(marks)
''', '''
marks = []
for x in input().split():
    marks.append(int(x))
new = int(input())
marks.sort()
print(marks)
''', '''
marks = []
for x in input().split():
    marks.append(int(x))
marks.append(int(input()))
print(marks)
''']),
    dict(id='w13c', level=2, need=['input', 'b13_split', 'b13_remove', 'print'], starter='items = input().split()\nx = input()\n',
         runs=[['хлеб сыр хлеб чай', 'хлеб'], ['чай', 'кофе'], ['мёд мёд мёд', 'мёд']], solution='''
items = input().split()
x = input()
while x in items:
    items.remove(x)
print(items)
''', wrong=['''
items = input().split()
x = input()
if x in items:
    items.remove(x)
print(items)
''', '''
items = input().split()
x = input()
items.remove(x)
print(items)
''', '''
items = input().split()
x = input()
for w in items:
    if w == x:
        items.remove(w)
print(items)
''']),
    dict(id='w13d', level=2, need=['input', 'b13_split', 'append', 'b13_copy', 'print'],
         starter='prices = []\nfor x in input().split():\n    prices.append(int(x))\n',
         runs=[['50 20 80 10 30'], ['5 4'], ['100 9 12 7']], solution='''
prices = []
for x in input().split():
    prices.append(int(x))
cheap = prices.copy()
cheap.sort()
print(prices)
print(cheap[:3])
''', wrong=['''
prices = []
for x in input().split():
    prices.append(int(x))
cheap = prices
cheap.sort()
print(prices)
print(cheap[:3])
''', '''
prices = []
for x in input().split():
    prices.append(int(x))
cheap = prices.copy()
cheap.sort()
print(prices)
print(cheap[:2])
''', '''
prices = input().split()
cheap = prices.copy()
cheap.sort()
print(prices)
print(cheap[:3])
''']),
    dict(id='w13e', level=3, need=['input', 'intInput', 'b13_split', 'b13_pop', 'append', 'for', 'print'],
         starter='items = input().split()\nk = int(input())\n',
         runs=[['1 2 3 4 5', '2'], ['а б в', '4'], ['x y', '0']], solution='''
items = input().split()
k = int(input())
for i in range(k):
    first = items.pop(0)
    items.append(first)
print(" ".join(items))
''', wrong=['''
items = input().split()
k = int(input())
print(" ".join(items[k:] + items[:k]))
''', '''
items = input().split()
k = int(input())
for i in range(k):
    last = items.pop()
    items.insert(0, last)
print(" ".join(items))
''', '''
items = input().split()
k = int(input())
for i in range(k - 1):
    first = items.pop(0)
    items.append(first)
print(" ".join(items))
''']),
    dict(id='w13f', level=3, need=['input', 'b13_split', 'append', 'print'],
         starter='nums = []\nfor x in input().split():\n    nums.append(int(x))\n',
         runs=[['5 9 3 9 7'], ['4 4 1'], ['10 2'], ['-3 -1 -2']], solution='''
nums = []
for x in input().split():
    nums.append(int(x))
nums.sort()
top = nums[-1]
second = nums[0]
for x in nums:
    if x < top:
        second = x
print(second)
''', wrong=['''
nums = []
for x in input().split():
    nums.append(int(x))
nums.sort()
print(nums[-2])
''', '''
nums = input().split()
nums.sort()
top = nums[-1]
second = nums[0]
for x in nums:
    if x < top:
        second = x
print(second)
''', '''
nums = []
for x in input().split():
    nums.append(int(x))
nums.sort()
print(nums[1])
''']),
]

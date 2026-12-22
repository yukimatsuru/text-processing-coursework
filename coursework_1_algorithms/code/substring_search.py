import random
import time
import os

random.seed(1)  # чтобы случайные тексты были одинаковые при каждом запуске

SIZE = 28000        # длина каждого текста
LENS = [5, 10, 20]  # длины образцов
REPEAT = 3          # сколько раз повторяем замер

# Алгоритмы
# Каждый возвращает: список позиций, где нашёл образец, и число сравнений

# АЛГОРИТМ КНУТА-МОРРИСА-ПРАТТА
def kmp(pat, text):
    m = len(pat)
    cnt = 0
    # таблица префикс-функции для образца
    pref = [0] * m
    k = 0
    for i in range(1, m):
        while k > 0 and pat[i] != pat[k]:
            cnt += 1
            k = pref[k - 1]
        cnt += 1
        if pat[i] == pat[k]:
            k += 1
        pref[i] = k
    # поиск (один проход по тексту)
    res = []
    k = 0
    for i in range(len(text)):
        while k > 0 and text[i] != pat[k]:
            cnt += 1
            k = pref[k - 1]
        cnt += 1
        if text[i] == pat[k]:
            k += 1
        if k == m:
            res.append(i - m + 1)
            k = pref[k - 1]
    return res, cnt


def bm(pat, text):
    # Бойер-Мур в варианте Хорспула
    m = len(pat)
    n = len(text)
    cnt = 0
    # таблица сдвигов
    shift = {}
    for i in range(m - 1):
        shift[pat[i]] = m - 1 - i
    res = []
    j = 0
    while j <= n - m:
        i = m - 1
        while i >= 0:
            cnt += 1
            if pat[i] != text[j + i]:
                break
            i -= 1
        if i < 0:
            res.append(j)
        j += shift.get(text[j + m - 1], m)
    return res, cnt


def rk(pat, text):
    m = len(pat)
    n = len(text)
    cnt = 0
    base = 257
    mod = 1000000007
    pw = pow(base, m - 1, mod)
    # хеш образца и первого окна текста
    hp = 0
    ht = 0
    for i in range(m):
        hp = (hp * base + ord(pat[i])) % mod
        ht = (ht * base + ord(text[i])) % mod
    res = []
    for j in range(n - m + 1):
        cnt += 1
        if hp == ht:
            # хеши равны, проверяем по буквам
            ok = True
            for i in range(m):
                cnt += 1
                if pat[i] != text[j + i]:
                    ok = False
                    break
            if ok:
                res.append(j)
        # хеш следующего окна
        if j < n - m:
            ht = ((ht - ord(text[j]) * pw) * base + ord(text[j + m])) % mod
    return res, cnt


# Тексты
def get_ru():
    path = os.path.join(os.path.dirname(__file__), "rus.txt")
    with open(path, encoding="utf-8") as f:
        s = f.read()
    return s.replace("\n", " ")[:SIZE]


def get_dna():
    return "".join(random.choice("ACGT") for _ in range(SIZE))


def get_log():
    levels = ["INFO", "INFO", "INFO", "WARNING", "ERROR", "DEBUG"]
    msgs = ["user login ok", "connection failed", "file saved",
            "timeout while reading", "request received",
            "cache cleared", "disk space low", "session closed"]
    s = ""
    sec = 0
    while len(s) < SIZE:
        sec += random.randint(1, 5)
        t = "2026-12-04 %02d:%02d:%02d" % (sec // 3600 % 24,
                                           sec // 60 % 60, sec % 60)
        s += t + " " + random.choice(levels) + " " + random.choice(msgs) + "\n"
    return s[:SIZE]


# Замер и вывод
def measure(func, pat, text):
    times = []
    for _ in range(REPEAT):
        start = time.perf_counter()
        res, cnt = func(pat, text)
        times.append(time.perf_counter() - start)
    return min(times) * 1000, cnt, res  # время в миллисекундах


texts = [("Русский текст", get_ru()), ("ДНК", get_dna()), ("Логи", get_log())]
algs = [("КМП", kmp), ("Бойер-Мур", bm), ("Рабин-Карп", rk)]

print("Время в миллисекундах (лучшее из %d запусков)\n" % REPEAT)
for name, text in texts:
    print("=== %s (длина %d) ===" % (name, len(text)))
    print("%-8s %-12s %10s %14s %10s" %
          ("Образец", "Алгоритм", "Время, мс", "Сравнений", "Найдено"))
    for L in LENS:
        # образец вырезаем из самого текста, чтобы он там точно был
        s = random.randint(0, len(text) - L - 1)
        pat = text[s:s + L]
        for aname, func in algs:
            t, cnt, res = measure(func, pat, text)
            print("%-8d %-12s %10.2f %14d %10d" % (L, aname, t, cnt, len(res)))
    print()

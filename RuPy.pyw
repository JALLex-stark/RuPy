import ast
import io
import os
import re
import sys
import tempfile
import threading
import tkinter as tk
import tokenize
from tkinter import filedialog, messagebox, ttk

def _resource_path(filename: str) -> str:
    """Корректный путь к ресурсам и при запуске .pyw, и внутри PyInstaller --onefile."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, filename)

AUTOSAVE_PATH = os.path.join(tempfile.gettempdir(), "rupy_1_1_autosave.rupy")

APP_TITLE = "RuPy 1.1 — учебная среда и песочница"

DEFAULT_THEME = {
    # Graphite base inspired by VS Code, softer Apple-like surfaces,
    # and restrained Python blue/yellow accents.
    "bg": "#171B24",
    "mantle": "#11151D",
    "crust": "#0D1118",
    "surface0": "#202633",
    "surface1": "#293241",
    "surface2": "#354154",
    "overlay": "#748197",
    "panel": "#1C2330",
    "text": "#E6EAF0",
    "subtext": "#B5BFCE",
    "muted": "#7F8A9D",
    "accent": "#3776AB",
    "green": "#7CCBA2",
    "yellow": "#FFD166",
    "red": "#F07178",
    "mauve": "#C792EA",
    "blue": "#82AAFF",
    "sky": "#89DDFF",
    "border": "#293241",
    "keyword": "#C792EA",
    "builtin": "#82AAFF",
    "string": "#ECC48D",
    "comment": "#789B83",
    "error": "#F07178",
}

KEYWORDS = {
    "если": "if", "иначе_если": "elif", "иначе": "else",
    "повторять": "for", "пока": "while",
    "остановить": "break", "пропустить_шаг": "continue",
    "команда": "def", "вернуть": "return", "пропуск": "pass",
    "проверить": "try", "при_ошибке": "except", "напоследок": "finally",
    "подключить": "import", "из": "from", "как": "as",
    "и": "and", "или": "or", "не": "not", "в": "in", "тот_же": "is",
    "да": "True", "нет": "False", "пусто": "None",
    "класс": "class", "сам": "self", "удалить_переменную": "del",
    "подождать": "await", "фоновый": "async", "выдать": "yield",
    "общий": "global", "убедиться": "assert", "вызвать_ошибку": "raise",
    "контекст": "with", "короткая_команда": "lambda",
}

MODULES = {
    "случайность": "random", "окно": "tkinter",
    "сообщения_окна": "tkinter.messagebox",
    "выбор_файла": "tkinter.filedialog",
    "игры": "pygame", "аркада": "arcade", "рисование": "turtle",
    "картинки": "PIL", "математика": "math", "статистика": "statistics",
    "время": "time", "дата": "datetime", "данные_json": "json",
    "таблицы": "csv", "поиск_по_шаблону": "re", "шифр_хэш": "hashlib",
    "копирование": "copy", "файлы_система": "os", "система": "sys",
    "пути": "pathlib", "сеть": "socket", "запросы_сети": "requests",
    "сайт_простой": "flask", "сайт_быстрый": "fastapi",
    "база_данных": "sqlite3", "разбор_страниц": "bs4",
    "числовые_массивы": "numpy", "графики": "matplotlib.pyplot",
}

BUILTINS = {
    "напечатать": "print", "вывести": "print", "спросить": "input",
    "целое_число": "int", "дробное_число": "float", "текст": "str",
    "логическое": "bool", "список": "list", "словарь": "dict",
    "множество": "set", "связка": "tuple", "размер": "len",
    "сумма": "sum", "наименьшее": "min", "наибольшее": "max",
    "без_знака": "abs", "округлить": "round", "степень": "pow",
    "ряд_чисел": "range", "сортировка": "sorted",
    "в_обратном_порядке": "reversed", "с_номерами": "enumerate",
    "тип_объекта": "type", "открыть_файл": "open",
    "ключи": "keys", "значения": "values", "пары": "items",
    "хотя_бы_одно": "any", "все_истина": "all",
    "соединить_попарно": "zip", "применить_ко_всем": "map",
    "отфильтровать": "filter", "проверка_типа": "isinstance",
    "список_свойств": "dir",
}

METHODS = {
    "добавить": "append", "убрать": "remove", "вставить": "insert",
    "достать": "pop", "очистить": "clear", "разделить": "split",
    "объединить": "join", "заглавными": "upper", "строчными": "lower",
    "заменить": "replace", "найти": "find", "подсчитать": "count",
    "убрать_края": "strip", "убрать_слева": "lstrip",
    "убрать_справа": "rstrip", "начинается_с": "startswith",
    "заканчивается_на": "endswith", "разбить_по_строкам": "splitlines",
    "с_заглавной": "capitalize", "каждое_слово_с_заглавной": "title",
    "выровнять_по_центру": "center", "дополнить_нулями": "zfill",
    "только_буквы": "isalpha", "только_цифры": "isdigit",
    "буквы_и_цифры": "isalnum", "найти_место": "index",
    "добавить_список": "extend", "скопировать": "copy",
    "перевернуть": "reverse", "упорядочить": "sort",
    "получить": "get", "обновить": "update",
    "значение_по_умолчанию": "setdefault",
    "общее": "intersection", "объединить_набор": "union",
    "отличие": "difference", "прочитать": "read",
    "прочитать_строку": "readline", "прочитать_строки": "readlines",
    "записать": "write", "записать_строки": "writelines",
    "сохранить_буфер": "flush", "закрыть": "close",
}

COLORS = {
    "красный": "#ff595e", "оранжевый": "#ff924c",
    "жёлтый": "#ffe66d", "желтый": "#ffe66d",
    "зелёный": "#52b788", "зеленый": "#52b788",
    "голубой": "#4cc9f0", "синий": "#3a86ff",
    "фиолетовый": "#9b5de5", "розовый": "#ff70a6",
    "белый": "#ffffff", "чёрный": "#000000", "черный": "#000000",
    "серый": "#8d99ae", "золотой": "#ffd166",
}

ROBOT_ALIASES = {
    "вправо": "robot_right", "влево": "robot_left",
    "вверх": "robot_up", "вниз": "robot_down",
    "закрасить": "robot_paint",
    "стена_справа": "robot_wall_right",
    "стена_слева": "robot_wall_left",
    "стена_сверху": "robot_wall_up",
    "стена_снизу": "robot_wall_down",
}

SNIPPETS = {
    "если": "если условие:\n    ",
    "пока": "пока условие:\n    ",
    "повторять": "повторять i в ряд_чисел(5):\n    ",
    "команда": "команда имя():\n    вернуть пусто\n",
}

ALL_RU_WORDS = sorted(
    set(KEYWORDS) | set(MODULES) | set(BUILTINS) | set(METHODS)
    | set(COLORS) | set(ROBOT_ALIASES),
    key=len, reverse=True,
)
WORD_MAPPING = {**KEYWORDS, **MODULES, **BUILTINS, **METHODS, **ROBOT_ALIASES}

GLOBAL_INFLECTION_RULES = [
    (r"^случайн(?:ость|ости|остью|остей|остям|ый|ая|ое|ые|ого|ому|ым|ом|ой|ую|ых|ыми|о)$", "random"),
    (r"^рандом(?:н(?:ый|ая|ое|ые|ого|ому|ым|ом|ой|ую|ых|ыми|о)|ость|ости)?$", "random"),
    (r"^(?:напечата|вывед|вывод|покаж|показ|напис)(?:ть|л|ла|ло|ли|ю|ешь|ет|ем|ете|ут|ят|и|ите|ай|айте|у|ение|а)?$", "print"),
    (r"^напечатай(?:те)?$", "print"),
    (r"^выведи(?:те)?$", "print"),
    (r"^покажи(?:те)?$", "print"),
    (r"^напиши(?:те)?$", "print"),
    (r"^(?:спрос|спрашива|ввест|введ|ввод)(?:ить|ил|ила|ило|или|и|ите|ю|ешь|ет|ут|ят|а|у|ом|е)?$", "input"),
    (r"^(?:цел(?:ое|ого|ому|ым|ом|ые|ых|ая|ую)|числ(?:о|а|у|ом|е|ами|ам|ах|овой)?)$", "int"),
    (r"^(?:дроб(?:ь|и|ью|ей|ное|ного|ному|ным|ном|ные)?|вещественн(?:ое|ого|ый)?)$", "float"),
    (r"^(?:текст|строк)(?:а|у|ой|е|и|ам|ах|ов|ями)?$", "str"),
    (r"^(?:размер|длин)(?:а|у|ой|е|и|ам|ах|ов)?$", "len"),
    (r"^сумм(?:а|ы|е|у|ой|ам|ах)?$", "sum"),
    (r"^округл(?:ить|ение|яй|яйте|ил|ила|ило|или)?$", "round"),
    (r"^(?:модул|без_знак)(?:ь|я|ю|ем|а|ое|ого)?$", "abs"),
    (r"^файл(?:а|у|ом|е|ы|ов|ам|ах)?$", "open"),
    (r"^ряд_чисел$", "range"),
    (r"^(?:случайн(?:ое|ое_число|ый_число|ая_дробь)|рандом(?:_?число)?)$", "randint"),
    (r"^(?:выбр(?:ать|ал|ала|ало|али|ав)|выбер(?:и|ите|ет|ут))$", "choice"),
    (r"^(?:перемеш(?:ать|ал|ала|ало|али|ай|айте|ав))$", "shuffle"),
    (r"^(?:подожд(?:ать|ал|ала|ало|али|и|ите)|пауз(?:а|у|ы)|жд(?:и|ите|ать))$", "sleep"),
    (r"^(?:добав(?:ить|ил|ила|ило|или|ляй|ляйте|лять|лял|ляла|ляли))$", "append"),
    (r"^(?:убр(?:ать|ал|ала|ало|али|и|ите)|убира(?:ть|л|ла|ло|ли))$", "remove"),
    (r"^(?:встав(?:ить|ил|ила|ило|или|ляй|ляйте|лять))$", "insert"),
    (r"^(?:доста(?:ть|л|ла|ло|ли|нь|ньте)|достава(?:ть|л|ла|ло|ли))$", "pop"),
    (r"^(?:очист(?:ить|ил|ила|ило|или|и|ите)|чист(?:ить|ил|ила|ило|или))$", "clear"),
    (r"^(?:раздел(?:ить|ил|ила|ило|или|яй|яйте|ять))$", "split"),
    (r"^(?:объедин(?:ить|ил|ила|ило|или|яй|яйте|ять))$", "join"),
    (r"^(?:замен(?:ить|ил|ила|ило|или|яй|яйте|ять)|мен(?:ять|ял|яла|яло|яли|яй))$", "replace"),
    (r"^(?:убр(?:ать|и)_края|очист(?:ить|и)_края|без_пробелов)$", "strip"),
    (r"^(?:только_цифр(?:ы|ые)?|цифр(?:ы|ые)?|это_число)$", "isdigit"),
    (r"^вправ(?:о|ую|ое|ый)?$", "robot_right"),
    (r"^влев(?:о|ую|ое|ый)?$", "robot_left"),
    (r"^вверх(?:у|ом)?$", "robot_up"),
    (r"^вниз(?:у|ом)?$", "robot_down"),
    (r"^закрас(?:ить|ил|ила|ило|или|ь|ьте)$", "robot_paint"),
]

MODULE_ATTR_INFLECTION_RULES = [
    (r"^(?:случайн(?:ое|ое_число|ый_число|ые_числа)?|рандом(?:_?число)?)$", "randint"),
    (r"^случайн(?:ая|ой)_дроб(?:ь|и)?$", "uniform"),
    (r"^(?:случайн(?:ый|ого)_выбор|выбр(?:ать|ал|ала|ало|али)|выбер(?:и|ите))$", "choice"),
    (r"^(?:перемеш(?:ать|ал|ала|ало|али|ай|айте))$", "shuffle"),
    (r"^(?:вероятност(?:ь|и)|шанс)$", "random"),
    (r"^квадратн(?:ый|ого)_корен(?:ь|я)$", "sqrt"),
    (r"^(?:подожд(?:ать|и|ите)|пауз(?:а|у)|жд(?:и|ите))$", "sleep"),
    (r"^текущ(?:ее|его)_врем(?:я|ени)$", "time"),
]

ROBOT_LEVELS = [
    {"title": "01 · Первый маршрут", "hint": "Доведи робота до портала. Управление: стрелки или WASD. Можно также нажимать кнопки ниже.", "grid": ["S.....", ".###..", "...#..", "...#G.", "......"]},
    {"title": "02 · Энергия", "hint": "Собери все энергетические сферы (●), затем доберись до портала.", "grid": ["S.*..G", ".##...", "...#*.", ".*....", "......"]},
    {"title": "03 · Мастерская", "hint": "Закрась все светлые клетки (+), нажимая Space или кнопку «Закрасить», и дойди до портала.", "grid": ["S+....", ".##.+.", "...#..", ".+....", ".....G"]},
    {"title": "04 · Смешанный маршрут", "hint": "Собери сферы, закрась отмеченные клетки и найди выход.", "grid": ["S.*..G", ".#..+.", ".*.#..", ".+....", "......"]},
]

TASKS = [
    {"title": "01 · Первое сообщение", "desc": 'Выведи на экран фразу «Привет, RuPy!»', "starter": 'напечатать("Привет, RuPy!")\\n', "expected": "Привет, RuPy!"},
    {"title": "02 · Арифметика", "desc": "Найди результат выражения 12 × 3 − 5.", "starter": "напечатать(12 * 3 - 5)\\n", "expected": "31"},
    {"title": "03 · Переменные", "desc": "Создай переменную имя и выведи приветствие с её значением.", "starter": 'имя = "Мир"\\nнапечатать("Привет, " + имя)\\n', "expected": "Привет, Мир"},
    {"title": "04 · Цикл", "desc": "Используй цикл, чтобы вывести числа от 1 до 4.", "starter": "повторять i в ряд_чисел(1, 5):\\n    напечатать(i)\\n", "expected": "1\\n2\\n3\\n4"},
    {"title": "05 · Условие", "desc": "Проверь, больше ли 10 число 15, и выведи «Да».", "starter": 'если 15 > 10:\\n    напечатать("Да")\\nиначе:\\n    напечатать("Нет")\\n', "expected": "Да"},
]

STARTER_GAME = (
    'подключить случайность\n\n'
    'загаданное = случайность.случайное_число(1, 100)\n'
    'попыток = 0\n'
    'макс_попыток = 7\n'
    'угадал = нет\n\n'
    'напечатать("=== УГАДАЙ ЧИСЛО (RuPy) ===")\n'
    'напечатать("Я загадал число от 1 до 100. У тебя 7 попыток.")\n\n'
    'пока попыток < макс_попыток и не угадал:\n'
    '    ответ = спросить("Твоё число: ")\n'
    '    ответ = ответ.убрать_края()\n\n'
    '    если не ответ.только_цифры():\n'
    '        напечатать("Введи целое число от 1 до 100 — попытка не сгорела.")\n'
    '        пропустить_шаг\n\n'
    '    попыток = попыток + 1\n'
    '    число = целое_число(ответ)\n\n'
    '    если число < загаданное:\n'
    '        напечатать("Больше! Осталось попыток: " + текст(макс_попыток - попыток))\n'
    '    иначе_если число > загаданное:\n'
    '        напечатать("Меньше! Осталось попыток: " + текст(макс_попыток - попыток))\n'
    '    иначе:\n'
    '        напечатать("Красава, угадал за " + текст(попыток) + " попыток!")\n'
    '        угадал = да\n\n'
    'если не угадал:\n'
    '    напечатать("Не повезло, я загадал: " + текст(загаданное))\n'
)

AUTOCOMPLETE_WORDS = sorted(
    set(ALL_RU_WORDS) | set(SNIPPETS) | {
        "случайное_число", "случайная_дробь", "случайный_выбор",
        "перемешать", "подождать_секунд", "текущее_время",
    }
)

AUTO_PAIRS = {"(": ")", "[": "]", "{": "}", '"': '"', "'": "'"}
CLOSING_PAIRS = set(AUTO_PAIRS.values())


def _collapse_phrases(code: str) -> str:
    phrases = (
        (r"(?m)^([ \t]*)иначе\s+если(?=\s|:)", r"\1elif"),
        (r"(?m)^([ \t]*)на\s+последок(?=\s*:)", r"\1finally"),
        (r"(?m)^([ \t]*)в\s+конце(?=\s*:)", r"\1finally"),
    )
    out = code
    for pattern, repl in phrases:
        out = re.sub(pattern, repl, out)
    return out


def _normalize_ru_word(word: str) -> str:
    w = word.lower().replace("ё", "е")
    w = re.sub(
        r"(?:остями|остях|остям|остей|остью|ости|ость|"
        r"ыми|ых|ого|ому|ым|ом|ой|ую|ые|ая|ое|ый|"
        r"ями|ях|ям|ей|ов|ами|ах|ам|ью|ие|ий|ия|ию|"
        r"ать|ять|ить|еть|уть|ти|ть|лся|лась|лось|лись|"
        r"ешь|ет|ем|ете|ут|ют|ат|ят|ал|ала|ало|али|ите|йте|ай|и)$",
        "",
        w,
    )
    return w or word.lower().replace("ё", "е")


def _match_rules(word: str, rules: list[tuple[str, str]]) -> str | None:
    norm = word.lower().replace("ё", "е")
    for pattern, py_name in rules:
        if re.fullmatch(pattern, norm):
            return py_name
    return None


def _translate_name_token(name: str, prev_was_dot: bool) -> str:
    low = name.lower()
    if prev_was_dot:
        matched = _match_rules(low, MODULE_ATTR_INFLECTION_RULES)
        if matched:
            return matched
        if low in METHODS:
            return METHODS[low]
        matched_global = _match_rules(low, GLOBAL_INFLECTION_RULES)
        if matched_global:
            return matched_global
        norm = _normalize_ru_word(low)
        for k, v in METHODS.items():
            if _normalize_ru_word(k) == norm:
                return v
        return name

    if name in WORD_MAPPING:
        return WORD_MAPPING[name]
    if low in WORD_MAPPING:
        return WORD_MAPPING[low]
    if low in COLORS:
        return repr(COLORS[low])
    matched = _match_rules(low, GLOBAL_INFLECTION_RULES)
    if matched:
        return matched

    norm = _normalize_ru_word(low)
    for k, v in WORD_MAPPING.items():
        if _normalize_ru_word(k) == norm:
            return v
    for k, v in COLORS.items():
        if _normalize_ru_word(k) == norm:
            return repr(v)
    return name


def _fallback_replace_outside_quotes(code: str) -> str:
    lines = []
    for line in code.splitlines(keepends=True):
        if "#" in line:
            code_part, comment_part = line.split("#", 1)
            comment_part = "#" + comment_part
        else:
            code_part, comment_part = line, ""
        parts = re.split(r'(""".*?"""|\'\'\'|".*?"|\'\'\'|\'[^\']*\')', code_part)
        for i, part in enumerate(parts):
            if i % 2 == 0:
                part = re.sub(
                    r"(?<!\w)([А-Яа-яЁё_]\w*)(?!\w)",
                    lambda m: _translate_name_token(m.group(1), False),
                    part,
                )
                parts[i] = part
        lines.append("".join(parts) + comment_part)
    return "".join(lines)


def translate_rupy_to_python(code: str) -> str:
    prepared = _collapse_phrases(code)
    source = prepared if prepared.endswith("\n") else prepared + "\n"
    placeholders = {}
    tokens = []
    prev_was_dot = False
    try:
        for tok in tokenize.generate_tokens(io.StringIO(source).readline):
            tok_type, tok_string, start, end, line = tok
            if tok_type == tokenize.NAME:
                translated_name = _translate_name_token(tok_string, prev_was_dot)
                if translated_name != tok_string:
                    ph = f"__RUPY_TOK_{len(placeholders)}__"
                    placeholders[ph] = translated_name
                    tok_string = ph
                prev_was_dot = False
            elif tok_type == tokenize.OP and tok_string == ".":
                prev_was_dot = True
            elif tok_type not in (tokenize.NL, tokenize.COMMENT):
                prev_was_dot = False
            tokens.append((tok_type, tok_string, start, end, line))
        translated = tokenize.untokenize(tokens)
    except (tokenize.TokenError, IndentationError):
        return _fallback_replace_outside_quotes(prepared)

    for ph, py_val in placeholders.items():
        translated = translated.replace(ph, py_val)
    if not code.endswith("\n") and translated.endswith("\n"):
        translated = translated[:-1]
    return translated


def friendly_error_hint(exc: BaseException) -> str:
    hints = {
        SyntaxError: "Проверь двоеточия (:), кавычки и скобки.",
        IndentationError: "Проверь отступы после «если», «повторять» или «команда».",
        NameError: "Переменная или команда ещё не создана либо написана с опечаткой.",
        TypeError: "Не совпадают типы данных (например, текст и число).",
        ZeroDivisionError: "Делить на ноль нельзя.",
        InterruptedError: "Выполнение остановлено кнопкой «Стоп».",
    }
    for cls, msg in hints.items():
        if isinstance(exc, cls):
            return f"Подсказка: {msg}"
    return "Подсказка: сверься с панелью «Перевод в Python»."


class RobotWorld:
    def __init__(self, level_idx: int = 0):
        self.load_level(level_idx)

    def load_level(self, level_idx: int):
        self.level_idx = level_idx % len(ROBOT_LEVELS)
        lvl = ROBOT_LEVELS[self.level_idx]
        self.rows = [list(r) for r in lvl["grid"]]
        self.coins_left = set()
        self.paint_targets = set()
        self.painted = set()
        self.goal = (0, 0)
        self.pos = (0, 0)
        self.status = "Готов"
        for r, row in enumerate(self.rows):
            for c, ch in enumerate(row):
                if ch == "S":
                    self.pos = (r, c)
                    self.rows[r][c] = "."
                elif ch == "G":
                    self.goal = (r, c)
                elif ch == "*":
                    self.coins_left.add((r, c))
                    self.rows[r][c] = "."
                elif ch == "+":
                    self.paint_targets.add((r, c))
                    self.rows[r][c] = "."

    def _move(self, dr: int, dc: int):
        nr, nc = self.pos[0] + dr, self.pos[1] + dc
        if not (0 <= nr < len(self.rows) and 0 <= nc < len(self.rows[0])):
            self.status = "Столкновение с краем поля!"
            return
        if self.rows[nr][nc] == "#":
            self.status = "Упёрся в стену!"
            return
        self.pos = (nr, nc)
        self.coins_left.discard(self.pos)
        self.status = "Идёт"

    def right(self):  self._move(0, 1)
    def left(self):   self._move(0, -1)
    def up(self):     self._move(-1, 0)
    def down(self):   self._move(1, 0)

    def paint(self):
        self.painted.add(self.pos)
        self.status = "Закрасил клетку"

    def wall_at(self, dr: int, dc: int) -> bool:
        nr, nc = self.pos[0] + dr, self.pos[1] + dc
        if not (0 <= nr < len(self.rows) and 0 <= nc < len(self.rows[0])):
            return True
        return self.rows[nr][nc] == "#"

    def is_solved(self) -> tuple[bool, str]:
        if self.pos != self.goal:
            return False, "Робот ещё не дошёл до цели (G)."
        if self.coins_left:
            return False, f"Осталось собрать монет: {len(self.coins_left)}."
        if not self.paint_targets.issubset(self.painted):
            return False, "Не все клетки со знаком + закрашены."
        return True, "Уровень пройден!"


class _LiveStdout(io.TextIOBase):
    def __init__(self, on_write):
        super().__init__()
        self._on_write = on_write
        self._buf = io.StringIO()

    def write(self, s: str) -> int:
        if not s:
            return 0
        self._buf.write(s)
        self._on_write(s)
        return len(s)

    def getvalue(self) -> str:
        return self._buf.getvalue()


class RuPyApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1500x920")
        self.root.minsize(980, 640)
        self.root.configure(bg=DEFAULT_THEME["bg"])

        self.current_file = None
        self.robot = RobotWorld(0)
        self._stop_flag = False
        self._step_lines = []
        self._step_idx = 0
        self._step_env = {"__name__": "__main__"}
        self._input_prompt_active = False
        self._input_value = None
        self._input_start_index = "end-1c"
        self._input_done_event = threading.Event()
        self.task_idx = 0

        self._py_panel_open = False
        self._py_panel_width = 0
        self._py_panel_target = 0
        self._py_anim_job = None
        self._explorer_open = True
        self._record_moves = True

        self._ac_popup = None
        self._ac_listbox = None
        self._dirty = False
        self._is_running = False
        self._robot_visual_pos = [float(self.robot.pos[0]), float(self.robot.pos[1])]
        self._robot_anim_job = None
        self._autosave_job = None

        icon_path = _resource_path("RUPYPHO.ico")
        if os.path.exists(icon_path):
            try:
                self.root.iconbitmap(icon_path)
            except tk.TclError:
                pass

        self._apply_theme()
        self._build_ui()
        self._insert_sample()
        self._dirty = False
        self._update_title_dirty()
        self._on_editor_change()
        self._draw_robot()
        self.root.after(250, self._draw_robot)
        self.root.bind("<Control-s>", lambda _e: self.save_file())
        self.root.bind("<Control-o>", lambda _e: self.open_file())
        self.root.bind("<Control-Shift-S>", lambda _e: self.export_python())
        self.root.bind("<Control-slash>", lambda _e: self._toggle_comment())
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _apply_theme(self):
        t = DEFAULT_THEME
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(".", background=t["bg"], foreground=t["text"], font=("Segoe UI", 9))
        style.configure("TFrame", background=t["bg"], borderwidth=0, relief="flat")
        style.configure("TLabelframe", background=t["panel"], foreground=t["subtext"],
                        borderwidth=0, relief="flat")
        style.configure("TLabelframe.Label", background=t["panel"], foreground=t["muted"],
                        font=("Segoe UI", 8, "bold"))
        style.configure("TLabel", background=t["bg"], foreground=t["text"])
        style.configure("TPanedwindow", background=t["bg"], borderwidth=0, sashrelief="flat", sashpad=2)
        # Flat notebook styling: ttk's default client/tab elements can draw
        # bright one-pixel outlines even when borderwidth is set to zero.
        style.configure(
            "TNotebook",
            background=t["panel"], borderwidth=0, padding=0, relief="flat",
            tabmargins=[0, 0, 0, 0],
            bordercolor=t["panel"], lightcolor=t["panel"],
            darkcolor=t["panel"], focuscolor=t["panel"],
        )
        style.configure(
            "TNotebook.Tab",
            background=t["panel"], foreground=t["muted"],
            padding=[14, 7], borderwidth=0, relief="flat",
            bordercolor=t["panel"], lightcolor=t["panel"],
            darkcolor=t["panel"], focuscolor=t["panel"],
            font=("Segoe UI", 9),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", t["bg"]), ("active", t["surface0"])],
            foreground=[("selected", "#ffffff"), ("active", t["text"])],
            bordercolor=[("selected", t["panel"]), ("active", t["panel"])],
            lightcolor=[("selected", t["panel"]), ("active", t["panel"])],
            darkcolor=[("selected", t["panel"]), ("active", t["panel"])],
        )
        style.configure(
            "TPanedwindow", background=t["bg"], borderwidth=0,
            relief="flat", sashrelief="flat", sashwidth=4,
        )
        style.configure("Vertical.TScrollbar", gripcount=0, background=t["surface1"],
                        troughcolor=t["bg"], bordercolor=t["bg"], arrowcolor=t["muted"])
        style.configure("Horizontal.TScrollbar", gripcount=0, background=t["surface1"],
                        troughcolor=t["bg"], bordercolor=t["bg"], arrowcolor=t["muted"])
        style.configure("TCombobox", fieldbackground=t["surface0"], background=t["surface1"],
                        foreground=t["text"], arrowcolor=t["subtext"], relief="flat",
                        borderwidth=0, padding=6)
        style.map("TCombobox", fieldbackground=[("readonly", t["surface0"])],
                  foreground=[("readonly", t["text"])],
                  selectbackground=[("readonly", t["accent"])],
                  selectforeground=[("readonly", "#FFFFFF")])
        for sb in ("Vertical.TScrollbar", "Horizontal.TScrollbar"):
            style.configure(sb, background=t["surface1"], troughcolor=t["bg"], relief="flat", borderwidth=0)
            style.map(sb, background=[("active", t["surface2"])])

    def _tool_btn(self, parent, text, cmd, bg, fg, hover):
        btn = tk.Label(parent, text=text, bg=bg, fg=fg, padx=10, pady=4, font=("Segoe UI", 9, "bold"), cursor="hand2", bd=0, highlightthickness=0)
        btn.bind("<Button-1>", lambda _e: cmd())
        btn.bind("<Enter>", lambda _e: btn.configure(bg=hover))
        btn.bind("<Leave>", lambda _e: btn.configure(bg=bg))
        return btn

    @staticmethod
    def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
        h = hex_color.lstrip("#")
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)

    @classmethod
    def _lerp_hex(cls, c1: str, c2: str, t: float) -> str:
        r1, g1, b1 = cls._hex_to_rgb(c1)
        r2, g2, b2 = cls._hex_to_rgb(c2)
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _spring_button(self, parent, text, command, width=112, height=34,
                       mode="secondary", pill=True, font_size=9):
        t = DEFAULT_THEME
        pad_x, pad_y = 14, 10
        cw, ch = width + pad_x * 2, height + pad_y * 2
        face = tk.Canvas(parent, width=cw, height=ch, bg=parent.cget("bg"),
                         bd=0, highlightthickness=0, cursor="hand2")
        if mode == "primary":
            c_norm, c_hover, c_press, fg = "#2F6FEB", "#4A83F4", "#2459C5", "#FFFFFF"
        elif mode == "accent_green":
            c_norm, c_hover, c_press, fg = t["surface1"], t["green"], "#4E9F77", t["green"]
        elif mode == "accent_red":
            c_norm, c_hover, c_press, fg = t["surface1"], t["red"], "#C44E56", t["red"]
        else:
            c_norm, c_hover, c_press, fg = t["surface1"], "#D8DEE9", "#C2CAD6", t["text"]

        state = {
            "hovered": False,
            "pressed": False,
            "scale": 1.0,
            "vel": 0.0,
            "color_t": 0.0,
            "dx": 0.0,
            "dy": 0.0,
            "mx": cw / 2,
            "my": ch / 2,
            "job": None,
        }

        def draw():
            face.delete("all")
            target_t = 1.0 if state["hovered"] else 0.0
            if state["pressed"]:
                target_t = 1.0
            # Плавный переход цвета (серый -> синий при наведении)
            state["color_t"] += (target_t - state["color_t"]) * 0.22
            if state["pressed"]:
                bg = self._lerp_hex(c_hover, c_press, 0.55)
            else:
                bg = self._lerp_hex(c_norm, c_hover, state["color_t"])

            # Как в видео: при нажатии слегка растёт (1.12), при отпускании пружинит назад
            target_scale = 1.12 if state["pressed"] else (1.03 if state["hovered"] else 1.0)
            force = (target_scale - state["scale"]) * 0.19
            state["vel"] = (state["vel"] + force) * 0.72
            state["scale"] += state["vel"]

            # Плавное «плыть за курсором» без резких скачков
            if state["hovered"]:
                target_dx = max(-4.0, min(4.0, (state["mx"] - cw / 2) * 0.12))
                target_dy = max(-3.0, min(3.0, (state["my"] - ch / 2) * 0.12))
            else:
                target_dx = 0.0
                target_dy = 0.0
            state["dx"] += (target_dx - state["dx"]) * 0.18
            state["dy"] += (target_dy - state["dy"]) * 0.18

            w = width * state["scale"]
            h = height * state["scale"]
            cx = cw / 2 + state["dx"]
            cy = ch / 2 + state["dy"]
            x0, y0 = cx - w / 2, cy - h / 2
            x1, y1 = cx + w / 2, cy + h / 2
            r = (h / 2) if pill else 8

            # Максимально скруглённые края (чистая капсула: ровные верх/низ + полукруглые бока)
            rad = min(h / 2.0, w / 2.0)
            if pill:
                import math
                pts = []
                steps = 20
                # Правая дуга (сверху вниз)
                cx_r, cy_m = x1 - rad, (y0 + y1) / 2.0
                for i in range(steps + 1):
                    ang = -math.pi / 2 + (math.pi * i / steps)
                    pts.extend([cx_r + math.cos(ang) * rad, cy_m + math.sin(ang) * rad])
                # Левая дуга (снизу вверх)
                cx_l = x0 + rad
                for i in range(steps + 1):
                    ang = math.pi / 2 + (math.pi * i / steps)
                    pts.extend([cx_l + math.cos(ang) * rad, cy_m + math.sin(ang) * rad])
                face.create_polygon(pts, smooth=False, fill=bg, outline="")
            else:
                pts = [
                    x0 + rad, y0, x1 - rad, y0, x1, y0, x1, y0 + rad,
                    x1, y1 - rad, x1, y1, x1 - rad, y1, x0 + rad, y1,
                    x0, y1, x0, y1 - rad, x0, y0 + rad, x0, y0,
                ]
                face.create_polygon(pts, smooth=True, splinesteps=36, fill=bg, outline="")

            if mode == "primary":
                txt_col = "#FFFFFF"
            elif state["hovered"] or state["pressed"]:
                txt_col = "#11151D"
            else:
                txt_col = fg
            face.create_text(cx, cy, text=text, fill=txt_col,
                             font=("Segoe UI", font_size, "bold"))

            need_anim = (
                abs(target_scale - state["scale"]) > 0.003
                or abs(state["vel"]) > 0.003
                or abs(target_t - state["color_t"]) > 0.02
                or abs(target_dx - state["dx"]) > 0.05
                or abs(target_dy - state["dy"]) > 0.05
                or state["hovered"]
            )
            if need_anim:
                state["job"] = face.after(16, draw)
            else:
                state["job"] = None

        def schedule():
            if state["job"] is None:
                state["job"] = face.after(16, draw)

        def on_enter(e):
            state["hovered"] = True
            state["mx"], state["my"] = e.x, e.y
            schedule()

        def on_motion(e):
            state["mx"], state["my"] = e.x, e.y
            if state["hovered"]:
                schedule()

        def on_leave(_e):
            state["hovered"] = False
            state["pressed"] = False
            state["mx"], state["my"] = cw / 2, ch / 2
            schedule()

        def on_down(e):
            state["pressed"] = True
            state["mx"], state["my"] = e.x, e.y
            state["vel"] += 0.06
            schedule()

        def on_up(e):
            was_pressed = state["pressed"]
            state["pressed"] = False
            state["mx"], state["my"] = e.x, e.y
            state["vel"] -= 0.05
            schedule()
            if was_pressed and 0 <= e.x <= cw and 0 <= e.y <= ch:
                command()

        face.bind("<Enter>", on_enter)
        face.bind("<Motion>", on_motion)
        face.bind("<Leave>", on_leave)
        face.bind("<ButtonPress-1>", on_down)
        face.bind("<ButtonRelease-1>", on_up)
        draw()
        return face

    def _pill_button(self, parent, text, command, width=112, height=34, primary=True):
        return self._spring_button(
            parent, text, command,
            width=width, height=height,
            mode="primary" if primary else "secondary",
            pill=True, font_size=9,
        )

    def _build_ui(self):
        t = DEFAULT_THEME
        top_bar = tk.Frame(self.root, bg=t["panel"], height=56, bd=0, highlightthickness=0)
        top_bar.pack(fill=tk.X)
        top_bar.pack_propagate(False)

        run_group = tk.Frame(top_bar, bg=t["panel"], bd=0, highlightthickness=0)
        run_group.pack(side=tk.LEFT, padx=(8, 8), pady=2)
        self.btn_run = self._spring_button(run_group, "▶ Запуск", self.run_code_threaded, 84, 32, mode="primary", pill=True)
        self.btn_run.pack(side=tk.LEFT)
        self.btn_step = self._spring_button(run_group, "▸ Шаг", self.step_code, 68, 32, mode="accent_green", pill=True)
        self.btn_step.pack(side=tk.LEFT)
        self.btn_stop = self._spring_button(run_group, "■ Стоп", self.stop_code, 68, 32, mode="accent_red", pill=True)
        self.btn_stop.pack(side=tk.LEFT)

        file_group = tk.Frame(top_bar, bg=t["panel"], bd=0, highlightthickness=0)
        file_group.pack(side=tk.LEFT, pady=2)
        for label, cmd, w in (
            ("Открыть", self.open_file, 76),
            ("Сохранить", self.save_file, 88),
            ("Экспорт .py", self.export_python, 96),
            ("Словарь", self.show_dictionary, 78),
            ("Очистить", self.clear_output, 80),
        ):
            self._spring_button(file_group, label, cmd, w, 32, mode="secondary", pill=True).pack(side=tk.LEFT)

        self.search_var = tk.StringVar()
        search_entry = tk.Entry(top_bar, textvariable=self.search_var, bg=t["surface0"], fg=t["text"], insertbackground=t["text"], relief=tk.FLAT, bd=0, highlightthickness=0, width=28, font=("Segoe UI", 9))
        search_entry.pack(side=tk.LEFT, padx=(14, 0), ipady=2)
        search_entry.insert(0, "Поиск по коду...")
        search_entry.bind("<FocusIn>", lambda _e: search_entry.delete(0, tk.END) if search_entry.get() == "Поиск по коду..." else None)
        search_entry.bind("<Escape>", lambda _e: (search_entry.delete(0, tk.END), self.editor.focus_set()))
        search_entry.bind("<Return>", lambda _e: self._find_in_editor())

        status_bar = tk.Frame(self.root, bg=t["panel"], height=27, bd=0, highlightthickness=0)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        status_bar.pack_propagate(False)
        tk.Label(status_bar, text="RuPy", bg=t["accent"], fg="#ffffff", padx=8, font=("Segoe UI", 8, "bold")).pack(side=tk.LEFT)
        self.status_var = tk.StringVar(value="Готово")
        tk.Label(status_bar, textvariable=self.status_var, bg=t["panel"], fg=t["subtext"], font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=8)
        self.cursor_var = tk.StringVar(value="Ln 1, Col 1")
        tk.Label(status_bar, textvariable=self.cursor_var, bg=t["panel"], fg=t["muted"], font=("Consolas", 9)).pack(side=tk.RIGHT, padx=10)

        body = tk.Frame(self.root, bg=t["bg"])
        body.pack(fill=tk.BOTH, expand=True)
        self.body = body

        activity = tk.Frame(body, bg=t["mantle"], width=46)
        activity.pack(side=tk.LEFT, fill=tk.Y)
        activity.pack_propagate(False)
        for icon, cb in (("☰", self._toggle_explorer), ("⇄", self._toggle_py_panel), ("📖", self.show_dictionary)):
            lbl = tk.Label(activity, text=icon, bg=t["mantle"], fg=t["subtext"], pady=12, font=("Segoe UI", 13), cursor="hand2")
            lbl.pack(fill=tk.X)
            lbl.bind("<Button-1>", lambda _e, fn=cb: fn())

        self.explorer = tk.Frame(body, bg=t["panel"], width=232)
        self.explorer.pack(side=tk.LEFT, fill=tk.Y)
        self.explorer.pack_propagate(False)
        tk.Label(self.explorer, text="ПРОВОДНИК", bg=t["panel"], fg=t["muted"], anchor="w", padx=14, pady=11, font=("Segoe UI", 8, "bold")).pack(fill=tk.X)
        self.file_label = tk.Label(self.explorer, text="• RuPy.pyw", bg=t["surface0"], fg="#ffffff", anchor="w", padx=12, pady=5, font=("Consolas", 9))
        self.file_label.pack(fill=tk.X)
        for i, task in enumerate(TASKS):
            item = tk.Label(self.explorer, text=f"  {task['title']}", bg=t["panel"], fg=t["subtext"], anchor="w", padx=8, pady=4, font=("Segoe UI", 9), cursor="hand2")
            item.pack(fill=tk.X)
            item.bind("<Button-1>", lambda _e, idx=i: self._select_task_from_tree(idx))

        main_v = ttk.PanedWindow(body, orient=tk.VERTICAL)
        main_v.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.main_v = main_v

        top_h = ttk.PanedWindow(main_v, orient=tk.HORIZONTAL)
        main_v.add(top_h, weight=3)

        center = tk.Frame(top_h, bg=t["bg"])
        top_h.add(center, weight=4)
        tab_strip = tk.Frame(center, bg=t["panel"], height=34)
        tab_strip.pack(fill=tk.X)
        tab_strip.pack_propagate(False)
        self.editor_tab = tk.Label(tab_strip, text="●  RuPy.pyw", bg=t["bg"], fg=t["text"],
                                   padx=14, pady=7, font=("Segoe UI", 9))
        self.editor_tab.pack(side=tk.LEFT, fill=tk.Y)
        tk.Frame(tab_strip, bg=t["accent"], height=2).pack(side=tk.BOTTOM, fill=tk.X)

        self.breadcrumb = tk.Label(center, text="рабочий стол  ›  RuPy.pyw", bg=t["bg"], fg=t["muted"], anchor="w", padx=14, pady=6, font=("Segoe UI", 8))
        self.breadcrumb.pack(fill=tk.X)

        editor_wrap = tk.Frame(center, bg=t["bg"])
        editor_wrap.pack(fill=tk.BOTH, expand=True)
        self.line_nums = tk.Text(editor_wrap, width=4, padx=8, pady=6, bg=t["bg"], fg=t["overlay"], font=("Consolas", 11), relief=tk.FLAT, bd=0, borderwidth=0, highlightthickness=0, state=tk.DISABLED, takefocus=0)
        self.line_nums.pack(side=tk.LEFT, fill=tk.Y)
        self.minimap = tk.Canvas(editor_wrap, width=74, bg=t["mantle"], bd=0, highlightthickness=0)
        self.minimap.pack(side=tk.RIGHT, fill=tk.Y)
        ed_scroll = ttk.Scrollbar(editor_wrap, orient=tk.VERTICAL)
        ed_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.editor = tk.Text(editor_wrap, bg=t["bg"], fg=t["text"], insertbackground="#aeafad", font=("Consolas", 12), undo=True, wrap=tk.NONE, relief=tk.FLAT, bd=0, borderwidth=0, highlightthickness=0, padx=12, pady=10, yscrollcommand=ed_scroll.set)
        self.editor.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        ed_scroll.configure(command=self.editor.yview)

        for tag, color in (("cur_line", t["surface0"]), ("kw", t["keyword"]),
                           ("str", t["string"]), ("cmt", t["comment"]), ("hit", "#515c6a")):
            self.editor.tag_configure(tag,
                background=color if tag in ("cur_line", "hit") else "",
                foreground=color if tag not in ("cur_line", "hit") else "")
        self.editor.tag_raise("str")
        self.editor.tag_raise("cmt")
        self.editor.tag_configure("match_br", background="#2d4f67", foreground="#FFFFFF")
        self.editor.tag_raise("hit")
        self.editor.tag_raise("match_br")

        self.editor.bind("<Key>", self._on_editor_key)
        self.editor.bind("<KeyRelease>", self._on_editor_change)
        self.editor.bind("<F5>", lambda _e: self.run_code_threaded())
        self.editor.bind("<ButtonRelease-1>", self._on_cursor_click, add="+")
        self.editor.bind("<MouseWheel>", self._sync_scroll, add="+")
        self.editor.bind("<Configure>", lambda _e: self._update_line_numbers())

        py_panel = tk.Frame(top_h, bg=t["panel"], width=0)
        py_panel.pack_propagate(False)
        top_h.add(py_panel, weight=0)
        self.py_panel = py_panel
        self.py_toggle_btn = tk.Label(py_panel, text="▶", bg=t["surface0"], fg=t["text"], padx=10, pady=4, cursor="hand2")
        self.py_toggle_btn.pack(anchor="w")
        self.py_toggle_btn.bind("<Button-1>", lambda _e: self._toggle_py_panel())
        self.preview = tk.Text(py_panel, bg=t["mantle"], fg=t["text"], font=("Consolas", 11), relief=tk.FLAT, bd=0, borderwidth=0, highlightthickness=0, state=tk.DISABLED)
        self.preview.pack(fill=tk.BOTH, expand=True)

        right = tk.Frame(top_h, bg=t["panel"])
        top_h.add(right, weight=1)
        self._build_right_panel(right)

        bottom = tk.Frame(main_v, bg=t["bg"])
        main_v.add(bottom, weight=1)
        self._build_bottom_panel(bottom)

    def _current_word_prefix(self) -> tuple[str, str]:
        line_prefix = self.editor.get("insert linestart", "insert")
        m = re.search(r"([А-Яа-яЁёA-Za-z_][А-Яа-яЁёA-Za-z0-9_]*)$", line_prefix)
        return (m.group(1), f"insert-{len(m.group(1))}c") if m else ("", "")

    def _collect_candidates(self, prefix: str) -> list[str]:
        low = prefix.lower().replace("ё", "е")
        if not low:
            return []
        code_words = set(re.findall(r"[А-Яа-яЁё_]\w{2,}", self.editor.get("1.0", "end-1c")))
        pool = sorted(set(AUTOCOMPLETE_WORDS) | code_words)
        starts = [w for w in pool if w.lower().replace("ё", "е").startswith(low) and w.lower() != prefix.lower()]
        contains = [w for w in pool if low in w.lower().replace("ё", "е") and w not in starts and w.lower() != prefix.lower()]
        return (starts + contains)[:10]

    def _show_autocomplete(self):
        prefix, _ = self._current_word_prefix()
        if len(prefix) < 2:
            self._hide_autocomplete()
            return
        candidates = self._collect_candidates(prefix)
        if not candidates:
            self._hide_autocomplete()
            return
        t = DEFAULT_THEME
        if self._ac_popup is None:
            self._ac_popup = tk.Toplevel(self.root)
            self._ac_popup.wm_overrideredirect(True)
            self._ac_listbox = tk.Listbox(self._ac_popup, bg=t["panel"], fg=t["text"], selectbackground=t["accent"], font=("Consolas", 10), relief=tk.FLAT, exportselection=False)
            self._ac_listbox.pack(fill=tk.BOTH, expand=True)
            self._ac_listbox.bind("<Double-Button-1>", lambda _e: self._accept_autocomplete())
        self._ac_listbox.delete(0, tk.END)
        for item in candidates:
            self._ac_listbox.insert(tk.END, item)
        self._ac_listbox.selection_set(0)
        bbox = self.editor.bbox("insert")
        if bbox:
            x, y, _w, h = bbox
            self._ac_popup.geometry(f"260x{min(len(candidates), 8)*20+6}+{self.editor.winfo_rootx()+x}+{self.editor.winfo_rooty()+y+h+2}")
            self._ac_popup.deiconify()

    def _hide_autocomplete(self):
        if self._ac_popup is not None:
            self._ac_popup.withdraw()

    def _accept_autocomplete(self) -> bool:
        if self._ac_popup is None or not self._ac_popup.winfo_viewable():
            return False
        sel = self._ac_listbox.curselection()
        if not sel:
            return False
        chosen = self._ac_listbox.get(sel[0])
        prefix, start_idx = self._current_word_prefix()
        if prefix:
            self.editor.delete(start_idx, "insert")
        if chosen in SNIPPETS:
            self.editor.insert("insert", SNIPPETS[chosen])
        elif chosen in BUILTINS or chosen in ROBOT_ALIASES or chosen in METHODS:
            self.editor.insert("insert", chosen + "()")
            self.editor.mark_set("insert", "insert-1c")
        else:
            self.editor.insert("insert", chosen)
        self._hide_autocomplete()
        self._on_editor_change()
        return True

    def _handle_auto_pairs(self, event) -> str | None:
        if event.keysym == "BackSpace":
            prev_ch = self.editor.get("insert-1c", "insert")
            next_ch = self.editor.get("insert", "insert+1c")
            if prev_ch in AUTO_PAIRS and AUTO_PAIRS[prev_ch] == next_ch:
                self.editor.delete("insert-1c", "insert+1c")
                return "break"
            return None
        ch = event.char
        if not ch:
            return None
        next_ch = self.editor.get("insert", "insert+1c")
        if ch in CLOSING_PAIRS and next_ch == ch and ch not in ('"', "'"):
            self.editor.mark_set("insert", "insert+1c")
            return "break"
        if ch in ('"', "'"):
            if next_ch == ch:
                self.editor.mark_set("insert", "insert+1c")
                return "break"
            line_before = self.editor.get("insert linestart", "insert")
            if ch == "'" and re.search(r"[А-Яа-яЁёA-Za-z0-9_]$", line_before):
                return None
            if line_before.count(ch) % 2 == 1:
                return None
            self.editor.insert("insert", ch + ch)
            self.editor.mark_set("insert", "insert-1c")
            return "break"
        if ch in AUTO_PAIRS:
            self.editor.insert("insert", ch + AUTO_PAIRS[ch])
            self.editor.mark_set("insert", "insert-1c")
            return "break"
        return None

    def _on_editor_key(self, event):
        if self._ac_popup is not None and self._ac_popup.winfo_viewable():
            if event.keysym == "Escape":
                self._hide_autocomplete()
                return "break"
            if event.keysym in ("Down", "Up"):
                delta = 1 if event.keysym == "Down" else -1
                cur = self._ac_listbox.curselection()
                idx = ((cur[0] if cur else 0) + delta) % self._ac_listbox.size()
                self._ac_listbox.selection_clear(0, tk.END)
                self._ac_listbox.selection_set(idx)
                return "break"
            if event.keysym in ("Tab", "Return") and self._accept_autocomplete():
                return "break"
        if event.state & 0x4:
            return None
        # Shift+Tab: убрать отступ
        if event.keysym == "ISO_Left_Tab" or (event.keysym == "Tab" and (event.state & 0x1)):
            return self._indent_selection(-4)
        # Tab: добавить отступ (4 пробела) или сдвинуть выделение
        if event.keysym == "Tab":
            return self._indent_selection(4)
        # Return: автоотступ (плюс 4 пробела после «:»)
        if event.keysym == "Return":
            line = self.editor.get("insert linestart", "insert")
            indent = re.match(r"^[ \t]*", line).group(0)
            if line.rstrip().endswith(":"):
                indent += "    "
            self.editor.insert("insert", "\n" + indent)
            self.root.after_idle(self._on_editor_change)
            return "break"
        handled = self._handle_auto_pairs(event)
        if handled:
            self.root.after_idle(self._on_editor_change)
            return handled
        return None

    def _indent_selection(self, delta: int) -> str:
        try:
            start = self.editor.index("sel.first linestart")
            end = self.editor.index("sel.last lineend")
            lines = self.editor.get(start, end).split("\n")
            if delta > 0:
                new_lines = [(" " * delta) + ln for ln in lines]
            else:
                new_lines = [ln[4:] if ln.startswith("    ") else ln.lstrip(" ") for ln in lines]
            self.editor.delete(start, end)
            self.editor.insert(start, "\n".join(new_lines))
        except tk.TclError:
            if delta > 0:
                self.editor.insert("insert", "    ")
            else:
                line_start = self.editor.index("insert linestart")
                cur = self.editor.get(line_start, f"{line_start}+4c")
                if cur == "    ":
                    self.editor.delete(line_start, f"{line_start}+4c")
        self._on_editor_change()
        return "break"

    def _toggle_comment(self) -> str:
        try:
            start = self.editor.index("sel.first linestart")
            end = self.editor.index("sel.last lineend")
        except tk.TclError:
            start = self.editor.index("insert linestart")
            end = self.editor.index("insert lineend")
        lines = self.editor.get(start, end).split("\n")
        all_commented = all(ln.lstrip().startswith("#") for ln in lines if ln.strip())
        if all_commented:
            new_lines = [re.sub(r"^([ \t]*)# ?", r"\1", ln) for ln in lines]
        else:
            new_lines = [("# " + ln) if ln.strip() else ln for ln in lines]
        self.editor.delete(start, end)
        self.editor.insert(start, "\n".join(new_lines))
        self._on_editor_change()
        return "break"

    def _highlight_matching_bracket(self):
        self.editor.tag_remove("match_br", "1.0", tk.END)
        pairs = {"(": ")", "[": "]", "{": "}"}
        rev = {v: k for k, v in pairs.items()}
        ch_before = self.editor.get("insert-1c", "insert")
        ch_after = self.editor.get("insert", "insert+1c")
        if ch_after in pairs:
            pos, target, step = self.editor.index("insert"), pairs[ch_after], 1
        elif ch_before in rev:
            pos, target, step = self.editor.index("insert-1c"), rev[ch_before], -1
        else:
            return
        cur_ch = ch_after if step == 1 else ch_before
        depth = 0
        idx = pos
        for _ in range(800):
            c = self.editor.get(idx, f"{idx}+1c")
            if c == cur_ch:
                depth += 1
            elif c == target:
                depth -= 1
                if depth == 0:
                    self.editor.tag_add("match_br", pos, f"{pos}+1c")
                    self.editor.tag_add("match_br", idx, f"{idx}+1c")
                    return
            nxt = self.editor.index(f"{idx}+1c" if step == 1 else f"{idx}-1c")
            if nxt == idx:
                return
            idx = nxt

    def _update_title_dirty(self):
        name = os.path.basename(self.current_file) if self.current_file else "RuPy.pyw"
        mark = " ●" if self._dirty else ""
        self.root.title(f"{APP_TITLE} — {name}{mark}")
        if hasattr(self, "editor_tab"):
            self.editor_tab.configure(text=f"{'●' if self._dirty else ' '}  {name}")

    def _schedule_autosave(self):
        if self._autosave_job is not None:
            self.root.after_cancel(self._autosave_job)
        self._autosave_job = self.root.after(1500, self._do_autosave)

    def _do_autosave(self):
        self._autosave_job = None
        try:
            with open(AUTOSAVE_PATH, "w", encoding="utf-8") as f:
                f.write(self.editor.get("1.0", "end-1c"))
        except OSError:
            pass

    def _on_close(self):
        if self._dirty:
            ans = messagebox.askyesnocancel(
                "Несохранённые изменения",
                "В редакторе есть несохранённые изменения. Сохранить перед выходом?",
                parent=self.root,
            )
            if ans is None:
                return
            if ans:
                self.save_file()
        self.root.destroy()

    def _on_cursor_click(self, _event=None):
        self._hide_autocomplete()
        self._on_cursor_move()

    def _build_right_panel(self, parent):
        nb = ttk.Notebook(parent)
        nb.pack(fill=tk.BOTH, expand=True)
        self.robot_page = tk.Frame(nb, bg=DEFAULT_THEME["panel"])
        self.tasks_page = tk.Frame(nb, bg=DEFAULT_THEME["panel"])
        nb.add(self.robot_page, text="Робот")
        nb.add(self.tasks_page, text="Задачи")
        self._build_robot_content(self.robot_page)
        self._build_tasks_content(self.tasks_page)

    def _build_bottom_panel(self, parent):
        nb = ttk.Notebook(parent)
        nb.pack(fill=tk.BOTH, expand=True)
        self.out_page = tk.Frame(nb, bg=DEFAULT_THEME["bg"])
        self.vars_page = tk.Frame(nb, bg=DEFAULT_THEME["bg"])
        nb.add(self.out_page, text="Terminal")
        nb.add(self.vars_page, text="Variables")
        self.output = tk.Text(self.out_page, bg=DEFAULT_THEME["bg"], fg=DEFAULT_THEME["text"], font=("Consolas", 11), relief=tk.FLAT, bd=0, borderwidth=0, highlightthickness=0, padx=10, pady=6)
        self.output.pack(fill=tk.BOTH, expand=True)
        self.output.bind("<Return>", self._on_output_return)
        for tag, color in (("err", DEFAULT_THEME["error"]), ("hint", DEFAULT_THEME["yellow"]), ("ok", DEFAULT_THEME["green"]), ("prompt", DEFAULT_THEME["sky"])):
            self.output.tag_configure(tag, foreground=color)
        self.vars_box = tk.Text(self.vars_page, bg=DEFAULT_THEME["bg"], fg=DEFAULT_THEME["text"], font=("Consolas", 10), relief=tk.FLAT, bd=0, borderwidth=0, highlightthickness=0, state=tk.DISABLED)
        self.vars_box.pack(fill=tk.BOTH, expand=True)

    def _toggle_explorer(self):
        if self._explorer_open:
            self.explorer.pack_forget()
            self._explorer_open = False
        else:
            self.explorer.pack(side=tk.LEFT, fill=tk.Y, before=self.main_v)
            self._explorer_open = True

    def _select_task_from_tree(self, idx: int):
        self.task_idx = idx
        self._refresh_task_ui()
        self.load_task_starter()

    def _find_in_editor(self):
        query = self.search_var.get()
        self.editor.tag_remove("hit", "1.0", tk.END)
        if not query or query == "Поиск по коду...":
            return
        start = "1.0"
        while True:
            pos = self.editor.search(query, start, stopindex=tk.END)
            if not pos:
                break
            end = f"{pos}+{len(query)}c"
            self.editor.tag_add("hit", pos, end)
            start = end

    def _toggle_py_panel(self):
        self._py_panel_open = not self._py_panel_open
        self._py_panel_target = 380 if self._py_panel_open else 0
        self.py_toggle_btn.configure(text="◀" if self._py_panel_open else "▶")
        if self._py_anim_job is None:
            self._py_panel_animation()

    def _py_panel_animation(self):
        diff = self._py_panel_target - self._py_panel_width
        if abs(diff) > 4:
            self._py_panel_width += 40 if diff > 0 else -40
            self.py_panel.configure(width=self._py_panel_width)
            self._py_anim_job = self.root.after(15, self._py_panel_animation)
        else:
            self._py_panel_width = self._py_panel_target
            self.py_panel.configure(width=self._py_panel_width)
            self._py_anim_job = None

    def _toggle_record_moves(self):
        self._record_moves = not self._record_moves
        self.record_btn.configure(text=f"{'☑' if self._record_moves else '☐'} Писать шаги в код")

    def _build_robot_content(self, robot_tab):
        t = DEFAULT_THEME
        head = tk.Frame(robot_tab, bg=t["panel"])
        head.pack(fill=tk.X, padx=12, pady=(10, 4))
        tk.Label(head, text="ROBOT LAB", bg=t["panel"], fg=t["muted"],
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.level_var = tk.StringVar(value=ROBOT_LEVELS[0]["title"])
        level_menu = ttk.Combobox(head, textvariable=self.level_var,
                                  values=[l["title"] for l in ROBOT_LEVELS],
                                  state="readonly", width=24)
        level_menu.pack(side=tk.LEFT, pady=(5, 3))
        level_menu.bind("<<ComboboxSelected>>", self._on_level_change)
        self._pill_button(head, "Проверить", self.check_robot_level, 104, 32).pack(side=tk.RIGHT, padx=(6, 0), pady=4)

        self.robot_stats = tk.Label(robot_tab, text="", bg=t["panel"], fg=t["subtext"],
                                    font=("Segoe UI", 8), anchor="w")
        self.robot_stats.pack(fill=tk.X, padx=13, pady=(2, 5))
        self.robot_hint_lbl = tk.Label(robot_tab, text=ROBOT_LEVELS[0]["hint"],
                                       bg=t["panel"], fg=t["muted"], wraplength=340,
                                       justify=tk.LEFT, anchor="w", font=("Segoe UI", 9))
        self.robot_hint_lbl.pack(fill=tk.X, padx=13, pady=(2, 7))

        self.canvas = tk.Canvas(robot_tab, bg="#111827", bd=0, highlightthickness=0, takefocus=True)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=(2, 7))
        self.canvas.bind("<Button-1>", lambda _e: self.canvas.focus_set())
        for key, fn, ru_cmd in (("<Right>", self.robot.right, "вправо()"), ("<Left>", self.robot.left, "влево()"), ("<Up>", self.robot.up, "вверх()"), ("<Down>", self.robot.down, "вниз()"), ("d", self.robot.right, "вправо()"), ("a", self.robot.left, "влево()"), ("w", self.robot.up, "вверх()"), ("s", self.robot.down, "вниз()")):
            self.canvas.bind(key, lambda _e, f=fn, c=ru_cmd: self._manual_robot_step(f, c))
        self.canvas.bind("<space>", lambda _e: self._manual_robot_step(self.robot.paint, "закрасить()"))

        pad = tk.Frame(robot_tab, bg=t["panel"])
        pad.pack(fill=tk.X, padx=10, pady=(0, 8))
        left = tk.Frame(pad, bg=t["panel"]); left.pack(side=tk.LEFT)
        self._pill_button(left, "↑", lambda: self._manual_robot_step(self.robot.up, "вверх()"), 38, 30, False).grid(row=0, column=1, padx=2, pady=2)
        self._pill_button(left, "←", lambda: self._manual_robot_step(self.robot.left, "влево()"), 38, 30, False).grid(row=1, column=0, padx=2, pady=2)
        self._pill_button(left, "↓", lambda: self._manual_robot_step(self.robot.down, "вниз()"), 38, 30, False).grid(row=1, column=1, padx=2, pady=2)
        self._pill_button(left, "→", lambda: self._manual_robot_step(self.robot.right, "вправо()"), 38, 30, False).grid(row=1, column=2, padx=2, pady=2)
        right = tk.Frame(pad, bg=t["panel"]); right.pack(side=tk.RIGHT, padx=(4, 0))
        self._pill_button(right, "Закрасить", lambda: self._manual_robot_step(self.robot.paint, "закрасить()"), 94, 32, False).pack(side=tk.LEFT, padx=2)
        self._pill_button(right, "Сброс", self.reset_robot_level, 70, 32, False).pack(side=tk.LEFT, padx=2)

        ctrl2 = tk.Frame(robot_tab, bg=t["panel"])
        ctrl2.pack(fill=tk.X, padx=12, pady=(0, 7))
        self.record_btn = tk.Label(ctrl2, text="☑ Записывать действия в код",
                                   bg=t["panel"], fg=t["text"], cursor="hand2",
                                   font=("Segoe UI", 8))
        self.record_btn.pack(side=tk.LEFT)
        self.record_btn.bind("<Button-1>", lambda _e: self._toggle_record_moves())
        self._update_robot_stats()

    def _build_tasks_content(self, tasks_tab):
        t = DEFAULT_THEME
        tk.Label(tasks_tab, text="PYTHON QUESTS", bg=t["panel"], fg=t["muted"],
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=13, pady=(12, 5))
        self.task_count_lbl = tk.Label(tasks_tab, text="", bg=t["panel"], fg=t["blue"],
                                       font=("Segoe UI", 8, "bold"))
        self.task_count_lbl.pack(anchor="w", padx=13, pady=(0, 4))
        self.task_lbl = tk.Label(tasks_tab, text="", bg=t["surface0"], fg=t["text"],
                                 wraplength=310, justify=tk.LEFT, anchor="nw",
                                 padx=12, pady=12, font=("Segoe UI", 9))
        self.task_lbl.pack(fill=tk.X, padx=10, pady=(2, 10))
        self._spring_button(tasks_tab, "Загрузить пример", self.load_task_starter, 162, 36, mode="secondary", pill=True).pack(anchor="w", padx=8, pady=2)
        self._spring_button(tasks_tab, "Проверить ответ", self.check_task_output, 162, 36, mode="secondary", pill=True).pack(anchor="w", padx=8, pady=2)
        self._spring_button(tasks_tab, "Следующая задача  →", self.next_task, 182, 36, mode="secondary", pill=True).pack(anchor="w", padx=8, pady=2)
        self._refresh_task_ui()

    def _insert_sample(self):
        self.editor.insert("1.0", STARTER_GAME)

    def _update_line_numbers(self, _event=None):
        self.line_nums.configure(state=tk.NORMAL)
        self.line_nums.delete("1.0", tk.END)
        line_count = int(self.editor.index("end-1c").split(".")[0])
        self.line_nums.insert("1.0", "\n".join(str(i) for i in range(1, line_count + 1)))
        self.line_nums.configure(state=tk.DISABLED)
        self.line_nums.yview_moveto(self.editor.yview()[0])

    def _draw_minimap(self):
        self.minimap.delete("all")
        lines = self.editor.get("1.0", "end-1c").splitlines()
        y = 4
        for ln in lines[:120]:
            length = min(len(ln.strip()), 44)
            if length:
                self.minimap.create_rectangle(6, y, 6 + length, y + 2, fill="#4a5568", outline="")
            y += 4

    def _on_cursor_move(self, _event=None):
        row, col = self.editor.index("insert").split(".")
        self.cursor_var.set(f"Ln {row}, Col {int(col) + 1}")
        self.editor.tag_remove("cur_line", "1.0", tk.END)
        self.editor.tag_add("cur_line", "insert linestart", "insert lineend+1c")

    def _sync_scroll(self, _event=None):
        self.line_nums.yview_moveto(self.editor.yview()[0])
        self._hide_autocomplete()

    def _on_editor_change(self, event=None):
        if event is not None and event.keysym not in ("Up", "Down", "Left", "Right", "Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R"):
            if not self._dirty:
                self._dirty = True
                self._update_title_dirty()
            self._schedule_autosave()
        self._refresh_preview()
        self._highlight_keywords()
        self._update_line_numbers()
        self._draw_minimap()
        self._on_cursor_move()
        self._highlight_matching_bracket()
        self._step_lines = []
        self._step_idx = 0
        if event is not None and event.keysym not in ("Up", "Down", "Left", "Right", "Escape", "Return", "Tab"):
            self._show_autocomplete()

    def _refresh_preview(self):
        py_code = translate_rupy_to_python(self.editor.get("1.0", "end-1c"))
        self.preview.configure(state=tk.NORMAL)
        self.preview.delete("1.0", tk.END)
        self.preview.insert("1.0", py_code)
        self.preview.configure(state=tk.DISABLED)

    def _highlight_keywords(self):
        for tag in ("kw", "str", "cmt"):
            self.editor.tag_remove(tag, "1.0", tk.END)
        text = self.editor.get("1.0", tk.END)
        for m in re.finditer(r"#[^\n]*", text):
            self.editor.tag_add("cmt", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for m in re.finditer(r'(""".*?"""|\'\'\'|".*?"|\'[^\']*\')', text, re.DOTALL):
            self.editor.tag_add("str", f"1.0+{m.start()}c", f"1.0+{m.end()}c")
        for word in ALL_RU_WORDS:
            for m in re.finditer(rf"(?<!\w){re.escape(word)}(?!\w)", text):
                idx = f"1.0+{m.start()}c"
                if "str" not in self.editor.tag_names(idx) and "cmt" not in self.editor.tag_names(idx):
                    self.editor.tag_add("kw", idx, f"1.0+{m.end()}c")

    def _update_robot_stats(self):
        if not hasattr(self, "robot_stats"):
            return
        total = len(self.robot.coins_left)
        paint_left = len(self.robot.paint_targets - self.robot.painted)
        self.robot_stats.configure(
            text=f"ЭНЕРГИЯ  {total}   ·   КЛЕТКИ  {paint_left}   ·   СТАТУС  {self.robot.status}"
        )

    def _draw_robot(self):
        self.canvas.delete("all")
        rows = self.robot.rows
        if not rows:
            return
        cell = 43
        width = len(rows[0]) * cell
        height = len(rows) * cell
        cw = max(self.canvas.winfo_width(), width + 20)
        ch = max(self.canvas.winfo_height(), height + 20)
        ox = max(10, (cw - width) // 2)
        oy = max(10, (ch - height) // 2)
        self.canvas.create_text(ox, max(10, oy - 10), text="MISSION GRID",
                               anchor="w", fill="#718096", font=("Segoe UI", 7, "bold"))
        for r, row in enumerate(rows):
            for c, ch_cell in enumerate(row):
                x0, y0 = ox + c * cell + 2, oy + r * cell + 2
                x1, y1 = x0 + cell - 5, y0 + cell - 5
                fill = "#263244" if ch_cell == "#" else "#1B2636"
                outline = "#334155" if ch_cell == "#" else "#253449"
                if (r, c) in self.robot.paint_targets:
                    fill, outline = "#293B59", "#5278A8"
                if (r, c) in self.robot.painted:
                    fill, outline = "#205344", "#4CA889"
                if (r, c) == self.robot.goal:
                    fill, outline = "#254A45", "#55C6A5"
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline=outline, width=1)
                if (r, c) in self.robot.coins_left:
                    cx, cy = (x0+x1)/2, (y0+y1)/2
                    self.canvas.create_oval(cx-7, cy-7, cx+7, cy+7, fill="#F5C451", outline="#FFE29A", width=1)
                    self.canvas.create_oval(cx-2, cy-2, cx+2, cy+2, fill="#FFF1C1", outline="")
                if (r, c) in self.robot.paint_targets and (r, c) not in self.robot.painted:
                    self.canvas.create_text((x0+x1)/2, (y0+y1)/2, text="+",
                                            fill="#A9C9FF", font=("Segoe UI", 15, "bold"))
                if (r, c) == self.robot.goal:
                    self.canvas.create_text((x0+x1)/2, (y0+y1)/2, text="↗",
                                            fill="#9BE7D0", font=("Segoe UI", 15, "bold"))
                if ch_cell == "#":
                    self.canvas.create_text((x0+x1)/2, (y0+y1)/2, text="",
                                            fill="#718096")
        rr, cc = self._robot_visual_pos
        cx, cy = ox + cc * cell + cell/2, oy + rr * cell + cell/2
        # Tiny friendly robot instead of the old plain blue ball.
        self.canvas.create_rectangle(cx-12, cy-11, cx+12, cy+11,
                                     fill="#5BA8F5", outline="#B9DDFF", width=1)
        self.canvas.create_rectangle(cx-7, cy-5, cx-3, cy-1, fill="#10243A", outline="")
        self.canvas.create_rectangle(cx+3, cy-5, cx+7, cy-1, fill="#10243A", outline="")
        self.canvas.create_line(cx, cy-11, cx, cy-16, fill="#B9DDFF", width=2)
        self.canvas.create_oval(cx-2, cy-19, cx+2, cy-15, fill="#FFD166", outline="")
        self._update_robot_stats()

    def _animate_robot_to_target(self):
        tr, tc = self.robot.pos
        vr, vc = self._robot_visual_pos
        dr, dc = tr - vr, tc - vc
        if abs(dr) < 0.03 and abs(dc) < 0.03:
            self._robot_visual_pos = [float(tr), float(tc)]
            self._robot_anim_job = None
            self._draw_robot()
            return
        self._robot_visual_pos = [vr + dr * 0.35, vc + dc * 0.35]
        self._draw_robot()
        self._robot_anim_job = self.root.after(16, self._animate_robot_to_target)

    def _manual_robot_step(self, action, ru_cmd: str):
        action()
        if self._robot_anim_job is None:
            self._animate_robot_to_target()
        if self._record_moves:
            cur = self.editor.get("1.0", "end-1c")
            sep = "" if not cur or cur.endswith("\n") else "\n"
            self.editor.insert(tk.END, f"{sep}{ru_cmd}\n")
            self._on_editor_change()
        return "break"

    def reset_robot_level(self):
        self.robot.load_level(self.robot.level_idx)
        self._robot_visual_pos = [float(self.robot.pos[0]), float(self.robot.pos[1])]
        self._draw_robot()

    def _on_level_change(self, _event=None):
        idx = [l["title"] for l in ROBOT_LEVELS].index(self.level_var.get())
        self.robot.load_level(idx)
        self._robot_visual_pos = [float(self.robot.pos[0]), float(self.robot.pos[1])]
        self.robot_hint_lbl.configure(text=ROBOT_LEVELS[idx]["hint"])
        self._draw_robot()

    def check_robot_level(self):
        ok, msg = self.robot.is_solved()
        self._append_output(f"[Робот] {msg}\n", "ok" if ok else "hint")

    def _refresh_task_ui(self):
        task = TASKS[self.task_idx]
        self.task_lbl.configure(text=f"{task['title']}\n{task['desc']}")

    def load_task_starter(self):
        self.editor.delete("1.0", tk.END)
        self.editor.insert("1.0", TASKS[self.task_idx]["starter"])
        self._on_editor_change()

    def next_task(self):
        self.task_idx = (self.task_idx + 1) % len(TASKS)
        self._refresh_task_ui()
        self.load_task_starter()

    def check_task_output(self):
        expected = TASKS[self.task_idx]["expected"].strip()
        lines = self.output.get("1.0", "end-1c").split("--- Запуск ---")
        last = lines[-1].strip() if lines else ""
        self._append_output("[Задачи] Верно!\n" if last == expected else f"[Задачи] Ожидалось:\n{expected}\n", "ok" if last == expected else "hint")

    def _append_output(self, text: str, tag: str | None = None):
        self.output.insert(tk.END, text, tag) if tag else self.output.insert(tk.END, text)
        self.output.see(tk.END)

    def clear_output(self):
        self.output.delete("1.0", tk.END)

    def stop_code(self):
        self._stop_flag = True
        self._input_prompt_active = False
        self._input_done_event.set()
        self.status_var.set("Остановлено пользователем")

    def _prepare_prompt_ui(self, prompt: str):
        cur = self.output.get("1.0", "end-1c")
        if cur and not cur.endswith("\n"):
            self._append_output("\n")
        if prompt:
            text = str(prompt)
            self._append_output(text if text.endswith("\n") else text + "\n")
        self._append_output(">>> ", "prompt")
        self._input_start_index = self.output.index("end-1c")
        self.output.focus_set()

    def _console_input(self, prompt: str = "") -> str:
        self._input_done_event.clear()
        self._input_value = None
        self._input_prompt_active = True
        self.root.after(0, self._prepare_prompt_ui, prompt)
        while not self._input_done_event.is_set() and not self._stop_flag:
            self._input_done_event.wait(timeout=0.05)
        return self._input_value or ""

    def _on_output_return(self, _event):
        if not self._input_prompt_active:
            return
        value = self.output.get(self._input_start_index, "end-1c")
        self._append_output("\n")
        self._input_prompt_active = False
        self._input_value = value
        self._input_done_event.set()
        return "break"

    def _make_env(self):
        return {
            "__name__": "__main__",
            "input": self._console_input,
            "robot_right": self.robot.right,
            "robot_left": self.robot.left,
            "robot_up": self.robot.up,
            "robot_down": self.robot.down,
            "robot_paint": self.robot.paint,
            "robot_wall_right": lambda: self.robot.wall_at(0, 1),
            "robot_wall_left": lambda: self.robot.wall_at(0, -1),
            "robot_wall_up": lambda: self.robot.wall_at(-1, 0),
            "robot_wall_down": lambda: self.robot.wall_at(1, 0),
        }

    def run_code_threaded(self):
        if self._is_running:
            self.status_var.set("Программа уже выполняется — нажми «Стоп»")
            return
        self._is_running = True
        self._hide_autocomplete()
        self.robot.load_level(self.robot.level_idx)
        self._robot_visual_pos = [float(self.robot.pos[0]), float(self.robot.pos[1])]
        self._stop_flag = False
        self._input_prompt_active = False
        self._input_done_event.clear()
        py_code = translate_rupy_to_python(self.editor.get("1.0", "end-1c"))
        self._refresh_preview()
        self._append_output("\n--- Запуск ---\n", "prompt")
        self.status_var.set("Выполняется...")

        def worker():
            buf = _LiveStdout(lambda s: self.root.after(0, self._append_output, s))
            old_stdout = sys.stdout
            sys.stdout = buf
            env = self._make_env()
            err = None
            try:
                def trace(_frame, _event, _arg):
                    if self._stop_flag:
                        raise InterruptedError("Остановлено пользователем")
                    return trace
                sys.settrace(trace)
                exec(py_code, env)
            except Exception as exc:
                err = exc
            finally:
                sys.settrace(None)
                sys.stdout = old_stdout
            self.root.after(0, self._finish_run, err, env)

        threading.Thread(target=worker, daemon=True).start()

    def _finish_run(self, err: Exception | None, env: dict):
        self._is_running = False
        self._robot_visual_pos = [float(self.robot.pos[0]), float(self.robot.pos[1])]
        self._draw_robot()
        self._render_vars(env)
        if err is None:
            self.status_var.set("Готово • Без ошибок")
        else:
            self._append_output(f"{type(err).__name__}: {err}\n", "err")
            self._append_output(friendly_error_hint(err) + "\n", "hint")
            self.status_var.set(f"Ошибка: {type(err).__name__}")

    def step_code(self):
        # Шаг выполняется на уровне верхнеуровневых конструкций Python.
        # Поэтому цикл или условие не разрываются на отдельные строки.
        if not self._step_lines:
            self.robot.load_level(self.robot.level_idx)
            py_code = translate_rupy_to_python(self.editor.get("1.0", "end-1c"))
            try:
                tree = ast.parse(py_code or "pass")
                self._step_lines = []
                for node in tree.body:
                    segment = ast.get_source_segment(py_code, node) or node.__class__.__name__
                    module = ast.Module(body=[node], type_ignores=[])
                    ast.fix_missing_locations(module)
                    self._step_lines.append((compile(module, "<RuPy step>", "exec"), segment.splitlines()[0]))
            except (SyntaxError, IndentationError) as exc:
                self._append_output(f"{type(exc).__name__}: {exc}\\n", "err")
                self._step_lines = []
                return
            self._step_idx = 0
            self._step_env = self._make_env()
            self._append_output("\\n--- Пошаговый режим ---\\n", "prompt")
        if self._step_idx >= len(self._step_lines):
            self._append_output("[Шаг] Конец программы.\\n", "ok")
            self._step_lines = []
            return
        code_obj, description = self._step_lines[self._step_idx]
        self._step_idx += 1
        buf = io.StringIO()
        old_stdout = sys.stdout
        sys.stdout = buf
        try:
            exec(code_obj, self._step_env)
            if buf.getvalue():
                self._append_output(buf.getvalue())
            self.status_var.set(f"Шаг {self._step_idx}/{len(self._step_lines)}: {description}")
        except Exception as exc:
            self._append_output(f"{type(exc).__name__}: {exc}\\n", "err")
            self._step_lines = []
        finally:
            sys.stdout = old_stdout
        self._draw_robot()
        self._render_vars(self._step_env)

    def _render_vars(self, env: dict):
        skip = {"__name__", "input"} | set(self._make_env().keys())
        items = [(k, repr(v)) for k, v in env.items() if k not in skip and not k.startswith("__")]
        self.vars_box.configure(state=tk.NORMAL)
        self.vars_box.delete("1.0", tk.END)
        self.vars_box.insert("1.0", "\n".join(f"{k} = {v}" for k, v in items) or "(пока пусто)")
        self.vars_box.configure(state=tk.DISABLED)

    def export_python(self):
        path = filedialog.asksaveasfilename(defaultextension=".py", filetypes=[("Python", "*.py")])
        if not path:
            return
        py_code = translate_rupy_to_python(self.editor.get("1.0", "end-1c"))
        with open(path, "w", encoding="utf-8") as f:
            f.write(py_code)
        self.status_var.set(f"Экспортировано: {os.path.basename(path)}")

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=[("Python / RuPy", "*.py *.pyw *.rupy"), ("Все файлы", "*.*")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8-sig") as f:
                content = f.read()
        except (OSError, UnicodeError) as exc:
            from tkinter import messagebox
            messagebox.showerror("Не удалось открыть файл", str(exc), parent=self.root)
            return
        self.current_file = path
        self.file_label.configure(text=f"• {os.path.basename(path)}")
        self.editor_tab.configure(text=f"●  {os.path.basename(path)}")
        self.breadcrumb.configure(text=f"{os.path.dirname(path)}  ›  {os.path.basename(path)}")
        self.editor.delete("1.0", tk.END)
        self.editor.insert("1.0", content)
        self._dirty = False
        self._update_title_dirty()
        self._on_editor_change()

    def save_file(self):
        default_ext = ".py" if (self.current_file and self.current_file.endswith(".py")) else ".rupy"
        path = self.current_file or filedialog.asksaveasfilename(
            defaultextension=default_ext,
            filetypes=[("RuPy файлы", "*.rupy"), ("Python файлы", "*.py")],
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.editor.get("1.0", "end-1c"))
        except OSError as exc:
            from tkinter import messagebox
            messagebox.showerror("Не удалось сохранить файл", str(exc), parent=self.root)
            return
        self.current_file = path
        self.file_label.configure(text=f"• {os.path.basename(path)}")
        self.editor_tab.configure(text=f"●  {os.path.basename(path)}")
        self.breadcrumb.configure(text=f"{os.path.dirname(path)}  ›  {os.path.basename(path)}")
        self._dirty = False
        self._update_title_dirty()
        self.status_var.set(f"Сохранено: {os.path.basename(path)}")

    def show_dictionary(self):
        t = DEFAULT_THEME
        win = tk.Toplevel(self.root)
        win.title("Словарь и тутор RuPy 1.1")
        win.geometry("640x560")
        win.configure(bg=t["bg"])

        top = tk.Frame(win, bg=t["panel"], padx=10, pady=8)
        top.pack(fill=tk.X)
        tk.Label(top, text="Поиск:", bg=t["panel"], fg=t["subtext"], font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=(0, 6))
        query_var = tk.StringVar()
        search_entry = tk.Entry(top, textvariable=query_var, bg=t["surface0"], fg=t["text"], insertbackground=t["text"], relief=tk.FLAT, font=("Consolas", 10))
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=4, padx=(0, 6))
        search_entry.focus_set()
        clear_btn = tk.Button(top, text="✕", bg=t["surface0"], fg=t["subtext"], relief=tk.FLAT, bd=0, padx=10, pady=3)
        clear_btn.pack(side=tk.LEFT)

        nb = ttk.Notebook(win)
        nb.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)
        dict_page = tk.Frame(nb, bg=t["mantle"])
        tutor_page = tk.Frame(nb, bg=t["mantle"])
        nb.add(dict_page, text="Словарь")
        nb.add(tutor_page, text="Тутор")

        def make_text(parent):
            sb = ttk.Scrollbar(parent, orient=tk.VERTICAL)
            sb.pack(side=tk.RIGHT, fill=tk.Y)
            txt = tk.Text(parent, font=("Consolas", 10), padx=12, pady=10, bg=t["mantle"], fg=t["text"], relief=tk.FLAT, bd=0, borderwidth=0, highlightthickness=0, wrap=tk.WORD, yscrollcommand=sb.set)
            txt.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            sb.configure(command=txt.yview)
            return txt

        dict_txt = make_text(dict_page)
        tutor_txt = make_text(tutor_page)

        sections = (("Ключевые слова", KEYWORDS), ("Модули", MODULES), ("Функции", BUILTINS), ("Методы", METHODS), ("Робот", ROBOT_ALIASES), ("Цвета", COLORS))
        tutor_blocks = [
            ("Быстрый старт", "• напечатай(\"67\") или напечатать(\"Привет\")\n• спросить(\"Имя: \")"),
            ("Файлы .py", "• Открыть поддерживает .py, .pyw, .rupy\n• Экспорт .py сохраняет переведённый Python-код"),
            ("Редактор", "• Автодополнение от 2 букв (Tab/Enter)\n• Автозакрытие скобок и кавычек + умный BackSpace"),
            ("Робот", "• Стрелки/WASD — шаг, Space — закрасить()"),
        ]

        def refresh_tabs(*_args):
            q = query_var.get().strip().lower().replace("ё", "е")
            dict_txt.configure(state=tk.NORMAL)
            dict_txt.delete("1.0", tk.END)
            d_cnt = 0
            for title, dct in sections:
                matched = [(k, v) for k, v in dct.items() if not q or q in k.lower().replace("ё", "е") or q in str(v).lower().replace("ё", "е")]
                if not matched:
                    continue
                dict_txt.insert(tk.END, f"[{title}]\n")
                for k, v in matched:
                    dict_txt.insert(tk.END, f"  {k}  ->  {v}\n")
                    d_cnt += 1
                dict_txt.insert(tk.END, "\n")
            if d_cnt == 0:
                dict_txt.insert(tk.END, "Ничего не найдено.\n")
            dict_txt.configure(state=tk.DISABLED)

            tutor_txt.configure(state=tk.NORMAL)
            tutor_txt.delete("1.0", tk.END)
            t_cnt = 0
            for title, body in tutor_blocks:
                blk = f"[{title}]\n{body}\n\n"
                if not q or q in blk.lower().replace("ё", "е"):
                    tutor_txt.insert(tk.END, blk)
                    t_cnt += 1
            if t_cnt == 0:
                tutor_txt.insert(tk.END, "Совпадений нет.\n")
            tutor_txt.configure(state=tk.DISABLED)
            nb.tab(dict_page, text=f"Словарь ({d_cnt})")
            nb.tab(tutor_page, text=f"Тутор ({t_cnt})")

        clear_btn.configure(command=lambda: (query_var.set(""), search_entry.focus_set()))
        query_var.trace_add("write", refresh_tabs)
        refresh_tabs()


if __name__ == "__main__":
    root = tk.Tk()
    RuPyApp(root)
    root.mainloop()

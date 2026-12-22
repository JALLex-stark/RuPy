import io
import re
import tokenize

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

ALL_RU_WORDS = sorted(
    set(KEYWORDS) | set(MODULES) | set(BUILTINS) | set(METHODS) | set(COLORS) | set(ROBOT_ALIASES),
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
]

MODULE_ATTR_INFLECTION_RULES = [
    (r"^(?:случайн(?:ое|ое_число|ый_число|ые_числа)?|рандом(?:_?число)?)$", "randint"),
    (r"^случайн(?:ая|ой)_дроб(?:ь|и)?$", "uniform"),
    (r"^(?:случайн(?:ый|ого)_выбор|выбр(?:ать|ал|ала|ало|али)|выбер(?:и|ите))$", "choice"),
]

def _collapse_phrases(code: str) -> str:
    code = re.sub(r"(?m)^([ 	]*)иначе\s+если(?=\s|:)", r"elif", code)
    code = re.sub(r"(?m)^([ 	]*)на\s+последок(?=\s*:)", r"finally", code)
    return code

def _match_rules(word: str, rules: list[tuple[str, str]]) -> str | None:
    norm = word.lower().replace("ё", "е")
    for pattern, py_name in rules:
        if re.fullmatch(pattern, norm):
            return py_name
    return None

def _translate_name_token(name: str, prev_was_dot: bool) -> str:
    low = name.lower()
    if prev_was_dot:
        return _match_rules(low, MODULE_ATTR_INFLECTION_RULES) or METHODS.get(low) or _match_rules(low, GLOBAL_INFLECTION_RULES) or name
    if low in WORD_MAPPING:
        return WORD_MAPPING[low]
    if low in COLORS:
        return repr(COLORS[low])
    return _match_rules(low, GLOBAL_INFLECTION_RULES) or name

def translate_rupy_to_python(code: str) -> str:
    prepared = _collapse_phrases(code)
    source = prepared if prepared.endswith("
") else prepared + "
"
    placeholders, tokens = {}, []
    prev_was_dot = False
    try:
        for tok in tokenize.generate_tokens(io.StringIO(source).readline):
            tok_type, tok_string, start, end, line = tok
            if tok_type == tokenize.NAME:
                tr = _translate_name_token(tok_string, prev_was_dot)
                if tr != tok_string:
                    ph = f"__RUPY_TOK_{len(placeholders)}__"
                    placeholders[ph] = tr
                    tok_string = ph
                prev_was_dot = False
            elif tok_type == tokenize.OP and tok_string == ".":
                prev_was_dot = True
            elif tok_type not in (tokenize.NL, tokenize.COMMENT):
                prev_was_dot = False
            tokens.append((tok_type, tok_string, start, end, line))
        translated = tokenize.untokenize(tokens)
    except (tokenize.TokenError, IndentationError):
        return prepared
    for ph, py_val in placeholders.items():
        translated = translated.replace(ph, py_val)
    if not code.endswith("
") and translated.endswith("
"):
        translated = translated[:-1]
    return translated

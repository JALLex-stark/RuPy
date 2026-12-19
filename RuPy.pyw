import os
import re
import io
import time
import contextlib
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

KEYWORDS = {
    "если": "if",
    "иначе_если": "elif",
    "иначе": "else",
    "для": "for",
    "пока": "while",
    "стоп": "break",
    "скип": "continue",
    "функция": "def",
    "деф": "def",
    "вернуть": "return",
    "ничего_не_делать": "pass",
    "проверить": "try",
    "если_упало": "except",
    "в_конце": "finally",
    "подключить": "import",
    "из": "from",
    "как": "as",
    "и": "and",
    "или": "or",
    "не": "not",
    "внутри": "in",
    "то_же": "is",
    "правда": "True",
    "ложь": "False",
    "пусто": "None",
    "шаблон": "class",
    "я": "self",
    "снести": "del",
    "ждать": "await",
    "асинк": "async",
    "отдать": "yield",
    "общий": "global",
    "проверить_условие": "assert",
    "кинуть_ошибку": "raise",
    "в_блоке": "with",
    "быстро": "lambda",
}

MODULES = {
    "рандом": "random",
    "окно": "tkinter",
    "алерты": "tkinter.messagebox",
    "диалог_файлов": "tkinter.filedialog",
    "игры_2д": "pygame",
    "аркада": "arcade",
    "черепаха": "turtle",
    "картинки": "PIL",
    "мат": "math",
    "стата": "statistics",
    "время": "time",
    "дата": "datetime",
    "жсон": "json",
    "таблица": "csv",
    "регэксп": "re",
    "хэш": "hashlib",
    "копия_мод": "copy",
    "папки": "os",
    "система": "sys",
    "путь": "pathlib",
    "сеть": "socket",
    "запросы": "requests",
    "веб_легко": "flask",
    "веб_быстро": "fastapi",
    "бд": "sqlite3",
    "парсер_хтмл": "bs4",
    "массивы": "numpy",
    "графики": "matplotlib.pyplot",
}

BUILTINS = {
    "сказать": "print",
    "вывести": "print",
    "спросить": "input",
    "проси": "input",
    "целое": "int",
    "дробь": "float",
    "строка": "str",
    "флаг": "bool",
    "список": "list",
    "словарь": "dict",
    "набор": "set",
    "пара": "tuple",
    "длина": "len",
    "сумма": "sum",
    "мин": "min",
    "макс": "max",
    "модуль": "abs",
    "круг": "round",
    "степень": "pow",
    "от_до": "range",
    "сорт": "sorted",
    "назад": "reversed",
    "с_индексами": "enumerate",
    "тип": "type",
    "файл": "open",
    "ключи": "keys",
    "значения": "values",
    "пары": "items",
    "хотя_бы_один": "any",
    "все_ок": "all",
    "сшить": "zip",
    "ко_всем": "map",
    "фильтр": "filter",
    "проверка_типа": "isinstance",
    "что_внутри": "dir",
}

METHODS = {
    "кинуть": "append",
    "выкинуть": "remove",
    "засунуть": "insert",
    "снять": "pop",
    "очистить": "clear",
    "разбить": "split",
    "склеить": "join",
    "капс": "upper",
    "мелко": "lower",
    "заменить": "replace",
    "найти": "find",
    "сколько_раз": "count",
    "подрезать": "strip",
    "сдвиг_слева": "lstrip",
    "сдвиг_справа": "rstrip",
    "старт_с": "startswith",
    "конец_на": "endswith",
    "по_строкам": "splitlines",
    "с_большой": "capitalize",
    "каждое_слово": "title",
    "по_центру": "center",
    "нули_слева": "zfill",
    "буквы_ли": "isalpha",
    "цифры_ли": "isdigit",
    "буквы_цифры_ли": "isalnum",
    "позиция": "index",
    "докинуть": "extend",
    "копия": "copy",
    "развернуть": "reverse",
    "отсортировать": "sort",
    "взять": "get",
    "обновить": "update",
    "по_умолчанию": "setdefault",
    "пересечение": "intersection",
    "объединить_множ": "union",
    "разница": "difference",
    "читать": "read",
    "читать_строку": "readline",
    "читать_строки": "readlines",
    "писать": "write",
    "писать_строки": "writelines",
    "сбросить_буфер": "flush",
    "закрыть": "close",
}

STEM_RULES = {
    r"(?:сказа(?:ть|л|ла|ло|ли|жу|жешь|жет|й|йте)|вывес(?:ти|ла|ло|ли|ти)|вывод(?:и|ит|ят))": "print",
    r"(?:спрос(?:ить|ил|ила|ило|или|и|ите|ят)|спрош(?:у)|спрашива(?:ть|л|ла|ло|й|йте)|прос(?:ить|и|ил|ила|ило|или|ите))": "input",
    r"цел(?:ое|ого|ому|ым|ом|ые)?": "int",
    r"дроб(?:ь|и|ью|ей|и)?": "float",
    r"строк(?:а|и|е|у|ой|и)?": "str",
    r"длин(?:а|ы|е|у|ой)?": "len",
    r"сумм(?:а|ы|е|у|ой)?": "sum",
    r"круг(?:а|у|ом)?": "round",
    r"модул(?:ь|я|ю|ем)?": "abs",
    r"файл(?:а|у|ом|ы|ов)?": "open",
}

MODULE_ATTR_STEMS = {
    r"рандом_число": "randint",
    r"рандом_дробь": "uniform",
    r"(?:рандом_из|выбрать|выбрал|выбрала|выбрали)": "choice",
    r"(?:перемешать|перемешал|перемешала|перемешали)": "shuffle",
    r"шанс": "random",
    r"корень": "sqrt",
    r"пауза": "sleep",
    r"сейчас": "time",
}

METHOD_STEM_RULES = {
    r"(?:кину(?:ть|л|ла|ло|ли)|кида(?:ть|л|ла|ло|ли))": "append",
    r"(?:выкину(?:ть|л|ла|ло|ли)|выкидыва(?:ть|л|ла|ло|ли))": "remove",
    r"(?:засуну(?:ть|л|ла|ло|ли)|засовыва(?:ть|л|ла|ло|ли))": "insert",
    r"(?:сня(?:ть|л|ла|ло|ли)|снима(?:ть|л|ла|ло|ли))": "pop",
    r"(?:очист(?:ить|ил|ила|ило|или)|чист(?:ить|ил|ила|ило|или))": "clear",
    r"(?:разб(?:ить|ил|ила|ило|или)|разбива(?:ть|л|ла|ло|ли))": "split",
    r"(?:скле(?:ить|ил|ила|ило|или)|склеива(?:ть|л|ла|ло|ли))": "join",
    r"(?:замен(?:ить|ил|ила|ило|или)|меня(?:ть|л|ла|ло|ли))": "replace",
}

COLORS = {
    "красный": "#ff595e",
    "красная": "#ff595e",
    "красное": "#ff595e",
    "алый": "#ff2a55",
    "оранжевый": "#ff924c",
    "жёлтый": "#ffe66d",
    "желтый": "#ffe66d",
    "зелёный": "#52b788",
    "зеленый": "#52b788",
    "зелёная": "#52b788",
    "зелёное": "#52b788",
    "салатовый": "#8ac926",
    "лаймовый": "#aacc00",
    "голубой": "#4cc9f0",
    "синий": "#3a86ff",
    "синяя": "#3a86ff",
    "синее": "#3a86ff",
    "тёмно_синий": "#0b1026",
    "темно_синий": "#0b1026",
    "фиолетовый": "#9b5de5",
    "сиреневый": "#c77dff",
    "розовый": "#ff70a6",
    "бирюзовый": "#00f5d4",
    "мятный": "#80ed99",
    "белый": "#ffffff",
    "белая": "#ffffff",
    "белое": "#ffffff",
    "чёрный": "#000000",
    "черный": "#000000",
    "чёрная": "#000000",
    "чёрное": "#000000",
    "серый": "#8d99ae",
    "тёмно_серый": "#2b2d42",
    "темно_серый": "#2b2d42",
    "светло_серый": "#edf2f4",
    "коричневый": "#8d5524",
    "золотой": "#ffd166",
    "серебряный": "#ced4da",
}

AUTO_FIX_WORDS = {
    "приет": "привет",
    "сказ": "сказать",
    "спрос": "спросить",
}

ERROR_TIPS = {
    "SyntaxError": (
        "Опечатка или не хватает знака.",
        "Проверь `:` после `если`/`иначе_если`/`для`/`пока`, скобки и кавычки.",
    ),
    "IndentationError": (
        "Сбились отступы.",
        "После `:` ставь 4 пробела и не смешивай пробелы с Tab.",
    ),
    "NameError": (
        "Неизвестное слово или переменная.",
        "Проверь опечатку или создай переменную выше.",
    ),
    "TypeError": (
        "Разные типы не стыкуются.",
        "Оберни число в `строка(...)` или текст в `целое(...)` / `дробь(...)`.",
    ),
    "ValueError": (
        "Неверное значение для типа.",
        "Проверь, что в `целое(...)` переданы цифры.",
    ),
    "ZeroDivisionError": (
        "Деление на ноль.",
        "Проверь делитель до деления.",
    ),
    "IndexError": (
        "Индекс за пределами списка.",
        "Проверь размер через `длина(...)`.",
    ),
    "KeyError": (
        "Нет такого ключа в словаре.",
        "Проверь название ключа.",
    ),
}

TUTOR_TEXT = """КАК РАБОТАЕТ RUPY — БЫСТРЫЙ ТУТОР

1. Кавычки ("..." или '...')
   • Ставятся вокруг текста: сказал("Привет")
   • Внутри кавычек можно писать русские названия цветов — они сами станут HEX:
     bg="тёмно_синий", fill="бирюзовый"
   • Ёлочные кавычки «...» редактор сам переводит в обычные.

2. Ввод в консоли (спросил / проси)
   • Команда проси("как дела?") пишет вопрос в правой консоли и ждёт ответ там же.
   • Префикс >>> нельзя стереть — пиши ответ сразу после него и жми Enter.

3. Круглые скобки (...)
   • Вызов функции или команды: сказал("ок"), проси("Имя: ")
   • Приведение типов: целое("10"), дробь("4.5"), строка(123)
   • Группировка условий в математике: (a + b) * 2

4. Квадратные скобки [...]
   • Списки: числа = [1, 2, 3]
   • Взять элемент по номеру (с 0): числа[0]
   • Срезы: числа[:2]

5. Фигурные скобки {...}
   • Словари (ключ: значение): игрок = {"hp": 100, "цвет": "красный"}
   • Множества (уникальные штуки): теги = {"игра", "тест"}

6. Двоеточие : и отступы (4 пробела)
   • После если / иначе_если / иначе / для / пока / функция ставится :
   • Внутри блока код сдвигается на 4 пробела (Enter сам добавляет отступ).
   • В словарях : отделяет ключ от значения.

7. Точка .
   • Обращение к модулю: рандом.рандом_число(1, 10)
   • Вызов метода у объекта: список.кинуть(5), текст.мелко()

8. Автодополнение как в VS Code
   • Начни писать слово (например, ск или .ки или "бир) — появится список.
   • ↑ / ↓ — выбор, Tab или Enter — подставить, Esc — закрыть.
"""


def build_autocomplete_catalog() -> list[tuple[str, str, str]]:
    items: list[tuple[str, str, str]] = []
    seen: set[str] = set()

    def add(insert_text: str, kind: str, detail: str):
        if insert_text in seen:
            return
        seen.add(insert_text)
        items.append((insert_text, kind, detail))

    for ru, py in KEYWORDS.items():
        add(ru, "ключ", py)
    for ru, py in BUILTINS.items():
        add(ru, "функция", py)
    for ru, py in MODULES.items():
        add(ru, "модуль", py)
    for ru, py in METHODS.items():
        add(f".{ru}", "метод", f".{py}")
    for ru, hx in COLORS.items():
        add(f'"{ru}"', "цвет", hx)

    for en in ("print", "input", "range", "len", "int", "float", "str", "True", "False", "None"):
        add(en, "py", en)

    return items


AUTOCOMPLETE_ITEMS = build_autocomplete_catalog()


def normalize_quotes(text: str) -> str:
    replacements = {
        "«": '"',
        "»": '"',
        "“": '"',
        "”": '"',
        "‘": "'",
        "’": "'",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text


def _translate_color_strings(code: str) -> str:
    def repl(match: re.Match) -> str:
        inner = match.group(2).strip().lower().replace(" ", "_")
        if inner in COLORS:
            return f'"{COLORS[inner]}"'
        return match.group(0)

    return re.sub(r'(["\'])([а-яА-ЯёЁ_\s-]+)\1', repl, code)


def _replace_longest_first(text: str, mapping: dict[str, str], prefix: str = "") -> str:
    for ru, en in sorted(mapping.items(), key=lambda kv: len(kv[0]), reverse=True):
        text = re.sub(rf"{prefix}\b{re.escape(ru)}\b", f"{prefix}{en}", text)
    return text


def translate_code(code: str) -> str:
    code = normalize_quotes(code)
    code = _translate_color_strings(code)
    pattern = r"('''.*?'''|\"\"\".*?\"\"\"|'[^']*'|\"[^\"]*\")"
    parts = re.split(pattern, code, flags=re.DOTALL)

    for i in range(0, len(parts), 2):
        seg = parts[i]
        seg = re.sub(r"\bиначе\s+если\b", "elif", seg)
        seg = _replace_longest_first(seg, MODULES)

        for pat, en_attr in sorted(MODULE_ATTR_STEMS.items(), key=lambda kv: len(kv[0]), reverse=True):
            seg = re.sub(rf"\.{pat}\b", f".{en_attr}", seg, flags=re.IGNORECASE)

        seg = _replace_longest_first(seg, METHODS, prefix=r"\.")
        for m_pat, en_name in sorted(METHOD_STEM_RULES.items(), key=lambda kv: len(kv[0]), reverse=True):
            seg = re.sub(rf"\.{m_pat}\b", f".{en_name}", seg, flags=re.IGNORECASE)

        seg = _replace_longest_first(seg, {**KEYWORDS, **BUILTINS})
        for k_pat, en_name in sorted(STEM_RULES.items(), key=lambda kv: len(kv[0]), reverse=True):
            seg = re.sub(rf"\b{k_pat}\b", en_name, seg, flags=re.IGNORECASE)

        parts[i] = seg

    return "".join(parts)


def explain_error(exc: Exception, line_no: int | None) -> tuple[str, str]:
    err_name = type(exc).__name__
    reason, fix = ERROR_TIPS.get(
        err_name,
        (f"Ошибка ({err_name}).", "Проверь строку ошибки и переменные."),
    )
    where = f"строка {line_no}" if line_no else "строка ?"
    return f"{err_name} ({where}): {exc}", f"{reason} {fix}"


class _ConsoleStream(io.TextIOBase):
    def __init__(self, ide: "RussianPythonIDE"):
        super().__init__()
        self.ide = ide

    def write(self, s: str) -> int:
        if not s:
            return 0
        self.ide.append_output(s)
        return len(s)

    def flush(self) -> None:
        pass


class RussianPythonIDE:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.configure(bg="#181818")

        self.is_fullscreen = False
        self.error_count = 0
        self.current_file: str | None = None
        self.is_dirty = False
        self.search_matches: list[tuple[str, str]] = []
        self.search_index = -1
        self.find_bar: tk.Frame | None = None
        self.err_win: tk.Toplevel | None = None
        self.err_win_text: scrolledtext.ScrolledText | None = None
        self.dict_win: tk.Toplevel | None = None
        self.error_line_map: dict[str, int] = {}

        self.ac_win: tk.Toplevel | None = None
        self.ac_list: tk.Listbox | None = None
        self.ac_candidates: list[tuple[str, str, str]] = []
        self.ac_prefix_start: str = ""

        # Состояние встроенного ввода >>> в консоли вывода
        self.waiting_input = False
        self.input_var = tk.StringVar()
        self.input_locked_index: str | None = None

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.after(50, self.maximize_window)

        self.toolbar = tk.Frame(root, bg="#202020", padx=6, pady=4)
        self.toolbar.pack(fill=tk.X)

        btn = {"bg": "#2c2c2c", "fg": "#e5e7eb", "relief": tk.FLAT, "padx": 8, "pady": 2, "font": ("Segoe UI", 9)}
        tk.Button(self.toolbar, text="▶ F5", bg="#0e639c", fg="#ffffff", relief=tk.FLAT, padx=10, pady=2, font=("Segoe UI", 9, "bold"), command=self.run_code).pack(side=tk.LEFT)
        tk.Button(self.toolbar, text="Открыть", command=self.open_file, **btn).pack(side=tk.LEFT, padx=(6, 2))
        tk.Button(self.toolbar, text="Сохранить", command=self.save_file, **btn).pack(side=tk.LEFT, padx=2)
        tk.Button(self.toolbar, text="Экспорт", command=self.export_code_file, **btn).pack(side=tk.LEFT, padx=2)
        tk.Button(self.toolbar, text="Поиск", command=lambda: self.open_find_bar(False), **btn).pack(side=tk.LEFT, padx=(8, 2))
        tk.Button(self.toolbar, text="Замена", command=lambda: self.open_find_bar(True), **btn).pack(side=tk.LEFT, padx=2)
        tk.Button(self.toolbar, text="Словарь", command=self.show_dictionary_window, **btn).pack(side=tk.LEFT, padx=(8, 2))
        tk.Button(self.toolbar, text="Python", command=self.show_python_preview, **btn).pack(side=tk.LEFT, padx=2)
        tk.Button(self.toolbar, text="Ошибки", command=self.show_errors_window, **btn).pack(side=tk.LEFT, padx=2)
        tk.Button(self.toolbar, text="F11", command=self.toggle_fullscreen, **btn).pack(side=tk.LEFT, padx=2)

        self.status_lbl = tk.Label(self.toolbar, text="0 мс", bg="#202020", fg="#9cdcfe", font=("Consolas", 9))
        self.status_lbl.pack(side=tk.RIGHT, padx=6)
        self.err_badge = tk.Label(self.toolbar, text="0 ош.", bg="#202020", fg="#f48771", font=("Consolas", 9))
        self.err_badge.pack(side=tk.RIGHT, padx=6)

        self.panes = tk.PanedWindow(root, orient=tk.HORIZONTAL, sashrelief=tk.FLAT, bg="#2a2a2a", sashwidth=3)
        self.panes.pack(fill=tk.BOTH, expand=True)

        left_frame = tk.Frame(self.panes, bg="#181818")
        right_frame = tk.Frame(self.panes, bg="#181818")
        self.panes.add(left_frame, stretch="always", width=920)
        self.panes.add(right_frame, stretch="always", width=450)

        editor_wrap = tk.Frame(left_frame, bg="#181818")
        editor_wrap.pack(fill=tk.BOTH, expand=True)

        self.line_numbers = tk.Text(
            editor_wrap, width=4, bg="#141414", fg="#666666",
            font=("Consolas", 13), state=tk.DISABLED, relief=tk.FLAT,
            padx=6, pady=8, takefocus=0
        )
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)

        self.editor = scrolledtext.ScrolledText(
            editor_wrap, bg="#181818", fg="#dcdcdc", insertbackground="#ffffff",
            font=("Consolas", 13), undo=True, relief=tk.FLAT, padx=8, pady=8
        )
        self.editor.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._setup_tags()
        self._bind_events()

        self.output = scrolledtext.ScrolledText(
            right_frame, height=12, bg="#121212", fg="#d4d4d4",
            insertbackground="#ffffff", font=("Consolas", 11),
            state=tk.DISABLED, relief=tk.FLAT, padx=8, pady=8
        )
        self.output.pack(fill=tk.BOTH, expand=True)
        self.output.tag_configure("prompt_prefix", foreground="#569cd6")
        self.output.tag_configure("user_input", foreground="#ffffff")
        self._bind_console_input()

        tk.Frame(right_frame, bg="#2a2a2a", height=1).pack(fill=tk.X)

        self.errors_box = scrolledtext.ScrolledText(
            right_frame, height=12, bg="#171212", fg="#f2c4be",
            font=("Consolas", 10), state=tk.DISABLED, relief=tk.FLAT, padx=8, pady=8
        )
        self.errors_box.pack(fill=tk.BOTH, expand=True)
        self.errors_box.bind("<ButtonRelease-1>", self.on_error_click)

        self.bottom = tk.Frame(root, bg="#202020", padx=8, pady=2)
        self.bottom.pack(fill=tk.X)
        self.cursor_lbl = tk.Label(self.bottom, text="1:1", bg="#202020", fg="#888888", font=("Consolas", 9))
        self.cursor_lbl.pack(side=tk.LEFT)
        self.file_lbl = tk.Label(self.bottom, text="безымянный.rupy", bg="#202020", fg="#888888", font=("Consolas", 9))
        self.file_lbl.pack(side=tk.RIGHT)

        self.sync_line_numbers()
        self.update_cursor_lbl()
        self.is_dirty = False
        self.update_title()

    def _bind_console_input(self):
        self.output.bind("<Key>", self._on_console_key)
        self.output.bind("<BackSpace>", self._on_console_backspace)
        self.output.bind("<Delete>", self._on_console_delete)
        self.output.bind("<Return>", self._on_console_return)
        self.output.bind("<Control-a>", self._on_console_select_all)
        self.output.bind("<Control-A>", self._on_console_select_all)
        self.output.bind("<ButtonRelease-1>", self._clamp_console_cursor)

    def _clamp_console_cursor(self, event=None):
        if not self.waiting_input or not self.input_locked_index:
            return
        if self.output.compare(tk.INSERT, "<", self.input_locked_index):
            self.output.mark_set(tk.INSERT, tk.END)

    def _on_console_key(self, event):
        if not self.waiting_input:
            return "break"
        # Разрешаем навигацию и копирование
        if event.keysym in ("Left", "Right", "Up", "Down", "Home", "End", "Shift_L", "Shift_R", "Control_L", "Control_R"):
            if event.keysym == "Home":
                self.output.mark_set(tk.INSERT, self.input_locked_index)
                return "break"
            return
        if event.state & 0x4 and event.keysym.lower() in ("c", "a"):
            return
        if not event.char or not event.char.isprintable():
            return "break"

        self._clamp_console_cursor()
        # Если выделение задевает защищённый >>> — сжимаем его до границы ввода
        try:
            sel_first = self.output.index("sel.first")
            sel_last = self.output.index("sel.last")
            if self.output.compare(sel_first, "<", self.input_locked_index):
                if self.output.compare(sel_last, "<=", self.input_locked_index):
                    self.output.tag_remove("sel", "1.0", tk.END)
                    self.output.mark_set(tk.INSERT, tk.END)
                else:
                    self.output.tag_remove("sel", "1.0", tk.END)
                    self.output.tag_add("sel", self.input_locked_index, sel_last)
        except tk.TclError:
            pass

    def _on_console_backspace(self, event):
        if not self.waiting_input or not self.input_locked_index:
            return "break"
        try:
            sel_first = self.output.index("sel.first")
            sel_last = self.output.index("sel.last")
            if self.output.compare(sel_first, "<", self.input_locked_index):
                if self.output.compare(sel_last, "<=", self.input_locked_index):
                    return "break"
                self.output.delete(self.input_locked_index, sel_last)
                return "break"
            self.output.delete(sel_first, sel_last)
            return "break"
        except tk.TclError:
            pass

        if self.output.compare(tk.INSERT, "<=", self.input_locked_index):
            self.output.mark_set(tk.INSERT, self.input_locked_index)
            return "break"
        return None

    def _on_console_delete(self, event):
        if not self.waiting_input or not self.input_locked_index:
            return "break"
        try:
            sel_first = self.output.index("sel.first")
            sel_last = self.output.index("sel.last")
            if self.output.compare(sel_first, "<", self.input_locked_index):
                if self.output.compare(sel_last, "<=", self.input_locked_index):
                    return "break"
                self.output.delete(self.input_locked_index, sel_last)
                return "break"
            self.output.delete(sel_first, sel_last)
            return "break"
        except tk.TclError:
            pass
        if self.output.compare(tk.INSERT, "<", self.input_locked_index):
            return "break"
        return None

    def _on_console_select_all(self, event):
        if not self.waiting_input or not self.input_locked_index:
            return "break"
        self.output.tag_remove("sel", "1.0", tk.END)
        self.output.tag_add("sel", self.input_locked_index, tk.END)
        return "break"

    def _on_console_return(self, event):
        if not self.waiting_input or not self.input_locked_index:
            return "break"
        user_text = self.output.get(self.input_locked_index, "end-1c")
        self.output.insert(tk.END, "\n")
        self.output.see(tk.END)
        self.output.config(state=tk.DISABLED)
        self.waiting_input = False
        self.input_locked_index = None
        self.input_var.set(user_text)
        return "break"

    def append_output(self, text: str):
        self.output.config(state=tk.NORMAL)
        self.output.insert(tk.END, text)
        self.output.see(tk.END)
        if not self.waiting_input:
            self.output.config(state=tk.DISABLED)

    def console_input(self, prompt: str = "") -> str:
        if prompt:
            self.append_output(str(prompt))
            if not str(prompt).endswith("\n"):
                self.append_output("\n")

        self.output.config(state=tk.NORMAL)
        self.output.insert(tk.END, ">>> ", "prompt_prefix")
        self.output.mark_set("input_start", "end-1c")
        self.output.mark_gravity("input_start", tk.LEFT)
        self.input_locked_index = self.output.index("input_start")
        self.output.mark_set(tk.INSERT, tk.END)
        self.output.see(tk.END)
        self.output.focus_set()

        self.waiting_input = True
        self.input_var.set("")
        self.output.wait_variable(self.input_var)
        return self.input_var.get()

    def _setup_tags(self):
        self.editor.tag_configure("keyword", foreground="#569cd6")
        self.editor.tag_configure("module", foreground="#4ec9b0")
        self.editor.tag_configure("builtin", foreground="#dcdcaa")
        self.editor.tag_configure("method", foreground="#4fc1ff")
        self.editor.tag_configure("color", foreground="#f1fa8c")
        self.editor.tag_configure("string", foreground="#ce9178")
        self.editor.tag_configure("number", foreground="#b5cea8")
        self.editor.tag_configure("comment", foreground="#6a9955")
        self.editor.tag_configure("error_line", background="#4b1818")
        self.editor.tag_configure("search_hit", background="#3a4452", foreground="#ffffff")
        self.editor.tag_configure("search_current", background="#b87314", foreground="#ffffff")

    def _bind_events(self):
        self.editor.bind("<KeyRelease>", self.on_key_release)
        self.editor.bind("<ButtonRelease-1>", self.on_editor_click)
        self.editor.bind("<MouseWheel>", lambda e: (self.hide_autocomplete(), self.root.after(10, self.sync_line_numbers)))
        self.editor.bind("<Tab>", self.on_tab)
        self.editor.bind("<Up>", self.on_ac_move_up)
        self.editor.bind("<Down>", self.on_ac_move_down)
        self.editor.bind("<Escape>", self.on_ac_escape)
        self.editor.bind("<space>", self.on_space)
        self.editor.bind("<Return>", self.on_return, add="+")
        self.editor.bind("<BackSpace>", self.on_backspace, add="+")
        self.editor.bind(":", self.on_colon, add="+")
        self.editor.bind("<<Modified>>", self.on_editor_modified, add="+")

        for opener, closer in (("(", ")"), ("[", "]"), ("{", "}"), ('"', '"'), ("'", "'"), ("«", "»")):
            self.editor.bind(opener, lambda e, o=opener, c=closer: self.on_pair_open(o, c), add="+")

        self.root.bind("<F5>", lambda e: self.run_code())
        self.root.bind("<F11>", lambda e: self.toggle_fullscreen())
        self.root.bind("<Escape>", lambda e: self.exit_fullscreen())
        self.root.bind("<Control-s>", lambda e: self.save_file())
        self.root.bind("<Control-S>", lambda e: self.save_file_as())
        self.root.bind("<Control-o>", lambda e: self.open_file())
        self.root.bind("<Control-f>", lambda e: self.open_find_bar(False))
        self.root.bind("<Control-h>", lambda e: self.open_find_bar(True))

    def on_editor_click(self, event=None):
        self.hide_autocomplete()
        self.update_cursor_lbl()

    def _is_autocomplete_open(self) -> bool:
        return bool(self.ac_win and self.ac_win.winfo_exists() and self.ac_list and self.ac_list.winfo_exists())

    def hide_autocomplete(self):
        if self.ac_win and self.ac_win.winfo_exists():
            self.ac_win.destroy()
        self.ac_win = None
        self.ac_list = None
        self.ac_candidates = []
        self.ac_prefix_start = ""

    def _collect_local_words(self, current_word: str) -> list[tuple[str, str, str]]:
        code = self.editor.get("1.0", "end-1c")
        words = set(re.findall(r"[a-zA-Zа-яА-ЯёЁ_]{2,}", code))
        out: list[tuple[str, str, str]] = []
        for w in sorted(words):
            if w != current_word:
                out.append((w, "код", "из файла"))
        return out

    def _get_current_prefix(self) -> tuple[str, str] | None:
        cursor = self.editor.index(tk.INSERT)
        line_start = f"{cursor.split('.')[0]}.0"
        line_text = self.editor.get(line_start, cursor)

        m_color = re.search(r'(["\'])[а-яА-ЯёЁ_\s-]{1,24}$', line_text)
        if m_color:
            prefix = m_color.group(0)
            start_idx = f"{cursor} - {len(prefix)}c"
            return prefix, start_idx

        m_dot = re.search(r"\.[a-zA-Zа-яА-ЯёЁ_]*$", line_text)
        if m_dot:
            prefix = m_dot.group(0)
            start_idx = f"{cursor} - {len(prefix)}c"
            return prefix, start_idx

        m_word = re.search(r"[a-zA-Zа-яА-ЯёЁ_]{2,}$", line_text)
        if m_word:
            prefix = m_word.group(0)
            start_idx = f"{cursor} - {len(prefix)}c"
            return prefix, start_idx

        return None

    def update_autocomplete(self):
        info = self._get_current_prefix()
        if not info:
            self.hide_autocomplete()
            return

        prefix, start_idx = info
        low = prefix.lower()

        pool = list(AUTOCOMPLETE_ITEMS)
        if not prefix.startswith((".", '"', "'")):
            pool.extend(self._collect_local_words(prefix))

        starts = [it for it in pool if it[0].lower().startswith(low) and it[0].lower() != low]
        contains = [it for it in pool if low in it[0].lower() and it not in starts and it[0].lower() != low]
        candidates = (starts + contains)[:12]

        if not candidates:
            self.hide_autocomplete()
            return

        self.ac_candidates = candidates
        self.ac_prefix_start = start_idx

        bbox = self.editor.bbox(tk.INSERT)
        if not bbox:
            self.hide_autocomplete()
            return
        bx, by, _, bh = bbox
        root_x = self.editor.winfo_rootx() + bx
        root_y = self.editor.winfo_rooty() + by + bh + 2

        if not self._is_autocomplete_open():
            win = tk.Toplevel(self.root)
            win.wm_overrideredirect(True)
            win.configure(bg="#2b2b2b", padx=1, pady=1)
            lb = tk.Listbox(
                win, bg="#1f1f1f", fg="#e5e7eb", selectbackground="#0e639c",
                selectforeground="#ffffff", font=("Consolas", 11), activestyle="none",
                relief=tk.FLAT, highlightthickness=0, width=38, height=min(len(candidates), 8)
            )
            lb.pack(fill=tk.BOTH, expand=True)
            lb.bind("<Double-Button-1>", lambda e: self.accept_autocomplete())
            self.ac_win = win
            self.ac_list = lb

        self.ac_list.delete(0, tk.END)
        for ins, kind, detail in candidates:
            self.ac_list.insert(tk.END, f" {ins:<20} {kind:<8} {detail}")
        self.ac_list.config(height=min(len(candidates), 8))
        self.ac_list.selection_clear(0, tk.END)
        self.ac_list.selection_set(0)
        self.ac_list.activate(0)
        self.ac_win.geometry(f"+{root_x}+{root_y}")

    def accept_autocomplete(self) -> bool:
        if not self._is_autocomplete_open() or not self.ac_candidates:
            return False
        sel = self.ac_list.curselection()
        idx = sel[0] if sel else 0
        chosen, kind, _ = self.ac_candidates[idx]
        cursor = self.editor.index(tk.INSERT)

        self.editor.delete(self.ac_prefix_start, cursor)
        if kind == "цвет":
            before = self.editor.get(f"{self.ac_prefix_start}-1c", self.ac_prefix_start)
            insert_val = chosen[1:] if before in ('"', "'") else chosen
            self.editor.insert(self.ac_prefix_start, insert_val)
        else:
            self.editor.insert(self.ac_prefix_start, chosen)

        self.hide_autocomplete()
        self.highlight_syntax()
        self.sync_line_numbers()
        self.update_cursor_lbl()
        return True

    def on_tab(self, event):
        if self.accept_autocomplete():
            return "break"
        self.editor.insert(tk.INSERT, "    ")
        self.highlight_syntax()
        return "break"

    def on_ac_move_up(self, event):
        if not self._is_autocomplete_open():
            return
        cur = self.ac_list.curselection()
        idx = (cur[0] - 1) % len(self.ac_candidates) if cur else 0
        self.ac_list.selection_clear(0, tk.END)
        self.ac_list.selection_set(idx)
        self.ac_list.see(idx)
        return "break"

    def on_ac_move_down(self, event):
        if not self._is_autocomplete_open():
            return
        cur = self.ac_list.curselection()
        idx = (cur[0] + 1) % len(self.ac_candidates) if cur else 0
        self.ac_list.selection_clear(0, tk.END)
        self.ac_list.selection_set(idx)
        self.ac_list.see(idx)
        return "break"

    def on_ac_escape(self, event):
        if self._is_autocomplete_open():
            self.hide_autocomplete()
            return "break"

    def maximize_window(self):
        try:
            self.root.state("zoomed")
        except tk.TclError:
            w, h = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
            self.root.geometry(f"{w}x{h}+0+0")

    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        self.root.attributes("-fullscreen", self.is_fullscreen)
        if not self.is_fullscreen:
            self.maximize_window()

    def exit_fullscreen(self):
        if self.is_fullscreen:
            self.is_fullscreen = False
            self.root.attributes("-fullscreen", False)
            self.maximize_window()

    def update_title(self):
        name = os.path.basename(self.current_file) if self.current_file else "безымянный.rupy"
        star = "*" if self.is_dirty else ""
        self.root.title(f"RuPy — {name}{star}")
        self.file_lbl.config(text=f"{name}{star}")

    def update_cursor_lbl(self):
        row, col = self.editor.index(tk.INSERT).split(".")
        self.cursor_lbl.config(text=f"{row}:{int(col) + 1}")

    def on_editor_modified(self, event=None):
        if self.editor.edit_modified():
            self.is_dirty = True
            self.update_title()
            self.editor.edit_modified(False)

    def sync_line_numbers(self):
        line_count = int(self.editor.index("end-1c").split(".")[0])
        nums = "\n".join(str(i) for i in range(1, line_count + 1))
        self.line_numbers.config(state=tk.NORMAL)
        self.line_numbers.delete("1.0", tk.END)
        self.line_numbers.insert("1.0", nums)
        self.line_numbers.yview_moveto(self.editor.yview()[0])
        self.line_numbers.config(state=tk.DISABLED)

    def highlight_syntax(self):
        code = self.editor.get("1.0", "end-1c")
        for tag in ("keyword", "module", "builtin", "method", "color", "string", "number", "comment"):
            self.editor.tag_remove(tag, "1.0", tk.END)

        for m in re.finditer(r"#[^\n]*", code):
            self._apply_tag("comment", m.start(), m.end())

        str_pat = r"('''.*?'''|\"\"\".*?\"\"\"|«[^»]*»|\"[^\"]*\"|'[^']*')"
        for m in re.finditer(str_pat, code, flags=re.DOTALL):
            inner = m.group(0)[1:-1].strip().lower().replace(" ", "_")
            tag = "color" if inner in COLORS else "string"
            self._apply_tag(tag, m.start(), m.end())

        for m in re.finditer(r"\b\d+(?:\.\d+)?\b", code):
            self._apply_tag("number", m.start(), m.end())

        for ru_m in MODULES:
            for m in re.finditer(rf"\b{re.escape(ru_m)}\b", code):
                self._apply_tag("module", m.start(), m.end())

        for ru_m in METHODS:
            for m in re.finditer(rf"\.{re.escape(ru_m)}\b", code):
                self._apply_tag("method", m.start() + 1, m.end())
        for m_pat in METHOD_STEM_RULES:
            for m in re.finditer(rf"\.{m_pat}\b", code, flags=re.IGNORECASE):
                self._apply_tag("method", m.start() + 1, m.end())

        for m in re.finditer(r"\bиначе\s+если\b", code):
            self._apply_tag("keyword", m.start(), m.end())
        for ru_k in KEYWORDS:
            for m in re.finditer(rf"\b{re.escape(ru_k)}\b", code):
                self._apply_tag("keyword", m.start(), m.end())

        for ru_b in BUILTINS:
            for m in re.finditer(rf"\b{re.escape(ru_b)}\b", code):
                self._apply_tag("builtin", m.start(), m.end())
        for k_pat in STEM_RULES:
            for m in re.finditer(rf"\b{k_pat}\b", code, flags=re.IGNORECASE):
                self._apply_tag("builtin", m.start(), m.end())

    def _apply_tag(self, tag: str, start: int, end: int):
        self.editor.tag_add(tag, f"1.0+{start}c", f"1.0+{end}c")

    def on_space(self, event):
        self.hide_autocomplete()
        cursor = self.editor.index(tk.INSERT)
        line_start = f"{cursor.split('.')[0]}.0"
        line_text = self.editor.get(line_start, cursor)
        m = re.search(r"([а-яА-ЯёЁ_]+)$", line_text)
        if m:
            word = m.group(1).lower()
            if word in AUTO_FIX_WORDS:
                start_idx = f"{cursor} - {len(word)}c"
                self.editor.delete(start_idx, cursor)
                self.editor.insert(tk.INSERT, AUTO_FIX_WORDS[word])
                self.highlight_syntax()

    def on_colon(self, event):
        self.hide_autocomplete()
        cursor = self.editor.index(tk.INSERT)
        line_num = cursor.split(".")[0]
        line_text = self.editor.get(f"{line_num}.0", cursor)
        if line_text.endswith(":"):
            return "break"
        self.editor.insert(tk.INSERT, ":")
        self.highlight_syntax()
        return "break"

    def on_pair_open(self, opener: str, closer: str):
        if opener == closer:
            next_ch = self.editor.get(tk.INSERT, f"{tk.INSERT}+1c")
            if next_ch == closer:
                self.editor.mark_set(tk.INSERT, f"{tk.INSERT}+1c")
                return "break"
        self.editor.insert(tk.INSERT, opener + closer)
        self.editor.mark_set(tk.INSERT, f"{tk.INSERT}-1c")
        self.highlight_syntax()
        if opener in ('"', "'", "«"):
            self.update_autocomplete()
        return "break"

    def on_return(self, event):
        if self._is_autocomplete_open():
            self.accept_autocomplete()
            return "break"

        cursor = self.editor.index(tk.INSERT)
        line_num = int(cursor.split(".")[0])
        line_text = self.editor.get(f"{line_num}.0", cursor)
        indent = re.match(r"^[ \t]*", line_text).group(0)

        stripped = line_text.strip()
        if re.match(r"^(если|иначе_если|иначе|для|пока|функция|деф)\b", stripped) and not stripped.endswith(":"):
            self.editor.insert(tk.INSERT, ":")
            indent += "    "
        elif line_text.rstrip().endswith(":"):
            indent += "    "

        next_ch = self.editor.get(tk.INSERT, f"{tk.INSERT}+1c")
        prev_ch = self.editor.get(f"{tk.INSERT}-1c", tk.INSERT)
        if (prev_ch, next_ch) in (("(", ")"), ("[", "]"), ("{", "}")):
            base_indent = indent[:-4] if indent.endswith("    ") else indent
            self.editor.insert(tk.INSERT, f"\n{indent}\n{base_indent}")
            self.editor.mark_set(tk.INSERT, f"{line_num + 1}.{len(indent)}")
        else:
            self.editor.insert(tk.INSERT, "\n" + indent)

        self.highlight_syntax()
        self.sync_line_numbers()
        self.update_cursor_lbl()
        return "break"

    def on_backspace(self, event):
        prev_ch = self.editor.get(f"{tk.INSERT}-1c", tk.INSERT)
        next_ch = self.editor.get(tk.INSERT, f"{tk.INSERT}+1c")
        pairs = {"(": ")", "[": "]", "{": "}", '"': '"', "'": "'", "«": "»"}
        if prev_ch in pairs and next_ch == pairs[prev_ch]:
            self.editor.delete(f"{tk.INSERT}-1c", f"{tk.INSERT}+1c")
            self.highlight_syntax()
            self.root.after(10, self.update_autocomplete)
            return "break"
        self.root.after(10, self.update_autocomplete)

    def on_key_release(self, event):
        if event.keysym in ("Up", "Down", "Escape", "Tab", "Return", "Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R"):
            return
        self.highlight_syntax()
        self.sync_line_numbers()
        self.update_cursor_lbl()
        self.update_autocomplete()

    def _set_editor_text(self, text: str, mark_dirty: bool = True):
        self.hide_autocomplete()
        self.editor.delete("1.0", tk.END)
        self.editor.insert("1.0", text)
        self.editor.edit_modified(False)
        self.is_dirty = mark_dirty
        self.highlight_syntax()
        self.sync_line_numbers()
        self.update_cursor_lbl()
        self.update_title()

    def show_dictionary_window(self):
        if self.dict_win and self.dict_win.winfo_exists():
            self.dict_win.lift()
            return

        win = tk.Toplevel(self.root)
        self.dict_win = win
        win.title("Словарь и тутор RuPy")
        win.geometry("760x560")
        win.configure(bg="#181818")

        style = ttk.Style(win)
        style.theme_use("default")
        style.configure("TNotebook", background="#181818", borderwidth=0)
        style.configure("TNotebook.Tab", background="#252526", foreground="#d4d4d4", padding=[12, 6])
        style.map("TNotebook.Tab", background=[("selected", "#333333")], foreground=[("selected", "#ffffff")])

        tabs = ttk.Notebook(win)
        tabs.pack(fill=tk.BOTH, expand=True)

        tutor_tab = tk.Frame(tabs, bg="#181818")
        tabs.add(tutor_tab, text="Тутор")
        tutor_box = scrolledtext.ScrolledText(
            tutor_tab, bg="#141414", fg="#dcdcdc", font=("Consolas", 11),
            relief=tk.FLAT, padx=14, pady=12, wrap=tk.WORD
        )
        tutor_box.pack(fill=tk.BOTH, expand=True)
        tutor_box.insert("1.0", TUTOR_TEXT)
        tutor_box.config(state=tk.DISABLED)

        dict_tab = tk.Frame(tabs, bg="#181818")
        tabs.add(dict_tab, text="Словарь")

        top = tk.Frame(dict_tab, bg="#202020", padx=8, pady=6)
        top.pack(fill=tk.X)
        tk.Label(top, text="Фильтр:", bg="#202020", fg="#cccccc", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        filter_var = tk.StringVar()
        entry = tk.Entry(top, textvariable=filter_var, bg="#141414", fg="#ffffff", insertbackground="#ffffff", relief=tk.FLAT, width=28)
        entry.pack(side=tk.LEFT, padx=6)
        tk.Label(top, text="Двойной клик вставляет в код", bg="#202020", fg="#888888", font=("Consolas", 9)).pack(side=tk.RIGHT)

        tree_frame = tk.Frame(dict_tab, bg="#181818")
        tree_frame.pack(fill=tk.BOTH, expand=True)

        style.configure("Treeview", background="#141414", foreground="#dcdcdc", fieldbackground="#141414", rowheight=24, font=("Consolas", 10))
        style.configure("Treeview.Heading", background="#252526", foreground="#9cdcfe", font=("Segoe UI", 9, "bold"))
        tree = ttk.Treeview(tree_frame, columns=("group", "ru", "py"), show="headings")
        tree.heading("group", text="Группа")
        tree.heading("ru", text="RuPy")
        tree.heading("py", text="Python / HEX")
        tree.column("group", width=150, anchor=tk.W)
        tree.column("ru", width=220, anchor=tk.W)
        tree.column("py", width=320, anchor=tk.W)

        sb = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        entries = (
            [("Ключевое", k, v) for k, v in KEYWORDS.items()]
            + [("Встроенное", k, v) for k, v in BUILTINS.items()]
            + [("Метод (.имя)", f".{k}", f".{v}") for k, v in METHODS.items()]
            + [("Модуль", k, v) for k, v in MODULES.items()]
            + [("Цвет (в кавычках)", f'"{k}"', v) for k, v in COLORS.items()]
            + [("Окончания (встроен.)", pat, en) for pat, en in STEM_RULES.items()]
            + [("Окончания (модуль)", pat, f".{en}") for pat, en in MODULE_ATTR_STEMS.items()]
            + [("Окончания (метод)", f".{pat}", f".{en}") for pat, en in METHOD_STEM_RULES.items()]
        )

        def refill(*_):
            q = filter_var.get().strip().lower()
            tree.delete(*tree.get_children())
            for grp, ru, py in entries:
                if not q or q in grp.lower() or q in ru.lower() or q in py.lower():
                    tree.insert("", tk.END, values=(grp, ru, py))

        def on_pick(_):
            sel = tree.selection()
            if not sel:
                return
            grp, ru, _ = tree.item(sel[0], "values")
            if grp.startswith("Окончания"):
                return
            self.editor.insert(tk.INSERT, ru)
            self.highlight_syntax()
            self.editor.focus_set()

        filter_var.trace_add("write", refill)
        tree.bind("<Double-1>", on_pick)
        tree.bind("<Return>", on_pick)
        refill()
        entry.focus_set()

    def open_file(self):
        path = filedialog.askopenfilename(
            parent=self.root,
            title="Открыть файл",
            filetypes=[("RuPy", "*.rupy *.txt"), ("Python", "*.py *.pyw"), ("Все файлы", "*.*")],
        )
        if not path:
            return
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        self.current_file = path
        self._set_editor_text(content, mark_dirty=False)

    def save_file(self) -> bool:
        if not self.current_file:
            return self.save_file_as()
        with open(self.current_file, "w", encoding="utf-8") as f:
            f.write(self.editor.get("1.0", "end-1c"))
        self.is_dirty = False
        self.update_title()
        return True

    def save_file_as(self) -> bool:
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Сохранить как",
            defaultextension=".rupy",
            filetypes=[("RuPy", "*.rupy"), ("Текст", "*.txt"), ("Все файлы", "*.*")],
        )
        if not path:
            return False
        self.current_file = path
        return self.save_file()

    def export_code_file(self):
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Экспорт кода",
            defaultextension=".py",
            filetypes=[
                ("Python (.py)", "*.py"),
                ("Python без консоли (.pyw)", "*.pyw"),
                ("RuPy (.rupy)", "*.rupy"),
                ("Текст (.txt)", "*.txt"),
            ],
        )
        if not path:
            return
        raw_code = self.editor.get("1.0", "end-1c")
        ext = os.path.splitext(path)[1].lower()
        content = translate_code(raw_code) + "\n" if ext in (".py", ".pyw") else raw_code
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        messagebox.showinfo("Готово", f"Сохранено: {os.path.basename(path)}", parent=self.root)

    def show_python_preview(self):
        win = tk.Toplevel(self.root)
        win.title("Python")
        win.geometry("740x480")
        win.configure(bg="#181818")
        box = scrolledtext.ScrolledText(win, bg="#121212", fg="#d4d4d4", font=("Consolas", 11), padx=10, pady=10)
        box.pack(fill=tk.BOTH, expand=True)
        box.insert("1.0", translate_code(self.editor.get("1.0", "end-1c")))
        box.config(state=tk.DISABLED)

    def open_find_bar(self, with_replace: bool = False):
        if self.find_bar and self.find_bar.winfo_exists():
            self.find_entry.focus_set()
            return
        self.find_bar = tk.Frame(self.root, bg="#252526", padx=6, pady=4)
        self.find_bar.pack(fill=tk.X, before=self.panes)

        tk.Label(self.find_bar, text="Поиск:", bg="#252526", fg="#cccccc", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.find_entry = tk.Entry(self.find_bar, bg="#141414", fg="#ffffff", insertbackground="#ffffff", relief=tk.FLAT, width=24)
        self.find_entry.pack(side=tk.LEFT, padx=(4, 4))
        self.find_entry.bind("<KeyRelease>", lambda e: self.highlight_matches())
        self.find_entry.bind("<Return>", lambda e: self.find_next())

        tk.Button(self.find_bar, text="↓", bg="#333333", fg="white", relief=tk.FLAT, command=self.find_next).pack(side=tk.LEFT)
        tk.Button(self.find_bar, text="↑", bg="#333333", fg="white", relief=tk.FLAT, padx=4, command=self.find_prev).pack(side=tk.LEFT, padx=2)

        if with_replace:
            tk.Label(self.find_bar, text="Замена:", bg="#252526", fg="#cccccc", font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=(8, 0))
            self.replace_entry = tk.Entry(self.find_bar, bg="#141414", fg="#ffffff", insertbackground="#ffffff", relief=tk.FLAT, width=20)
            self.replace_entry.pack(side=tk.LEFT, padx=(4, 4))
            tk.Button(self.find_bar, text="Заменить", bg="#0e639c", fg="white", relief=tk.FLAT, command=self.replace_one).pack(side=tk.LEFT)
            tk.Button(self.find_bar, text="Все", bg="#333333", fg="white", relief=tk.FLAT, padx=6, command=self.replace_all).pack(side=tk.LEFT, padx=2)

        self.search_status = tk.Label(self.find_bar, text="", bg="#252526", fg="#9cdcfe", font=("Consolas", 9))
        self.search_status.pack(side=tk.LEFT, padx=8)
        tk.Button(self.find_bar, text="✕", bg="#252526", fg="#f48771", relief=tk.FLAT, command=self.close_find_bar).pack(side=tk.RIGHT)
        self.find_entry.focus_set()

    def close_find_bar(self):
        self.editor.tag_remove("search_hit", "1.0", tk.END)
        self.editor.tag_remove("search_current", "1.0", tk.END)
        self.search_matches = []
        self.search_index = -1
        if self.find_bar and self.find_bar.winfo_exists():
            self.find_bar.destroy()
        self.find_bar = None

    def highlight_matches(self):
        self.editor.tag_remove("search_hit", "1.0", tk.END)
        self.editor.tag_remove("search_current", "1.0", tk.END)
        q = self.find_entry.get()
        self.search_matches = []
        self.search_index = -1
        if not q:
            self.search_status.config(text="")
            return
        pos = "1.0"
        while True:
            pos = self.editor.search(q, pos, stopindex=tk.END, nocase=True)
            if not pos:
                break
            end = f"{pos}+{len(q)}c"
            self.editor.tag_add("search_hit", pos, end)
            self.search_matches.append((pos, end))
            pos = end
        if self.search_matches:
            self.search_index = 0
            self._focus_match()
        else:
            self.search_status.config(text="0")

    def _focus_match(self):
        self.editor.tag_remove("search_current", "1.0", tk.END)
        s, e = self.search_matches[self.search_index]
        self.editor.tag_add("search_current", s, e)
        self.editor.see(s)
        self.search_status.config(text=f"{self.search_index + 1}/{len(self.search_matches)}")

    def find_next(self):
        if not self.search_matches:
            self.highlight_matches()
            return
        self.search_index = (self.search_index + 1) % len(self.search_matches)
        self._focus_match()

    def find_prev(self):
        if not self.search_matches:
            self.highlight_matches()
            return
        self.search_index = (self.search_index - 1) % len(self.search_matches)
        self._focus_match()

    def replace_one(self):
        if not self.search_matches or self.search_index < 0:
            return
        s, e = self.search_matches[self.search_index]
        self.editor.delete(s, e)
        self.editor.insert(s, self.replace_entry.get())
        self.highlight_syntax()
        self.highlight_matches()

    def replace_all(self):
        q = self.find_entry.get()
        if not q:
            return
        rep = self.replace_entry.get()
        content = self.editor.get("1.0", "end-1c")
        new_content, count = re.subn(re.escape(q), rep, content, flags=re.IGNORECASE)
        if count:
            self.editor.delete("1.0", tk.END)
            self.editor.insert("1.0", new_content)
            self.highlight_syntax()
            self.highlight_matches()
            self.search_status.config(text=f"{count}")

    def show_errors_window(self):
        if self.err_win and self.err_win.winfo_exists():
            self.err_win.lift()
            return
        self.err_win = tk.Toplevel(self.root)
        self.err_win.title("Ошибки")
        self.err_win.geometry("660x440")
        self.err_win.configure(bg="#171212")
        self.err_win_text = scrolledtext.ScrolledText(self.err_win, bg="#171212", fg="#f2c4be", font=("Consolas", 10), padx=10, pady=10)
        self.err_win_text.pack(fill=tk.BOTH, expand=True)
        self.err_win_text.insert("1.0", self.errors_box.get("1.0", tk.END))
        self.err_win_text.config(state=tk.DISABLED)

    def record_error(self, exc: Exception, line_no: int | None):
        self.error_count += 1
        self.err_badge.config(text=f"{self.error_count} ош.")
        stamp = time.strftime("%H:%M:%S")
        header, tip = explain_error(exc, line_no)
        entry = f"[{stamp}] {header}\n{tip}\n{'-' * 44}\n"

        if line_no:
            self.editor.tag_remove("error_line", "1.0", tk.END)
            self.editor.tag_add("error_line", f"{line_no}.0", f"{line_no}.end")
            self.editor.see(f"{line_no}.0")

        for box in (self.errors_box, self.err_win_text):
            if box is not None and box.winfo_exists():
                box.config(state=tk.NORMAL)
                start_line = box.index("end-1c").split(".")[0]
                box.insert(tk.END, entry)
                if line_no:
                    end_line = box.index("end-1c").split(".")[0]
                    for ln in range(int(start_line), int(end_line)):
                        self.error_line_map[str(ln)] = line_no
                box.see(tk.END)
                box.config(state=tk.DISABLED)

    def on_error_click(self, event):
        ln = self.errors_box.index(f"@{event.x},{event.y}").split(".")[0]
        target = self.error_line_map.get(ln)
        if target:
            self.editor.tag_remove("error_line", "1.0", tk.END)
            self.editor.tag_add("error_line", f"{target}.0", f"{target}.end")
            self.editor.see(f"{target}.0")
            self.editor.focus_set()

    def run_code(self):
        self.hide_autocomplete()
        self.waiting_input = False
        self.input_locked_index = None
        t0 = time.perf_counter()
        self.editor.tag_remove("error_line", "1.0", tk.END)

        self.output.config(state=tk.NORMAL)
        self.output.delete("1.0", tk.END)
        self.output.config(state=tk.DISABLED)

        raw_code = self.editor.get("1.0", "end-1c")
        py_code = translate_code(raw_code)

        base_builtins = __builtins__ if isinstance(__builtins__, dict) else vars(__builtins__)
        env_builtins = dict(base_builtins)
        env_builtins["input"] = self.console_input
        env = {"__builtins__": env_builtins}

        stream = _ConsoleStream(self)
        error_msg = ""
        try:
            with contextlib.redirect_stdout(stream):
                exec(py_code, env, env)
        except Exception as e:
            tb = e.__traceback__
            line_no = None
            while tb is not None:
                if tb.tb_frame.f_code.co_filename == "<string>":
                    line_no = tb.tb_lineno
                tb = tb.tb_next
            if line_no is None and getattr(e, "lineno", None):
                line_no = e.lineno
            self.record_error(e, line_no)
            error_msg = f"\nОшибка (строка {line_no or '?'})."

        if self.output.get("1.0", "end-1c") == "" and not error_msg:
            self.append_output("(готово)")
        elif error_msg:
            self.append_output(error_msg)

        elapsed_ms = (time.perf_counter() - t0) * 1000
        self.status_lbl.config(text=f"{elapsed_ms:.1f} мс")

    def on_close(self):
        self.hide_autocomplete()
        self.waiting_input = False
        if self.is_dirty:
            ans = messagebox.askyesnocancel("Сохранить?", "Есть несохранённые изменения. Сохранить перед выходом?", parent=self.root)
            if ans is None:
                return
            if ans and not self.save_file():
                return
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    RussianPythonIDE(root)
    root.mainloop()

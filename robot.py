ROBOT_LEVELS = [
    {"title": "Уровень 1: Дойти до цели", "hint": "Стрелки/WASD или вправо()/вниз().", "grid": ["S....", ".###.", "....G"]},
    {"title": "Уровень 2: Собрать монеты", "hint": "Собери (*) и дойди до (G).", "grid": ["S.*.G", ".###.", "..*.."]},
    {"title": "Уровень 3: Закрасить коридор", "hint": "Space или закрасить() на +.", "grid": ["S+..G", "#####", "....+"]},
]

class RobotWorld:
    def __init__(self, level_idx: int = 0):
        self.load_level(level_idx)

    def load_level(self, level_idx: int):
        self.level_idx = level_idx % len(ROBOT_LEVELS)
        lvl = ROBOT_LEVELS[self.level_idx]
        self.rows = [list(r) for r in lvl["grid"]]
        self.coins_left, self.paint_targets, self.painted = set(), set(), set()
        self.goal = self.pos = (0, 0)
        self.status = "Готов"
        for r, row in enumerate(self.rows):
            for c, ch in enumerate(row):
                if ch == "S":
                    self.pos = (r, c); self.rows[r][c] = "."
                elif ch == "G":
                    self.goal = (r, c)
                elif ch == "*":
                    self.coins_left.add((r, c)); self.rows[r][c] = "."
                elif ch == "+":
                    self.paint_targets.add((r, c)); self.rows[r][c] = "."

    def _move(self, dr: int, dc: int):
        nr, nc = self.pos[0] + dr, self.pos[1] + dc
        if not (0 <= nr < len(self.rows) and 0 <= nc < len(self.rows[0])):
            self.status = "Край поля!"; return
        if self.rows[nr][nc] == "#":
            self.status = "Стена!"; return
        self.pos = (nr, nc)
        self.coins_left.discard(self.pos)
        self.status = "Идёт"

    def right(self): self._move(0, 1)
    def left(self): self._move(0, -1)
    def up(self): self._move(-1, 0)
    def down(self): self._move(1, 0)
    def paint(self): self.painted.add(self.pos); self.status = "Закрасил"
    def wall_at(self, dr: int, dc: int) -> bool:
        nr, nc = self.pos[0] + dr, self.pos[1] + dc
        return not (0 <= nr < len(self.rows) and 0 <= nc < len(self.rows[0])) or self.rows[nr][nc] == "#"

    def is_solved(self) -> tuple[bool, str]:
        if self.pos != self.goal: return False, "Робот ещё не дошёл до цели (G)."
        if self.coins_left: return False, f"Осталось монет: {len(self.coins_left)}."
        if not self.paint_targets.issubset(self.painted): return False, "Не все + закрашены."
        return True, "Уровень пройден!"

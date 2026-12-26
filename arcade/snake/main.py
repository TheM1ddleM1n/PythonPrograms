import colorsys
import json
import math
import os
import random
from collections import deque
from pathlib import Path

import pygame

WIDTH, HEIGHT = 600, 600
BLOCK_SIZE = 20
COLS = WIDTH // BLOCK_SIZE
ROWS = HEIGHT // BLOCK_SIZE
LOOP_FPS = 60
MAX_FPS = 30
MAX_DT = 100
MAX_QUEUE = 3
BONUS_EVERY = 5
BONUS_MS = 5000
BONUS_POINTS = 3
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
LIGHT_GRAY = (205, 205, 215)
GRAY = (150, 150, 160)
DARK_GRAY = (35, 35, 45)
WALL_GRAY = (90, 90, 105)
RED = (255, 0, 0)
CORAL = (255, 102, 102)
GOLD = (255, 210, 70)
FONT_NAMES = "segoeui,helvetica,arial,dejavusans,sans"
SAVE_FILE = Path(__file__).resolve().parent / "snake_highscores.json"
RESET_INDEX = 4
CYCLE_INDEXES = (1, 2, 3)
OPTION_COUNT = 6

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
OPPOSITE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}
KEY_DIRECTIONS = {
    pygame.K_UP: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_RIGHT: RIGHT,
}

SPEEDS = [("Slow", 8), ("Normal", 12), ("Fast", 16)]

SKINS = [
    {"name": "Coral", "color": (255, 102, 102)},
    {"name": "Green", "color": (80, 220, 100)},
    {"name": "Blue", "color": (80, 150, 255)},
    {"name": "Purple", "color": (180, 100, 255)},
    {"name": "Gold", "color": (255, 210, 70)},
    {"name": "White", "color": (240, 240, 245)},
    {"name": "Rainbow", "color": None},
]

MODES = [
    {
        "name": "Classic",
        "desc": "Solid walls. Hit the edge and it is over.",
        "wrap": False,
        "obstacles": 0,
        "speedup": False,
        "time_limit": 0,
    },
    {
        "name": "Portal",
        "desc": "Walls teleport you to the opposite side.",
        "wrap": True,
        "obstacles": 0,
        "speedup": False,
        "time_limit": 0,
    },
    {
        "name": "Obstacles",
        "desc": "Solid walls plus blocks scattered on the field.",
        "wrap": False,
        "obstacles": 14,
        "speedup": False,
        "time_limit": 0,
    },
    {
        "name": "Speed Run",
        "desc": "Portal walls. The snake speeds up as you score.",
        "wrap": True,
        "obstacles": 0,
        "speedup": True,
        "time_limit": 0,
    },
    {
        "name": "Time Attack",
        "desc": "Portal walls. Score as much as you can in 60 seconds.",
        "wrap": True,
        "obstacles": 0,
        "speedup": False,
        "time_limit": 60,
    },
    {
        "name": "Mirror",
        "desc": "Controls are inverted. Left is right, up is down.",
        "wrap": True,
        "obstacles": 0,
        "speedup": False,
        "time_limit": 0,
        "mirror": True,
    },
]


def load_scores():
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    return {
        str(key): value
        for key, value in data.items()
        if isinstance(value, int) and not isinstance(value, bool) and value >= 0
    }


def save_scores(scores):
    temp_file = SAVE_FILE.with_suffix(".tmp")
    try:
        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump(scores, f, indent=2)
        os.replace(temp_file, SAVE_FILE)
        return True
    except OSError:
        return False


def make_font(size, bold=False):
    path = pygame.font.match_font(FONT_NAMES, bold=bold)
    if path:
        return pygame.font.Font(path, size)
    return pygame.font.SysFont(None, size, bold=bold)


def render_shadowed(text, font, color):
    main = font.render(text, True, color)
    shadow = font.render(text, True, BLACK)
    surface = pygame.Surface(
        (main.get_width() + 6, main.get_height() + 6), pygame.SRCALPHA
    )
    surface.blit(shadow, (3, 3))
    surface.blit(main, (1, 1))
    return surface


def cell_rect(x, y):
    return pygame.Rect(x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE)


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Snake")
        self.win = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.hud_font = make_font(26, bold=True)
        self.title_font = make_font(80, bold=True)
        self.option_font = make_font(28, bold=True)
        self.desc_font = make_font(22)
        self.hint_font = make_font(18)
        self.game_over_font = make_font(64, bold=True)
        self.high_scores = load_scores()
        self.scores_dirty = False
        self.mode_index = 0
        self.skin_index = 0
        self.speed_index = 1
        self.toast_text = ""
        self.toast_until = 0
        self.bg_blocks = [
            [
                random.randrange(0, WIDTH, BLOCK_SIZE),
                random.uniform(0, HEIGHT),
                random.uniform(0.3, 1.2),
            ]
            for _ in range(28)
        ]
        self.reset_round()

    @property
    def mode(self):
        return MODES[self.mode_index]

    @property
    def skin(self):
        return SKINS[self.skin_index]

    @property
    def best(self):
        return self.high_scores.get(self.mode["name"], 0)

    @property
    def fps(self):
        base = SPEEDS[self.speed_index][1]
        if self.mode["speedup"]:
            return min(base + self.score // 2, MAX_FPS)
        return base

    @property
    def ended(self):
        return self.dead or self.won or self.timed_out

    def time_left(self):
        return max(0, self.mode["time_limit"] * 1000 - self.elapsed) / 1000

    def persist_scores(self):
        if self.scores_dirty and save_scores(self.high_scores):
            self.scores_dirty = False

    def reset_scores(self):
        if not self.high_scores:
            self.show_toast("No scores to reset")
            return
        self.high_scores.clear()
        self.scores_dirty = True
        self.persist_scores()
        self.show_toast(
            "Reset, but saving failed" if self.scores_dirty else "High scores reset"
        )

    def show_toast(self, text, duration=2200):
        self.toast_text = text
        self.toast_until = pygame.time.get_ticks() + duration

    def draw_toast(self):
        remaining = self.toast_until - pygame.time.get_ticks()
        if remaining <= 0:
            return
        label = self.desc_font.render(self.toast_text, True, WHITE)
        box = pygame.Surface(
            (label.get_width() + 40, label.get_height() + 20), pygame.SRCALPHA
        )
        pygame.draw.rect(box, (35, 35, 45, 240), box.get_rect(), border_radius=12)
        pygame.draw.rect(box, (*GOLD, 255), box.get_rect(), width=2, border_radius=12)
        box.blit(label, (20, 10))
        box.set_alpha(int(255 * min(1.0, remaining / 400)))
        self.win.blit(box, (WIDTH // 2 - box.get_width() // 2, 16))

    def rainbow_color(self, offset):
        hue = ((pygame.time.get_ticks() / 1500) + offset * 0.06) % 1.0
        r, g, b = colorsys.hsv_to_rgb(hue, 0.85, 1.0)
        return int(r * 255), int(g * 255), int(b * 255)

    def segment_color(self, index):
        color = self.skin["color"]
        if color is None:
            return self.rainbow_color(-index)
        return color

    def draw_text(self, text, font, color, top):
        surface = render_shadowed(text, font, color)
        self.win.blit(surface, (WIDTH // 2 - surface.get_width() // 2, top))

    def draw_background(self):
        self.win.fill(BLACK)
        color = tuple(int(c * 0.16) for c in self.segment_color(0))
        for block in self.bg_blocks:
            block[1] -= block[2]
            if block[1] < -BLOCK_SIZE:
                block[1] = HEIGHT
                block[0] = random.randrange(0, WIDTH, BLOCK_SIZE)
            pygame.draw.rect(
                self.win,
                color,
                (block[0], int(block[1]), BLOCK_SIZE, BLOCK_SIZE),
                border_radius=4,
            )

    def draw_title(self):
        ticks = pygame.time.get_ticks()
        gap = 2
        letters = [
            render_shadowed(ch, self.title_font, self.segment_color(i * 3))
            for i, ch in enumerate("SNAKE")
        ]
        x = WIDTH // 2 - (sum(s.get_width() for s in letters) + gap * 4) // 2
        for i, surface in enumerate(letters):
            self.win.blit(surface, (x, 66 + int(math.sin(ticks / 300 + i * 0.7) * 6)))
            x += surface.get_width() + gap

    def draw_arrows(self, rect, color):
        cy = rect.centery
        pygame.draw.polygon(
            self.win,
            color,
            [(rect.left + 16, cy), (rect.left + 26, cy - 7), (rect.left + 26, cy + 7)],
        )
        pygame.draw.polygon(
            self.win,
            color,
            [(rect.right - 16, cy), (rect.right - 26, cy - 7), (rect.right - 26, cy + 7)],
        )

    def draw_button(self, rect, label, selected, arrows=False):
        if selected:
            accent = self.segment_color(0)
            pygame.draw.rect(self.win, DARK_GRAY, rect, border_radius=10)
            pygame.draw.rect(self.win, accent, rect, width=2, border_radius=10)
            if arrows:
                self.draw_arrows(rect, accent)
            surface = self.option_font.render(label, True, WHITE)
        else:
            surface = self.option_font.render(label, True, LIGHT_GRAY)
        self.win.blit(surface, surface.get_rect(center=rect.center))

    def draw_skin_preview(self, rect):
        for i in range(5):
            block = pygame.Rect(0, 0, 14, 14)
            block.center = (rect.right + 30 + i * 16, rect.centery)
            pygame.draw.rect(self.win, self.segment_color(i), block)

    def menu_rect(self, index):
        rect = pygame.Rect(0, 0, 340, 42)
        rect.center = (WIDTH // 2, 208 + index * 50)
        return rect

    def activate(self, index, step=1):
        if index == 0:
            return "play"
        if index == 1:
            self.mode_index = (self.mode_index + step) % len(MODES)
        elif index == 2:
            self.skin_index = (self.skin_index + step) % len(SKINS)
        elif index == 3:
            self.speed_index = (self.speed_index + step) % len(SPEEDS)
        elif index == RESET_INDEX:
            return "reset"
        else:
            return "quit"
        return None

    def menu(self):
        selected = 0
        armed = False

        while True:
            result = None
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.MOUSEMOTION:
                    for index in range(OPTION_COUNT):
                        if self.menu_rect(index).collidepoint(event.pos):
                            selected = index
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
                    step = 1 if event.button == 1 else -1
                    for index in range(OPTION_COUNT):
                        if self.menu_rect(index).collidepoint(event.pos):
                            selected = index
                            result = self.activate(index, step)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return "quit"
                    if event.key == pygame.K_UP:
                        selected = (selected - 1) % OPTION_COUNT
                    elif event.key == pygame.K_DOWN:
                        selected = (selected + 1) % OPTION_COUNT
                    elif event.key == pygame.K_LEFT:
                        if selected in CYCLE_INDEXES:
                            self.activate(selected, -1)
                    elif event.key == pygame.K_RIGHT:
                        if selected in CYCLE_INDEXES:
                            self.activate(selected, 1)
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                        result = self.activate(selected)
                if result == "reset":
                    result = None
                    if armed:
                        self.reset_scores()
                        armed = False
                    else:
                        armed = True
                if result:
                    return result

            if selected != RESET_INDEX:
                armed = False

            labels = [
                "Start Game",
                f"Mode: {self.mode['name']}",
                f"Snake: {self.skin['name']}",
                f"Speed: {SPEEDS[self.speed_index][0]}",
                "Confirm Reset?" if armed else "Reset Scores",
                "Quit",
            ]

            self.draw_background()
            self.draw_title()
            pygame.draw.line(self.win, DARK_GRAY, (150, 176), (WIDTH - 150, 176), 2)

            for index, label in enumerate(labels):
                self.draw_button(
                    self.menu_rect(index),
                    label,
                    index == selected,
                    index in CYCLE_INDEXES,
                )
            self.draw_skin_preview(self.menu_rect(2))

            self.draw_text(self.mode["desc"], self.desc_font, WHITE, 486)
            self.draw_text(f"High score: {self.best}", self.desc_font, GOLD, 514)
            self.draw_text(
                "UP/DOWN select   LEFT/RIGHT change   ENTER confirm",
                self.hint_font,
                GRAY,
                552,
            )
            self.draw_toast()

            pygame.display.update()
            self.clock.tick(30)

    def button_menu(self, labels, results, top, draw_backdrop, shortcuts):
        rects = []
        for index in range(len(labels)):
            rect = pygame.Rect(0, 0, 340, 52)
            rect.center = (WIDTH // 2, top + index * 70)
            rects.append(rect)
        selected = 0
        count = len(labels)

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.MOUSEMOTION:
                    for index, rect in enumerate(rects):
                        if rect.collidepoint(event.pos):
                            selected = index
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for index, rect in enumerate(rects):
                        if rect.collidepoint(event.pos):
                            return results[index]
                elif event.type == pygame.KEYDOWN:
                    if event.key in shortcuts:
                        return shortcuts[event.key]
                    if event.key == pygame.K_UP:
                        selected = (selected - 1) % count
                    elif event.key == pygame.K_DOWN:
                        selected = (selected + 1) % count
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                        return results[selected]

            draw_backdrop()
            for index, rect in enumerate(rects):
                self.draw_button(rect, labels[index], index == selected)
            pygame.display.update()
            self.clock.tick(30)

    def game_over_screen(self):
        if self.won:
            title = "YOU WIN"
        elif self.timed_out:
            title = "TIME UP"
        else:
            title = "GAME OVER"

        def backdrop():
            self.draw_background()
            self.draw_text(title, self.game_over_font, CORAL, 90)
            self.draw_text(f"Final Score: {self.score}", self.option_font, WHITE, 185)
            self.draw_text(f"Mode: {self.mode['name']}", self.desc_font, LIGHT_GRAY, 240)
            if self.new_record:
                self.draw_text("NEW HIGH SCORE!", self.desc_font, GOLD, 275)
            else:
                self.draw_text(f"High score: {self.best}", self.desc_font, GOLD, 275)
            self.draw_text(
                "Shortcuts: R replay, M menu, Q quit",
                self.hint_font,
                LIGHT_GRAY,
                HEIGHT - 40,
            )

        return self.button_menu(
            ["Play Again", "Menu", "Quit"],
            ["replay", "menu", "quit"],
            350,
            backdrop,
            {pygame.K_r: "replay", pygame.K_m: "menu", pygame.K_q: "quit"},
        )

    def pause_screen(self):
        snapshot = self.win.copy()
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))

        def backdrop():
            self.win.blit(snapshot, (0, 0))
            self.win.blit(overlay, (0, 0))
            self.draw_text("PAUSED", self.game_over_font, CORAL, 150)
            self.draw_text(
                "P or ESC to resume", self.hint_font, LIGHT_GRAY, HEIGHT - 40
            )

        return self.button_menu(
            ["Resume", "Menu", "Quit"],
            ["resume", "menu", "quit"],
            280,
            backdrop,
            {
                pygame.K_p: "resume",
                pygame.K_ESCAPE: "resume",
                pygame.K_m: "menu",
                pygame.K_q: "quit",
            },
        )

    def reset_round(self):
        start = (COLS // 2, ROWS // 2)
        self.body = deque([start])
        self.body_set = {start}
        self.direction = None
        self.queue = deque()
        self.started = False
        self.score = 0
        self.eaten = 0
        self.elapsed = 0
        self.accumulator = 0
        self.dead = False
        self.won = False
        self.timed_out = False
        self.new_record = False
        self.obstacles = self.make_obstacles(self.mode["obstacles"])
        self.food = None
        self.bonus = None
        self.bonus_left = 0
        self.place_food()

    def make_obstacles(self, count):
        cx, cy = COLS // 2, ROWS // 2
        result = set()
        while len(result) < count:
            x = random.randrange(COLS)
            y = random.randrange(ROWS)
            if abs(x - cx) <= 5 and abs(y - cy) <= 5:
                continue
            result.add((x, y))
        return result

    def free_cells(self):
        taken = self.body_set | self.obstacles
        if self.food is not None:
            taken.add(self.food)
        if self.bonus is not None:
            taken.add(self.bonus)
        return [(x, y) for x in range(COLS) for y in range(ROWS) if (x, y) not in taken]

    def place_food(self):
        self.food = None
        free = self.free_cells()
        if not free:
            return False
        self.food = random.choice(free)
        return True

    def place_bonus(self):
        free = self.free_cells()
        if free:
            self.bonus = random.choice(free)
            self.bonus_left = BONUS_MS

    def add_score(self, points):
        self.score += points
        if self.score > self.best:
            self.high_scores[self.mode["name"]] = self.score
            self.new_record = True
            self.scores_dirty = True

    def queue_key(self, key):
        direction = KEY_DIRECTIONS.get(key)
        if direction is None:
            return
        if self.mode.get("mirror"):
            direction = OPPOSITE[direction]
        last = self.queue[-1] if self.queue else self.direction
        if last is not None and direction in (last, OPPOSITE[last]):
            return
        if len(self.queue) >= MAX_QUEUE:
            return
        self.queue.append(direction)
        self.started = True

    def step(self):
        if self.queue:
            self.direction = self.queue.popleft()
        dx, dy = self.direction
        head_x, head_y = self.body[0]
        new_head = (head_x + dx, head_y + dy)
        if self.mode["wrap"]:
            new_head = (new_head[0] % COLS, new_head[1] % ROWS)
        elif not (0 <= new_head[0] < COLS and 0 <= new_head[1] < ROWS):
            self.dead = True
            return

        eating = new_head == self.food or new_head == self.bonus
        tail = self.body[-1]
        hits_body = new_head in self.body_set and (eating or new_head != tail)
        if hits_body or new_head in self.obstacles:
            self.dead = True
            return

        if not eating:
            self.body.pop()
            self.body_set.discard(tail)
        self.body.appendleft(new_head)
        self.body_set.add(new_head)

        if new_head == self.food:
            self.add_score(1)
            self.eaten += 1
            if not self.place_food():
                self.won = True
                return
            if self.eaten % BONUS_EVERY == 0 and self.bonus is None:
                self.place_bonus()
        elif new_head == self.bonus:
            self.add_score(BONUS_POINTS)
            self.bonus = None

    def update(self, dt):
        if not self.started:
            return
        self.elapsed += dt
        if self.mode["time_limit"] and self.time_left() <= 0:
            self.timed_out = True
            return
        if self.bonus is not None:
            self.bonus_left -= dt
            if self.bonus_left <= 0:
                self.bonus = None
        self.accumulator += dt
        interval = 1000 / self.fps
        while self.accumulator >= interval:
            self.accumulator -= interval
            self.step()
            if self.dead or self.won:
                return

    def draw_field(self):
        self.win.fill(BLACK)
        for x, y in self.obstacles:
            pygame.draw.rect(self.win, WALL_GRAY, cell_rect(x, y))
        for index, (x, y) in enumerate(self.body):
            pygame.draw.rect(self.win, self.segment_color(index), cell_rect(x, y))
        if self.food is not None:
            pygame.draw.rect(self.win, RED, cell_rect(*self.food))
        if self.bonus is not None:
            pygame.draw.rect(self.win, GOLD, cell_rect(*self.bonus), border_radius=6)

        score_text = render_shadowed(f"Score: {self.score}", self.hud_font, WHITE)
        self.win.blit(score_text, (16, 12))
        best_color = GOLD if self.new_record else LIGHT_GRAY
        best_text = render_shadowed(f"Best: {self.best}", self.hud_font, best_color)
        self.win.blit(best_text, (16, 46))
        mode_text = render_shadowed(self.mode["name"], self.hud_font, LIGHT_GRAY)
        self.win.blit(mode_text, (WIDTH - mode_text.get_width() - 16, 12))
        pause_hint = render_shadowed("P to pause", self.hint_font, GRAY)
        self.win.blit(pause_hint, (WIDTH - pause_hint.get_width() - 16, 46))
        if self.mode["time_limit"]:
            timer_text = render_shadowed(
                f"Time: {math.ceil(self.time_left())}", self.hud_font, GOLD
            )
            self.win.blit(timer_text, (WIDTH // 2 - timer_text.get_width() // 2, 12))
        if not self.started:
            self.draw_text(
                "Press an arrow key to start", self.desc_font, LIGHT_GRAY, HEIGHT - 60
            )

    def run(self):
        self.reset_round()
        self.clock.tick()
        try:
            while True:
                dt = min(self.clock.tick(LOOP_FPS), MAX_DT)
                pause = False
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        return "quit"
                    if event.type == pygame.WINDOWFOCUSLOST:
                        pause = True
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            return "menu"
                        if event.key == pygame.K_p:
                            pause = True
                        else:
                            self.queue_key(event.key)

                if pause:
                    choice = self.pause_screen()
                    if choice != "resume":
                        return choice
                    self.clock.tick()
                    continue

                self.update(dt)
                self.draw_field()
                if self.ended:
                    self.persist_scores()
                    return self.game_over_screen()
                pygame.display.update()
        finally:
            self.persist_scores()


def main():
    game = Game()
    state = "menu"
    while state != "quit":
        if state == "menu":
            state = game.menu()
        elif state in ("play", "replay"):
            state = game.run()
    pygame.quit()


if __name__ == "__main__":
    main()

import colorsys
import json
import math
import os
import random
from pathlib import Path

import pygame

WIDTH, HEIGHT = 600, 600
BLOCK_SIZE = 20
BASE_FPS = 12
MAX_FPS = 30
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
RESET_INDEX = 3
MIRROR_KEYS = {
    pygame.K_UP: pygame.K_DOWN,
    pygame.K_DOWN: pygame.K_UP,
    pygame.K_LEFT: pygame.K_RIGHT,
    pygame.K_RIGHT: pygame.K_LEFT,
}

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

win = None
clock = None
hud_font = None
title_font = None
option_font = None
desc_font = None
hint_font = None
game_over_font = None

mode_index = 0
skin_index = 0
snake_pos = []
snake_speed = [0, BLOCK_SIZE]
last_move = [0, BLOCK_SIZE]
food_pos = [0, 0]
obstacles = []
score = 0
start_ticks = 0
timed_out = False
high_scores = {}
previous_best = 0
new_record = False
scores_dirty = False
bg_blocks = []
toast_text = ""
toast_until = 0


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


def save_scores():
    temp_file = SAVE_FILE.with_suffix(".tmp")
    try:
        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump(high_scores, f, indent=2)
        os.replace(temp_file, SAVE_FILE)
        return True
    except OSError:
        return False


def persist_scores():
    global scores_dirty
    if scores_dirty and save_scores():
        scores_dirty = False


def reset_scores():
    global scores_dirty
    if not high_scores:
        show_toast("No scores to reset")
        return
    high_scores.clear()
    scores_dirty = True
    persist_scores()
    show_toast("Reset, but saving failed" if scores_dirty else "High scores reset")


def show_toast(text, duration=2200):
    global toast_text, toast_until
    toast_text = text
    toast_until = pygame.time.get_ticks() + duration


def draw_toast():
    remaining = toast_until - pygame.time.get_ticks()
    if remaining <= 0:
        return
    label = desc_font.render(toast_text, True, WHITE)
    box = pygame.Surface(
        (label.get_width() + 40, label.get_height() + 20), pygame.SRCALPHA
    )
    pygame.draw.rect(box, (35, 35, 45, 240), box.get_rect(), border_radius=12)
    pygame.draw.rect(box, (*GOLD, 255), box.get_rect(), width=2, border_radius=12)
    box.blit(label, (20, 10))
    box.set_alpha(int(255 * min(1.0, remaining / 400)))
    win.blit(box, (WIDTH // 2 - box.get_width() // 2, 16))


def current():
    return MODES[mode_index]


def current_skin():
    return SKINS[skin_index]


def current_best():
    return high_scores.get(current()["name"], 0)


def rainbow_color(offset):
    hue = ((pygame.time.get_ticks() / 1500) + offset * 0.06) % 1.0
    r, g, b = colorsys.hsv_to_rgb(hue, 0.85, 1.0)
    return int(r * 255), int(g * 255), int(b * 255)


def segment_color(index):
    color = current_skin()["color"]
    if color is None:
        return rainbow_color(-index)
    return color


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


def draw_text(text, font, color, top):
    surface = render_shadowed(text, font, color)
    win.blit(surface, (WIDTH // 2 - surface.get_width() // 2, top))
    return surface


def init_background():
    for _ in range(28):
        bg_blocks.append(
            [
                random.randrange(0, WIDTH, BLOCK_SIZE),
                random.uniform(0, HEIGHT),
                random.uniform(0.3, 1.2),
            ]
        )


def draw_background():
    win.fill(BLACK)
    color = tuple(int(c * 0.16) for c in segment_color(0))
    for block in bg_blocks:
        block[1] -= block[2]
        if block[1] < -BLOCK_SIZE:
            block[1] = HEIGHT
            block[0] = random.randrange(0, WIDTH, BLOCK_SIZE)
        pygame.draw.rect(
            win, color, (block[0], int(block[1]), BLOCK_SIZE, BLOCK_SIZE), border_radius=4
        )


def draw_title():
    ticks = pygame.time.get_ticks()
    gap = 2
    letters = [
        render_shadowed(ch, title_font, segment_color(i * 3))
        for i, ch in enumerate("SNAKE")
    ]
    x = WIDTH // 2 - (sum(s.get_width() for s in letters) + gap * 4) // 2
    for i, surface in enumerate(letters):
        win.blit(surface, (x, 66 + int(math.sin(ticks / 300 + i * 0.7) * 6)))
        x += surface.get_width() + gap


def button_rect(index):
    rect = pygame.Rect(0, 0, 340, 46)
    rect.center = (WIDTH // 2, 222 + index * 56)
    return rect


def draw_arrows(rect, color):
    cy = rect.centery
    pygame.draw.polygon(
        win,
        color,
        [(rect.left + 16, cy), (rect.left + 26, cy - 7), (rect.left + 26, cy + 7)],
    )
    pygame.draw.polygon(
        win,
        color,
        [(rect.right - 16, cy), (rect.right - 26, cy - 7), (rect.right - 26, cy + 7)],
    )


def draw_button(rect, label, selected, arrows=False):
    if selected:
        accent = segment_color(0)
        pygame.draw.rect(win, DARK_GRAY, rect, border_radius=10)
        pygame.draw.rect(win, accent, rect, width=2, border_radius=10)
        if arrows:
            draw_arrows(rect, accent)
        surface = option_font.render(label, True, WHITE)
    else:
        surface = option_font.render(label, True, LIGHT_GRAY)
    win.blit(surface, surface.get_rect(center=rect.center))


def draw_skin_preview(rect):
    for i in range(5):
        block = pygame.Rect(0, 0, 14, 14)
        block.center = (rect.right + 30 + i * 16, rect.centery)
        pygame.draw.rect(win, segment_color(i), block)


def generate_obstacles(count):
    cx, cy = WIDTH // 2, HEIGHT // 2
    result = []
    while len(result) < count:
        x = random.randint(0, (WIDTH - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE
        y = random.randint(0, (HEIGHT - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE
        if abs(x - cx) <= 5 * BLOCK_SIZE and abs(y - cy) <= 5 * BLOCK_SIZE:
            continue
        candidate = [x, y]
        if candidate not in result:
            result.append(candidate)
    return result


def generate_food():
    while True:
        x = random.randint(0, (WIDTH - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE
        y = random.randint(0, (HEIGHT - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE
        candidate = [x, y]
        if candidate not in snake_pos and candidate not in obstacles:
            return candidate


def reset():
    global snake_pos, snake_speed, last_move, food_pos, obstacles
    global score, start_ticks, timed_out, previous_best, new_record
    snake_pos = [[WIDTH // 2, HEIGHT // 2]]
    snake_speed = [0, BLOCK_SIZE]
    last_move = [0, BLOCK_SIZE]
    score = 0
    timed_out = False
    previous_best = current_best()
    new_record = False
    obstacles = generate_obstacles(current()["obstacles"])
    food_pos = generate_food()
    start_ticks = pygame.time.get_ticks()


def current_fps():
    if current()["speedup"]:
        return min(BASE_FPS + score // 2, MAX_FPS)
    return BASE_FPS


def time_left():
    limit = current()["time_limit"]
    elapsed = (pygame.time.get_ticks() - start_ticks) / 1000
    return max(0, limit - elapsed)


def handle_key(key):
    global snake_speed
    if current().get("mirror"):
        key = MIRROR_KEYS.get(key, key)
    if key == pygame.K_UP and last_move[1] != BLOCK_SIZE:
        snake_speed = [0, -BLOCK_SIZE]
    elif key == pygame.K_DOWN and last_move[1] != -BLOCK_SIZE:
        snake_speed = [0, BLOCK_SIZE]
    elif key == pygame.K_LEFT and last_move[0] != BLOCK_SIZE:
        snake_speed = [-BLOCK_SIZE, 0]
    elif key == pygame.K_RIGHT and last_move[0] != -BLOCK_SIZE:
        snake_speed = [BLOCK_SIZE, 0]


def draw_objects():
    win.fill(BLACK)
    for pos in obstacles:
        pygame.draw.rect(
            win, WALL_GRAY, pygame.Rect(pos[0], pos[1], BLOCK_SIZE, BLOCK_SIZE)
        )
    for index, pos in enumerate(snake_pos):
        pygame.draw.rect(
            win,
            segment_color(index),
            pygame.Rect(pos[0], pos[1], BLOCK_SIZE, BLOCK_SIZE),
        )
    pygame.draw.rect(
        win, RED, pygame.Rect(food_pos[0], food_pos[1], BLOCK_SIZE, BLOCK_SIZE)
    )
    score_text = render_shadowed(f"Score: {score}", hud_font, WHITE)
    win.blit(score_text, (16, 12))
    best_color = GOLD if new_record else LIGHT_GRAY
    best_text = render_shadowed(f"Best: {current_best()}", hud_font, best_color)
    win.blit(best_text, (16, 46))
    mode_text = render_shadowed(current()["name"], hud_font, LIGHT_GRAY)
    win.blit(mode_text, (WIDTH - mode_text.get_width() - 16, 12))
    pause_hint = render_shadowed("P to pause", hint_font, GRAY)
    win.blit(pause_hint, (WIDTH - pause_hint.get_width() - 16, 46))
    if current()["time_limit"]:
        timer_text = render_shadowed(f"Time: {int(time_left()) + 1}", hud_font, GOLD)
        win.blit(timer_text, (WIDTH // 2 - timer_text.get_width() // 2, 12))


def update_snake():
    global food_pos, score, last_move, new_record, scores_dirty
    last_move = list(snake_speed)
    new_head = [snake_pos[0][0] + snake_speed[0], snake_pos[0][1] + snake_speed[1]]

    if current()["wrap"]:
        if new_head[0] >= WIDTH:
            new_head[0] = 0
        elif new_head[0] < 0:
            new_head[0] = WIDTH - BLOCK_SIZE
        if new_head[1] >= HEIGHT:
            new_head[1] = 0
        elif new_head[1] < 0:
            new_head[1] = HEIGHT - BLOCK_SIZE

    if new_head == food_pos:
        snake_pos.insert(0, new_head)
        score += 1
        if score > current_best():
            high_scores[current()["name"]] = score
            new_record = True
            scores_dirty = True
        food_pos = generate_food()
    else:
        snake_pos.pop()
        snake_pos.insert(0, new_head)


def game_over():
    head = snake_pos[0]
    if head in snake_pos[1:] or head in obstacles:
        return True
    if not current()["wrap"]:
        return (
            head[0] > WIDTH - BLOCK_SIZE
            or head[0] < 0
            or head[1] > HEIGHT - BLOCK_SIZE
            or head[1] < 0
        )
    return False


def activate(index, step=1):
    global mode_index, skin_index
    if index == 0:
        return "play"
    if index == 1:
        mode_index = (mode_index + step) % len(MODES)
        return None
    if index == 2:
        skin_index = (skin_index + step) % len(SKINS)
        return None
    if index == RESET_INDEX:
        return "reset"
    return "quit"


def menu():
    selected = 0
    armed = False
    option_count = 5

    while True:
        result = None
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.MOUSEMOTION:
                for index in range(option_count):
                    if button_rect(index).collidepoint(event.pos):
                        selected = index
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
                step = 1 if event.button == 1 else -1
                for index in range(option_count):
                    if button_rect(index).collidepoint(event.pos):
                        selected = index
                        result = activate(index, step)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "quit"
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % option_count
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % option_count
                elif event.key == pygame.K_LEFT:
                    if selected in (1, 2):
                        activate(selected, -1)
                elif event.key == pygame.K_RIGHT:
                    if selected in (1, 2):
                        activate(selected, 1)
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    result = activate(selected)
            if result == "reset":
                result = None
                if armed:
                    reset_scores()
                    armed = False
                else:
                    armed = True
            if result:
                return result

        if selected != RESET_INDEX:
            armed = False

        labels = [
            "Start Game",
            f"Mode: {current()['name']}",
            f"Snake: {current_skin()['name']}",
            "Confirm Reset?" if armed else "Reset Scores",
            "Quit",
        ]

        draw_background()
        draw_title()
        pygame.draw.line(win, DARK_GRAY, (150, 176), (WIDTH - 150, 176), 2)

        for index, label in enumerate(labels):
            draw_button(button_rect(index), label, index == selected, index in (1, 2))
        draw_skin_preview(button_rect(2))

        draw_text(current()["desc"], desc_font, WHITE, 486)
        draw_text(f"High score: {current_best()}", desc_font, GOLD, 514)
        draw_text(
            "UP/DOWN select   LEFT/RIGHT change   ENTER confirm",
            hint_font,
            GRAY,
            552,
        )
        draw_toast()

        pygame.display.update()
        clock.tick(30)


def game_over_screen():
    labels = ["Play Again", "Menu", "Quit"]
    results = ["replay", "menu", "quit"]
    rects = []
    for index in range(3):
        rect = pygame.Rect(0, 0, 340, 52)
        rect.center = (WIDTH // 2, 350 + index * 70)
        rects.append(rect)
    selected = 0
    title = "TIME UP" if timed_out else "GAME OVER"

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
                if event.key == pygame.K_r:
                    return "replay"
                if event.key == pygame.K_m:
                    return "menu"
                if event.key == pygame.K_q:
                    return "quit"
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % 3
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % 3
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    return results[selected]

        draw_background()
        draw_text(title, game_over_font, CORAL, 90)
        draw_text(f"Final Score: {score}", option_font, WHITE, 185)
        draw_text(f"Mode: {current()['name']}", desc_font, LIGHT_GRAY, 240)
        if new_record:
            draw_text("NEW HIGH SCORE!", desc_font, GOLD, 275)
        else:
            draw_text(f"High score: {current_best()}", desc_font, GOLD, 275)

        for index, rect in enumerate(rects):
            draw_button(rect, labels[index], index == selected)

        draw_text(
            "Shortcuts: R replay, M menu, Q quit", hint_font, LIGHT_GRAY, HEIGHT - 40
        )
        pygame.display.update()
        clock.tick(30)


def pause_screen():
    global start_ticks
    snapshot = win.copy()
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    labels = ["Resume", "Menu", "Quit"]
    results = ["resume", "menu", "quit"]
    rects = []
    for index in range(3):
        rect = pygame.Rect(0, 0, 340, 52)
        rect.center = (WIDTH // 2, 280 + index * 70)
        rects.append(rect)
    selected = 0
    paused_at = pygame.time.get_ticks()
    choice = None

    while choice is None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                choice = "quit"
            elif event.type == pygame.MOUSEMOTION:
                for index, rect in enumerate(rects):
                    if rect.collidepoint(event.pos):
                        selected = index
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for index, rect in enumerate(rects):
                    if rect.collidepoint(event.pos):
                        choice = results[index]
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    choice = "resume"
                elif event.key == pygame.K_m:
                    choice = "menu"
                elif event.key == pygame.K_q:
                    choice = "quit"
                elif event.key == pygame.K_UP:
                    selected = (selected - 1) % 3
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % 3
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    choice = results[selected]
            if choice:
                break

        win.blit(snapshot, (0, 0))
        win.blit(overlay, (0, 0))
        draw_text("PAUSED", game_over_font, CORAL, 150)
        for index, rect in enumerate(rects):
            draw_button(rect, labels[index], index == selected)
        draw_text("P or ESC to resume", hint_font, LIGHT_GRAY, HEIGHT - 40)
        pygame.display.update()
        clock.tick(30)

    start_ticks += pygame.time.get_ticks() - paused_at
    return choice


def run():
    global timed_out
    reset()
    try:
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return "menu"
                    if event.key == pygame.K_p:
                        choice = pause_screen()
                        if choice != "resume":
                            return choice
                        continue
                    handle_key(event.key)

            draw_objects()
            update_snake()
            if current()["time_limit"] and time_left() <= 0:
                timed_out = True
                persist_scores()
                return game_over_screen()
            if game_over():
                persist_scores()
                return game_over_screen()
            pygame.display.update()
            clock.tick(current_fps())
    finally:
        persist_scores()


def main():
    global win, clock, hud_font, title_font, option_font
    global desc_font, hint_font, game_over_font, high_scores
    pygame.init()
    pygame.display.set_caption("Snake")
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    hud_font = make_font(26, bold=True)
    title_font = make_font(80, bold=True)
    option_font = make_font(28, bold=True)
    desc_font = make_font(22)
    hint_font = make_font(18)
    game_over_font = make_font(64, bold=True)
    high_scores = load_scores()
    init_background()

    state = "menu"
    while state != "quit":
        if state == "menu":
            state = menu()
        elif state in ("play", "replay"):
            state = run()
    pygame.quit()


if __name__ == "__main__":
    main()

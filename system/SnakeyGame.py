import colorsys
import random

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
        "name": "Hardcore",
        "desc": "Solid walls, obstacles and increasing speed.",
        "wrap": False,
        "obstacles": 10,
        "speedup": True,
        "time_limit": 0,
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


def current():
    return MODES[mode_index]


def current_skin():
    return SKINS[skin_index]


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
    return pygame.font.SysFont(FONT_NAMES, size, bold=bold)


def render_shadowed(text, font, color):
    main = font.render(text, True, color)
    shadow = font.render(text, True, BLACK)
    surface = pygame.Surface(
        (main.get_width() + 2, main.get_height() + 2), pygame.SRCALPHA
    )
    surface.blit(shadow, (2, 2))
    surface.blit(main, (0, 0))
    return surface


def draw_text(text, font, color, top):
    surface = render_shadowed(text, font, color)
    win.blit(surface, (WIDTH // 2 - surface.get_width() // 2, top))
    return surface


def button_rect(index):
    rect = pygame.Rect(0, 0, 340, 52)
    rect.center = (WIDTH // 2, 224 + index * 64)
    return rect


def draw_button(rect, label, selected):
    if selected:
        pygame.draw.rect(win, DARK_GRAY, rect, border_radius=8)
        pygame.draw.rect(win, CORAL, rect, width=2, border_radius=8)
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
    global score, start_ticks, timed_out
    snake_pos = [[WIDTH // 2, HEIGHT // 2]]
    snake_speed = [0, BLOCK_SIZE]
    last_move = [0, BLOCK_SIZE]
    score = 0
    timed_out = False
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
    mode_text = render_shadowed(current()["name"], hud_font, LIGHT_GRAY)
    win.blit(mode_text, (WIDTH - mode_text.get_width() - 16, 12))
    if current()["time_limit"]:
        timer_text = render_shadowed(f"Time: {int(time_left()) + 1}", hud_font, GOLD)
        win.blit(timer_text, (WIDTH // 2 - timer_text.get_width() // 2, 12))


def update_snake():
    global food_pos, score, last_move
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
    return "quit"


def menu():
    selected = 0
    option_count = 4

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
            if result:
                return result

        labels = [
            "Start Game",
            f"Mode: {current()['name']}",
            f"Snake: {current_skin()['name']}",
            "Quit",
        ]

        win.fill(BLACK)
        draw_text("SNAKE", title_font, CORAL, 60)
        pygame.draw.line(win, DARK_GRAY, (150, 170), (WIDTH - 150, 170), 2)

        for index, label in enumerate(labels):
            draw_button(button_rect(index), label, index == selected)
        draw_skin_preview(button_rect(2))

        draw_text(current()["desc"], desc_font, WHITE, 462)
        draw_text("Click or use UP / DOWN and ENTER", hint_font, LIGHT_GRAY, 505)
        draw_text(
            "LEFT / RIGHT or right click changes option", hint_font, LIGHT_GRAY, 533
        )
        draw_text(
            "In game: arrow keys to move, ESC for menu", hint_font, LIGHT_GRAY, 561
        )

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

        win.fill(BLACK)
        draw_text(title, game_over_font, CORAL, 90)
        draw_text(f"Final Score: {score}", option_font, WHITE, 185)
        draw_text(f"Mode: {current()['name']}", desc_font, LIGHT_GRAY, 240)

        for index, rect in enumerate(rects):
            draw_button(rect, labels[index], index == selected)

        draw_text(
            "Shortcuts: R replay, M menu, Q quit", hint_font, LIGHT_GRAY, HEIGHT - 40
        )
        pygame.display.update()
        clock.tick(30)


def run():
    global timed_out
    reset()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                handle_key(event.key)

        draw_objects()
        update_snake()
        if current()["time_limit"] and time_left() <= 0:
            timed_out = True
            return game_over_screen()
        if game_over():
            return game_over_screen()
        pygame.display.update()
        clock.tick(current_fps())


def main():
    global win, clock, hud_font, title_font, option_font
    global desc_font, hint_font, game_over_font
    pygame.init()
    pygame.display.set_caption("Snake")
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    hud_font = make_font(26, bold=True)
    title_font = make_font(88, bold=True)
    option_font = make_font(32, bold=True)
    desc_font = make_font(22)
    hint_font = make_font(20)
    game_over_font = make_font(64, bold=True)

    state = "menu"
    while state != "quit":
        if state == "menu":
            state = menu()
        elif state in ("play", "replay"):
            state = run()
    pygame.quit()


if __name__ == "__main__":
    main()

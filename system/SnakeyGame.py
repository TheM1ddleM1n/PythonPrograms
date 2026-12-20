import random

import pygame

WIDTH, HEIGHT = 600, 600
BLOCK_SIZE = 20
RED = (255, 0, 0)
BLUE = (0, 0, 255)
PURPLE = (51, 51, 255)
CORAL = (255, 102, 102)
TELEPORT_WALLS = True
FPS = 12

win = None
clock = None
score_font = None
game_over_font = None

snake_pos = []
snake_speed = [0, BLOCK_SIZE]
last_move = [0, BLOCK_SIZE]
food_pos = [0, 0]
score = 0


def generate_food():
    while True:
        x = random.randint(0, (WIDTH - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE
        y = random.randint(0, (HEIGHT - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE
        candidate = [x, y]
        if candidate not in snake_pos:
            return candidate


def reset():
    global snake_pos, snake_speed, last_move, food_pos, score
    snake_pos = [[WIDTH // 2, HEIGHT // 2]]
    snake_speed = [0, BLOCK_SIZE]
    last_move = [0, BLOCK_SIZE]
    score = 0
    food_pos = generate_food()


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
    win.fill((0, 0, 0))
    for pos in snake_pos:
        pygame.draw.rect(
            win, CORAL, pygame.Rect(pos[0], pos[1], BLOCK_SIZE, BLOCK_SIZE)
        )
    pygame.draw.rect(
        win, RED, pygame.Rect(food_pos[0], food_pos[1], BLOCK_SIZE, BLOCK_SIZE)
    )
    score_text = score_font.render(f"Your Score: {score}", True, BLUE)
    win.blit(score_text, (20, 20))


def update_snake():
    global food_pos, score, last_move
    last_move = list(snake_speed)
    new_head = [snake_pos[0][0] + snake_speed[0], snake_pos[0][1] + snake_speed[1]]

    if TELEPORT_WALLS:
        if new_head[0] >= WIDTH:
            new_head[0] = 0
        elif new_head[0] < 0:
            new_head[0] = WIDTH - BLOCK_SIZE
        if new_head[1] >= HEIGHT:
            new_head[1] = 0
        elif new_head[1] < 0:
            new_head[1] = HEIGHT - BLOCK_SIZE

    if new_head == food_pos:
        food_pos = generate_food()
        score += 1
    else:
        snake_pos.pop()

    snake_pos.insert(0, new_head)


def game_over():
    if TELEPORT_WALLS:
        return snake_pos[0] in snake_pos[1:]
    return (
        snake_pos[0] in snake_pos[1:]
        or snake_pos[0][0] > WIDTH - BLOCK_SIZE
        or snake_pos[0][0] < 0
        or snake_pos[0][1] > HEIGHT - BLOCK_SIZE
        or snake_pos[0][1] < 0
    )


def game_over_screen():
    win.fill((0, 0, 0))
    game_over_text = game_over_font.render(
        f"GAME OVER! Your Final Score: {score}", True, PURPLE
    )
    win.blit(
        game_over_text,
        (
            WIDTH // 2 - game_over_text.get_width() // 2,
            HEIGHT // 2 - game_over_text.get_height() // 2,
        ),
    )
    pygame.display.update()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return True
                if event.key == pygame.K_q:
                    return False
        clock.tick(30)


def run():
    reset()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                handle_key(event.key)

        draw_objects()
        update_snake()
        if game_over():
            return game_over_screen()
        pygame.display.update()
        clock.tick(FPS)


def main():
    global win, clock, score_font, game_over_font
    pygame.init()
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    score_font = pygame.font.SysFont("poppins", 20)
    game_over_font = pygame.font.SysFont("poppins", 50)
    while run():
        pass
    pygame.quit()


if __name__ == "__main__":
    main()

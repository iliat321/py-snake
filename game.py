import pygame
import random
import sys
from constants import *
from db import Database

class Apple:
    def __init__(self):
        self.position = self.random_position()

    def random_position(self):
        x = random.randint(0, (WIDTH - CELL_SIZE) // CELL_SIZE) * CELL_SIZE
        y = random.randint(0, (HEIGHT - CELL_SIZE) // CELL_SIZE) * CELL_SIZE
        return x, y

    def draw(self, screen):
        pygame.draw.rect(screen, GREEN, (self.position[0], self.position[1], CELL_SIZE, CELL_SIZE))

class Snake:
    def __init__(self):
        self.body = [(CELL_SIZE * 5, CELL_SIZE * 5)]
        self.direction = (CELL_SIZE, 0)
        self.grow = False

    def move(self):
        head_x, head_y = self.body[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)
        self.body.insert(0, new_head)

        if not self.grow:
            self.body.pop()
        else:
            self.grow = False

    def set_direction(self, dir):
        opposite = (-self.direction[0], -self.direction[1])
        if dir != opposite:
            self.direction = dir

    def check_self_collision(self):
        return self.body[0] in self.body[1:]

    def check_wall_collision(self):
        x, y = self.body[0]
        return x < 0 or x >= WIDTH or y < 0 or y >= HEIGHT

    def draw(self, screen):
        for segment in self.body:
            pygame.draw.rect(screen, WHITE, (segment[0], segment[1], CELL_SIZE, CELL_SIZE))

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Игра Змейка")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 30)
        self.db = Database()
        self.nickname = self.get_nickname()
        self.menu()

    def get_nickname(self):
        nickname = ""
        input_active = True

        input_box = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 - 20, 200, 40)

        while input_active:
            self.screen.fill(BLACK)
            self.draw_text("Введите никнейм и нажмите Enter", WIDTH // 2 - 160, HEIGHT // 2 - 60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        if nickname.strip():
                            input_active = False
                    elif event.key == pygame.K_BACKSPACE:
                        nickname = nickname[:-1]
                    else:
                        if len(nickname) < 15 and event.unicode.isprintable():
                            nickname += event.unicode

            pygame.draw.rect(self.screen, WHITE, input_box, 2)
            text_surface = self.font.render(nickname, True, WHITE)
            self.screen.blit(text_surface, (input_box.x + 5, input_box.y + 5))

            pygame.display.flip()
            self.clock.tick(30)

        return nickname

    def draw_text(self, text, x, y, color=WHITE):
        label = self.font.render(text, True, color)
        self.screen.blit(label, (x, y))

    def menu(self):
        menu_items = list(Menu)
        selected_index = 0

        while True:
            selected = menu_items[selected_index]

            self.screen.fill(BLACK)
            self.draw_text(f"Добро пожаловать, {self.nickname}!", WIDTH // 2 - 100, 80)

            for i, option in enumerate(menu_items):
                color = GREEN if i == selected_index else WHITE
                self.draw_text(option.value, WIDTH // 2 - 100, 150 + i * 40, color)

            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        selected_index = (selected_index - 1) % len(menu_items)
                    elif event.key == pygame.K_DOWN:
                        selected_index = (selected_index + 1) % len(menu_items)
                    elif event.key == pygame.K_RETURN:
                        if selected == Menu.StartGame:
                            self.run()
                        elif selected == Menu.ChangeNickname:
                            self.nickname = self.get_nickname()
                        elif selected == Menu.ShowTop:
                            self.show_top()
                        elif selected == Menu.Help:
                            self.show_help()

    def show_top(self):
        top = self.db.get_top()
        show = True

        while show:
            self.screen.fill(BLACK)
            self.draw_text("Топ-5 игроков", WIDTH // 2 - 70, 80)

            for i, (name, score) in enumerate(top):
                self.draw_text(f"{i + 1}. {name} — {score}", WIDTH // 2 - 70, 130 + i * 30)

            self.draw_text("Нажмите ESC для возврата в меню", WIDTH // 2 - 150, 350)
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    show = False

    def show_help(self):
        show = True
        help = [
            "УПРАВЛЕНИЕ:",
            "- Стрелки: движение змейки",
            "- Съедайте зелёные яблоки, чтобы набрать очки",
            "- Не врежьтесь в стены и в себя",
            f"- Победа при достижении {WIN_SCORE} очков",
            "",
            "Нажмите ESC для возврата в меню"
        ]

        while show:
            self.screen.fill(BLACK)
            for i, line in enumerate(help):
                self.draw_text(line, 40, 80 + i * 30)
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    show = False

    def game_over(self, score):
        self.db.save_score(self.nickname, score)
        top_scores = self.db.get_top()

        show = True
        while show:
            self.screen.fill(BLACK)

            self.draw_text(f"Игра окончена! Ваш счёт: {score}", 150, 150)
            self.draw_text("Топ-5 игроков:", 200, 200)

            for i, (name, sc) in enumerate(top_scores):
                self.draw_text(f"{i + 1}. {name} — {sc}", 200, 230 + i * 30)

            self.draw_text("Нажмите Enter для возврата в меню", 120, 400)
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        show = False
                        self.menu()
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()

    def run(self):
        snake = Snake()
        apple = Apple()
        score = 0

        running = True
        while running:
            self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            keys = pygame.key.get_pressed()
            if keys[pygame.K_UP]:
                snake.set_direction((0, -CELL_SIZE))
            elif keys[pygame.K_DOWN]:
                snake.set_direction((0, CELL_SIZE))
            elif keys[pygame.K_LEFT]:
                snake.set_direction((-CELL_SIZE, 0))
            elif keys[pygame.K_RIGHT]:
                snake.set_direction((CELL_SIZE, 0))

            snake.move()

            if snake.check_self_collision() or snake.check_wall_collision():
                self.game_over(score)

            if snake.body[0] == apple.position:
                score += 1
                snake.grow = True
                apple = Apple()

            self.screen.fill(BLACK)

            pygame.draw.rect(self.screen, GRAY, (0, 0, WIDTH, HEIGHT), 4)

            snake.draw(self.screen)
            apple.draw(self.screen)
            self.draw_text(f"{self.nickname}: {score}", 10, 10)

            if score >= WIN_SCORE:
                self.draw_text("Вы победили!", 200, 40)
                self.draw_text("Продолжайте играть, чтобы попасть в топ.", 100, 60)

            pygame.display.flip()

        self.db.close()
        pygame.quit()
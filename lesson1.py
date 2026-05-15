import pygame
import random
import sys

WIDTH = 800
HEIGTH = 700  # Оставил ваше название переменной
FPS = 60
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
GREEN = (0, 255, 0)
BLUE = (0, 120, 255)

pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((WIDTH, HEIGTH))
pygame.display.set_caption("autoraces")
clock = pygame.time.Clock()
font_name = pygame.font.match_font('arial') or pygame.font.get_default_font()

try:
    background = pygame.image.load("images/backround.png").convert()
    pygame.mixer.music.load("sounds/music.mp3")
    pygame.mixer.music.set_volume(0.5)
except Exception:
    # Заглушка на случай отсутствия файлов, чтобы код не падал при тесте
    background = pygame.Surface((WIDTH, HEIGTH))
    background.fill((30, 30, 50))
    pass
bg_y = 0
bg_scroll_speed = 5  # Изменяйте это число для ускорения/замедления прокрутки
bg_h = background.get_height()

class Player(pygame.sprite.Sprite):
    def __init__(self, speed, hp):
        super().__init__()
        try:
            self.image = pygame.image.load("images/mashina.png").convert_alpha()
        except Exception:
            self.image = pygame.Surface((45, 100))
            self.image.fill(YELLOW)
        self.image = pygame.transform.scale(self.image, (45, 100))
        
        self.rect = self.image.get_rect(center=(WIDTH/2, HEIGTH - 100))
        self.speed = speed
        self.max_speed = speed
        self.hp = hp
        self.max_hp = hp
        self.invincible = False
        self.invincible_timer = 0
        
    def update(self):
        keys = pygame.key.get_pressed()
        
        if (keys[pygame.K_a] or keys[pygame.K_LEFT]) and self.rect.left > 0 and self.rect.x > 115:
            self.rect.x -= self.speed
        if (keys[pygame.K_d] or keys[pygame.K_RIGHT]) and self.rect.right < WIDTH and self.rect.x < 645:
            self.rect.x += self.speed
        if (keys[pygame.K_w] or keys[pygame.K_UP]) and self.rect.top > 0:
            self.rect.y -= self.speed
        if (keys[pygame.K_s] or keys[pygame.K_DOWN]) and self.rect.bottom < HEIGTH:
            self.rect.y += self.speed
            
        if self.invincible:
            self.speed = self.max_speed / 2
            now = pygame.time.get_ticks()
            if now - self.invincible_timer > 2000: 
                self.invincible = False
            elif (now // 100) % 2 == 0:
                self.image.set_alpha(128)
            else:
                self.image.set_alpha(255)
        else:
            self.speed = self.max_speed
            self.image.set_alpha(255)
        
    def hit(self):
        self.hp -= 1
        
    def respawn(self):
        self.rect.x = 390
        self.rect.y = 600
        self.hp = self.max_hp
        self.invincible = True
        self.invincible_timer = pygame.time.get_ticks()

class Mob(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        machines = ["images/car.png", "images/mashina.png"]
        try:
            self.image = pygame.image.load(machines[random.randint(0, 1)]).convert_alpha()
        except Exception:
            self.image = pygame.Surface((100, 100))
            self.image.fill((200, 50, 50))
        self.image = pygame.transform.scale(self.image, (45, 100))
        
        self.rect = self.image.get_rect()
        self.speedy = random.randrange(2, 8)
        self.rect.x = random.randrange(200, 600)
        self.rect.y = random.randrange(-100, -10)

    def update(self):
        global score
        self.rect.y += self.speedy
        if self.rect.top > HEIGTH + 10 or self.rect.left < -25 or self.rect.right > WIDTH + 20:
            if self.rect.top > HEIGTH + 10:
                score += 1
            self.rect.x = random.randrange(200, 600)
            self.rect.y = random.randrange(-150, -50)
            self.speedy = random.randrange(4, 9)            

def draw_text(surf, text, size, x, y, color=YELLOW):
    font = pygame.font.Font(font_name, size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.topright = (x, y)
    surf.blit(text_surface, text_rect)

def draw_text_center(surf, text, size, x, y, color=WHITE):
    font = pygame.font.Font(font_name, size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.center = (x, y)
    surf.blit(text_surface, text_rect)

def draw_button(surf, text, rect, active=False):
    color = BLUE if active else (60, 60, 60)
    pygame.draw.rect(surf, color, rect, border_radius=10)
    pygame.draw.rect(surf, WHITE, rect, 2, border_radius=10)
    font = pygame.font.Font(font_name, 26)
    text_surf = font.render(text, True, WHITE)
    text_rect = text_surf.get_rect(center=rect.center)
    surf.blit(text_surf, text_rect)

# Глобальные переменные состояния
game_state = "menu"  # "menu", "playing", "game_over"
game_mode = 0        # 0: Стандарт, 1: 1 столкновение, 2: 20 столкновений
score = 0
collision_count = 0
myPlayer = None
sprites = None 
mobs = None
game_over = False

# Прямоугольники кнопок меню
btn_1 = pygame.Rect(WIDTH//2 - 160, 120, 320, 55)
btn_start = pygame.Rect(WIDTH//2 - 160, 220, 320, 55)
btn_20 = pygame.Rect(WIDTH//2 - 160, 320, 320, 55)

def init_game(mode):
    global score, collision_count, game_mode, myPlayer, sprites, mobs, game_over
    score = 0
    collision_count = 0
    game_mode = mode
    myPlayer = Player(10, 7)
    sprites = pygame.sprite.Group()
    mobs = pygame.sprite.Group()
    sprites.add(myPlayer)
    for i in range(3):
        m = Mob()
        sprites.add(m)
        mobs.add(m)
    game_over = False
    pygame.mixer.music.play(-1)
 
running = True
while running:
    clock.tick(FPS)
    mouse_pos = pygame.mouse.get_pos()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if game_state == "menu":
                if btn_1.collidepoint(mouse_pos):
                    init_game(1)
                    game_state = "playing"
                elif btn_start.collidepoint(mouse_pos):
                    init_game(0)
                    game_state = "playing"
                elif btn_20.collidepoint(mouse_pos):
                    running = False
                    pygame.mixer.music.stop()
            elif game_state == "game_over":
                game_state = "menu"
                pygame.mixer.music.stop()

    # === МЕНЮ ===
    if game_state == "menu":
        screen.fill(BLACK)
        draw_text_center(screen, "АВТОГОНКИ", 45, WIDTH//2, 50, YELLOW)
        
        draw_button(screen, "Режим: до 1 столкновения", btn_1, btn_1.collidepoint(mouse_pos))
        draw_button(screen, "Режим: Стандарт", btn_start, btn_start.collidepoint(mouse_pos))
        draw_button(screen, "Выход из игры", btn_20, btn_20.collidepoint(mouse_pos))
        
        draw_text_center(screen, "Наведите и кликните мышью для выбора", 18, WIDTH//2, HEIGTH - 30, GREEN)
        pygame.display.flip()
        continue

    # === GAME OVER ===
    if game_state == "game_over":
        screen.fill(BLACK)
        if game_mode == 1:
            msg = "Игра окончена! (1 столкновение)"
        elif game_mode == 2:
            msg = "Лимит достигнут! (20 столкновений)"
        else:
            msg = "GAME OVER"
            
        draw_text_center(screen, msg, 40, WIDTH//2, HEIGTH//2 - 30, YELLOW)
        draw_text_center(screen, f"Счёт: {score} | Столкновений: {collision_count}", 28, WIDTH//2, HEIGTH//2 + 20, WHITE)
        draw_text_center(screen, "Кликните, чтобы вернуться в меню", 22, WIDTH//2, HEIGTH//2 + 80, GREEN)
        pygame.display.flip()
        continue

    # === ИГРОВОЙ ПРОЦЕСС ===
    keys = pygame.key.get_pressed()
    if keys[pygame.K_ESCAPE]:
        game_state = "menu"
        pygame.mixer.music.stop()
        continue

    # Обработка столкновений
    hits = pygame.sprite.spritecollide(myPlayer, mobs, False)
    for hit in hits:
        if not myPlayer.invincible:
            myPlayer.hit()
            hit.kill()
            m = Mob()
            sprites.add(m)
            mobs.add(m)
            myPlayer.respawn()
            collision_count += 1

            # Проверка условий режимов
            if game_mode == 1 and collision_count >= 1:
                game_state = "game_over"
            elif game_mode == 2 and collision_count >= 20:
                game_state = "game_over"
            elif myPlayer.hp <= 0:  # Стандартный режим
                game_state = "game_over"

    if game_state == "game_over":
        pygame.mixer.music.stop()
        continue
    
    bg_y = (bg_y + bg_scroll_speed) % bg_h
    screen.blit(background, (0, bg_y))
    screen.blit(background, (0, bg_y - bg_h))


    sprites.update()    
    sprites.draw(screen)
    
    scoreText = f"Score: {score}"
    draw_text(screen, scoreText, 26, WIDTH - 10, 10)
    
    if game_mode == 2:
        mode_info = f"Столкновений: {collision_count}"
        limit = 1 if game_mode == 1 else 20
        draw_text(screen, mode_info, 20, 10, 10, WHITE)
        
    pygame.display.flip()

pygame.quit()
sys.exit()
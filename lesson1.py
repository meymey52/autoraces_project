import pygame
import random

WIDTH = 800
HEIGTH = 700
FPS = 60
black = (0, 0, 0)
white = (255, 255, 255)
YELLOW = (255, 255, 0)
GREEN = (0, 255, 0)



pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((WIDTH, HEIGTH))
pygame.display.set_caption("autoraces")
clock = pygame.time.Clock()
font_name = pygame.font.match_font('arial')
background = pygame.image.load("images/backround.png").convert()

try:
    pygame.mixer.music.load("sounds/music.mp3")
    pygame.mixer.music.set_volume(0.5)
except:
    pass

class Player(pygame.sprite.Sprite):
    def __init__(self, speed, hp):
        super().__init__()
        
        self.image = pygame.image.load("images/mashina.png").convert_alpha()
        self.image = pygame.transform.scale(self.image, (100, 100))
        
        self.rect = self.image.get_rect(center =(WIDTH/2, HEIGTH - 100))
        self.speed = speed
        self.hp = hp
        self.max_hp = hp
        self.last_shot = 0
        self.shoot_delay = 150
        self.invincible = False
        
        
    def update(self):
        keys = pygame.key.get_pressed()
        
        if (keys[pygame.K_a] or keys[pygame.K_LEFT]) and self.rect.left > 0 and self.rect.x>115:
            self.rect.x -= self.speed
        if (keys[pygame.K_d] or keys[pygame.K_RIGHT]) and self.rect.right < WIDTH and self.rect.x<645:
            self.rect.x += self.speed
        if (keys[pygame.K_w] or keys[pygame.K_UP]) and self.rect.top > 0:
            self.rect.y -= self.speed
        if (keys[pygame.K_s] or keys[pygame.K_DOWN]) and self.rect.bottom < HEIGTH:
            self.rect.y += self.speed
        if self.invincible:
            now = pygame.time.get_ticks()
            if now - self.invincible_timer > 2000: 
                self.invincible = False
            elif (now // 100) % 2 == 0:
                self.image.set_alpha(128)
            else:
                self.image.set_alpha(255)
        else:
            self.image.set_alpha(255)
            
    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            return Bullet(self.rect.centerx, self.rect.top)
        return None
            
            
    def hit(self):
        self.hp -= 1
        
        
    def respawn(self):
        #self.rect.center = self.start_pos
        self.rect.x = 390
        self.rect.y = 600
        self.hp = self.max_hp
        self.invincible = True
        self.invincible_timer = pygame.time.get_ticks()
            
            
            
class Mob(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
         
        self.image = pygame.image.load("images/car.png").convert_alpha()
        self.image = pygame.transform.scale(self.image, (100, 100))
        
        self.rect = self.image.get_rect()
        self.speedy = random.randrange(2, 8)
        self.rect.x= random.randrange(200, 600)
        self.rect.y= random.randrange(-100, -10)

        
        
    def update(self):
        self.rect.y += self.speedy
        if self.rect.top > HEIGTH + 10 or self.rect.left <- 25 or self.rect.right > WIDTH + 20:
            self.rect.x = random.randrange(200, 600)
            self.rect.y = random.randrange(-150, -50)
            self.speedy = random.randrange(4, 9)            
        
class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((5, 10))
        self.image.fill(white)
        self.rect = self.image.get_rect()
        self.speed = -7
        self.rect.centerx = x
        self.rect.bottom = y
        
    def update(self):
        self.rect.y += self.speed
        if self.rect.bottom < 0:
            self.kill()  
            
def draw_text(surf, text, size, x, y):
    font = pygame.font.Font(font_name, size)
    text_surface = font.render(text, True, YELLOW)
    text_rect = text_surface.get_rect()
    text_rect.topright = (x, y)
    surf.blit(text_surface, text_rect)
    
def draw_text_center(surf, text, size, x, y):
    font = pygame.font.Font(font_name, size)
    text_surface = font.render(text, True, white)
    text_rect = text_surface.get_rect()
    text_rect.center = (x, y)
    surf.blit(text_surface, text_rect)  
    
def draw_health(surf, x, y, hp, max_hp):
    if hp < 0:
        hp = 0
    pct = hp / max_hp
    BAR_LENGHT = 100
    BAR_HEIGHT = 10
    fill = pct * BAR_LENGHT
    outline_rect = pygame.Rect(x, y, BAR_LENGHT, BAR_HEIGHT)
    fill_rect = pygame.Rect(x, y, fill, BAR_HEIGHT)
    pygame.draw.rect(surf, GREEN, fill_rect)
    pygame.draw.rect(surf, white, outline_rect, 2)
    
def init_game():
    global score, myPlayer, sprites, bullets, mobs, game_over
    score = 0
    myPlayer = Player(10, 7)
    sprites = pygame.sprite.Group()
    mobs = pygame.sprite.Group()
    sprites.add(myPlayer)
    for i in range(3):
        m = Mob()
        sprites.add(m)
        mobs.add(m)
    game_over = False
    
running = True

score = 0

init_game()
pygame.mixer.music.play(-1)
while running:
    clock.tick(FPS)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if game_over:
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_r:
                    init_game()
    
    if game_over:
        screen.fill(black)
        draw_text_center(screen, "game over...", 30, WIDTH/2, HEIGTH/2 + 20)
        pygame.display.flip()
        continue
        
    keys = pygame.key.get_pressed()
    if keys[pygame.K_SPACE]:
        myPlayer.shoot()
        
    ''' hits = pygame.sprite.groupcollide(mobs, myPlayer, True, True)
    for hit in hits:
        score += 1
        m = Mob()
        sprites.add(m)
        mobs.add(m)'''
        
    hits = pygame.sprite.spritecollide(myPlayer, mobs, False)
    for hit in hits:
        if (myPlayer.invincible == False):
            myPlayer.hit()
            hit.kill()
            m = Mob()
            sprites.add(m)
            mobs.add(m)
            myPlayer.respawn()
            if myPlayer.hp <= 0:
                game_over = True
    
    sprites.update()
    screen.blit(background, (0, 0))
    sprites.draw(screen)
    scoreText = f"Score:{score}"
    draw_text(screen, str(scoreText), 26, WIDTH - 10, 10)
    draw_health(screen, 10, 10, myPlayer.hp, myPlayer.max_hp)
    pygame.display.flip()



pygame.quit()


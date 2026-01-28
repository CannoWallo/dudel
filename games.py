import pygame
import random
import math

# ================== НАСТРОЙКИ ==================
WIDTH, HEIGHT = 400, 600
FPS = 60

# Цвета
SKY_BLUE = (210, 230, 250)
GREEN = (76, 187, 23)
BLUE = (0, 191, 255)
RED = (255, 69, 0)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
DARK_BLUE = (0, 0, 139)
LINE_COLOR = (180, 210, 230)

# Физика
BASE_GRAVITY = 0.6
BASE_JUMP = -16
SPRING_JUMP = -32
FRICTION = -0.12
ACCELERATION = 0.8

# ================== ИГРОК ==================
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image_path = "sticker.webp"
        self.load_sprite()
        self.reset()
        self.high_score = 0

    def load_sprite(self):
        try:
            img = pygame.image.load(self.image_path).convert_alpha()
            aspect = img.get_width() / img.get_height()
            self.base_h = 80
            self.base_w = int(self.base_h * aspect)
            self.original_image = pygame.transform.smoothscale(img, (self.base_w, self.base_h))
        except:
            self.original_image = pygame.Surface((40, 60))
            self.original_image.fill((255, 140, 0))
        
        self.image = self.original_image
        self.rect = self.image.get_rect()

    def reset(self):
        self.pos = pygame.Vector2(WIDTH // 2, HEIGHT - 150)
        self.vel = pygame.Vector2(0, 0)
        self.acc = pygame.Vector2(0, 0)
        self.rect.midtop = self.pos
        self.angle = 0
        self.score = 0
        self.speed_multiplier = 1.0

    def update(self):
        self.acc = pygame.Vector2(0, BASE_GRAVITY * self.speed_multiplier)
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]: self.acc.x = -ACCELERATION * self.speed_multiplier
        if keys[pygame.K_RIGHT]: self.acc.x = ACCELERATION * self.speed_multiplier

        self.acc.x += self.vel.x * FRICTION
        self.vel += self.acc
        self.pos += self.vel + 0.5 * self.acc

        if self.pos.x > WIDTH: self.pos.x = 0
        if self.pos.x < 0: self.pos.x = WIDTH

        self.rect.midtop = self.pos

        # Плавный наклон при движении
        target_angle = -self.vel.x * 3
        self.angle += (target_angle - self.angle) * 0.1
        
        flipped_img = self.original_image
        if self.vel.x < -0.1:
            flipped_img = pygame.transform.flip(self.original_image, True, False)
        
        self.image = pygame.transform.rotate(flipped_img, self.angle)
        self.rect = self.image.get_rect(center=self.rect.center)

# ================== ОБЪЕКТЫ ==================
class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, p_type="normal"):
        super().__init__()
        self.type = p_type
        self.rect = pygame.Rect(x, y, 75, 16)
        self.speed = random.choice([-2, 2])
        self.has_spring = random.random() > 0.88 and p_type == "normal"
        self.active = True

    def update(self, shift, mult):
        self.rect.y += shift
        if self.type == "moving":
            self.rect.x += self.speed * mult
            if self.rect.left <= 0 or self.rect.right >= WIDTH:
                self.speed *= -1

    def draw(self, screen):
        if not self.active: return
        color = GREEN if self.type == "normal" else BLUE if self.type == "moving" else RED
        pygame.draw.rect(screen, color, self.rect, border_radius=6)
        if self.has_spring:
            pygame.draw.rect(screen, YELLOW, (self.rect.centerx-12, self.rect.y-10, 24, 10), border_radius=4)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((10, 10), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (50, 50, 50), (5, 5), 5)
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.Vector2(x, y)
        self.vel = -15

    def update(self, shift):
        self.pos.y += self.vel + shift
        self.rect.center = self.pos
        if self.rect.bottom < 0:
            self.kill()

class Enemy(pygame.sprite.Sprite):
    def __init__(self, y):
        super().__init__()
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        pygame.draw.circle(self.image, RED, (20, 20), 20)
        pygame.draw.circle(self.image, WHITE, (13, 15), 5)
        pygame.draw.circle(self.image, WHITE, (27, 15), 5)
        self.rect = self.image.get_rect()
        self.pos = pygame.Vector2(random.randint(50, WIDTH-50), y)
        self.offset = random.uniform(0, math.pi * 2)

    def update(self, shift):
        self.pos.y += shift
        self.pos.x += math.sin(pygame.time.get_ticks() * 0.005 + self.offset) * 3
        self.rect.center = self.pos
        if self.rect.top > HEIGHT:
            self.kill()

# ================== ГЛАВНЫЕ ФУНКЦИИ ==================
def draw_grid(screen):
    for x in range(0, WIDTH, 25): pygame.draw.line(screen, LINE_COLOR, (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, 25): pygame.draw.line(screen, LINE_COLOR, (0, y), (WIDTH, y))

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Doodle Jump Evolution")
    clock = pygame.time.Clock()
    
    font_small = pygame.font.SysFont("Verdana", 18, bold=True)
    font_big = pygame.font.SysFont("Verdana", 42, bold=True)

    player = Player()
    platforms = []
    bullets = pygame.sprite.Group()
    enemies = pygame.sprite.Group()

    def spawn_platform(y):
        r = random.random()
        t = "breakable" if r > 0.92 else "moving" if r > 0.78 else "normal"
        return Platform(random.randint(0, WIDTH-75), y, t)

    def reset_game():
        player.reset()
        platforms.clear(); bullets.empty(); enemies.empty()
        y = HEIGHT - 50
        for _ in range(12):
            platforms.append(spawn_platform(y))
            y -= 90

    reset_game()
    game_state = "MENU"

    while True:
        screen.fill(SKY_BLUE)
        draw_grid(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); return
            
            if event.type == pygame.KEYDOWN:
                if game_state == "MENU" and event.key == pygame.K_SPACE:
                    reset_game()
                    game_state = "PLAYING"
                elif game_state == "PLAYING" and event.key == pygame.K_SPACE:
                    bullets.add(Bullet(player.rect.centerx, player.rect.top))
                elif game_state == "GAMEOVER" and event.key == pygame.K_r:
                    reset_game()
                    game_state = "PLAYING"

        if game_state == "MENU":
            # Анимация прыжка персонажа в меню
            # Используем синус для вертикального смещения
            jump_offset = math.sin(pygame.time.get_ticks() * 0.006) * 20
            
            # Отрисовка элементов меню
            title = font_big.render("DOODLE JUMP", True, DARK_BLUE)
            start_hint = font_small.render("Press SPACE to Start", True, GREEN)
            high_score_txt = font_small.render(f"High Score: {player.high_score}", True, RED)

            # Рисуем персонажа с учетом смещения
            char_pos = (WIDTH//2 - player.base_w//2, 230 + jump_offset)
            screen.blit(player.original_image, char_pos)
            
            # Текст
            screen.blit(title, (WIDTH//2 - title.get_width()//2, 130))
            screen.blit(start_hint, (WIDTH//2 - start_hint.get_width()//2, 380))
            screen.blit(high_score_txt, (WIDTH//2 - high_score_txt.get_width()//2, 430))

        elif game_state == "PLAYING":
            # Основная логика игры
            mult = 1.0 + max(0, (player.score - 50) // 70) * 0.25
            player.speed_multiplier = mult
            player.update()

            shift = 0
            if player.pos.y < HEIGHT // 2:
                shift = (HEIGHT // 2 - player.pos.y) * 0.15
                player.pos.y += shift

            bullets.update(shift)
            enemies.update(shift)
            for p in platforms[:]:
                p.update(shift, mult)
                if p.rect.top > HEIGHT:
                    platforms.remove(p)
                    min_y = min(pl.rect.y for pl in platforms)
                    platforms.append(spawn_platform(min_y - 90))
                    player.score += 1
                    if random.random() > 0.96: enemies.add(Enemy(-50))

            if player.vel.y > 0:
                for p in platforms:
                    if p.active and player.rect.colliderect(p.rect):
                        if player.rect.bottom <= p.rect.top + 20:
                            jump = SPRING_JUMP if p.has_spring else BASE_JUMP
                            player.vel.y = jump * (mult ** 0.3)
                            if p.type == "breakable": p.active = False

            if pygame.sprite.spritecollide(player, enemies, False):
                game_state = "GAMEOVER"
            
            pygame.sprite.groupcollide(bullets, enemies, True, True)

            for p in platforms: p.draw(screen)
            enemies.draw(screen)
            bullets.draw(screen)
            screen.blit(player.image, player.rect)

            # UI во время игры
            screen.blit(font_small.render(f"Score: {player.score}", True, DARK_BLUE), (20, 20))
            screen.blit(font_small.render(f"Speed: x{mult:.2f}", True, RED), (20, 45))

            if player.pos.y > HEIGHT:
                game_state = "GAMEOVER"
                if player.score > player.high_score:
                    player.high_score = player.score

        elif game_state == "GAMEOVER":
            txt = font_small.render("GAME OVER! Press 'R' to Restart", True, RED)
            score_res = font_small.render(f"Final Score: {player.score}", True, DARK_BLUE)
            screen.blit(txt, (WIDTH // 2 - txt.get_width()//2, HEIGHT // 2 - 20))
            screen.blit(score_res, (WIDTH // 2 - score_res.get_width()//2, HEIGHT // 2 + 20))

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()
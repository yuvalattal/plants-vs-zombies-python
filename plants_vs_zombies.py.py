import pygame, random, sys

pygame.init()
WIDTH, HEIGHT = 800, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Plants vs Zombies")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 40)

# Colors
GREEN = (0,200,0)
YELLOW = (255,220,0)
GRAY = (120,120,120)
WHITE = (255,255,255)

# Classes
class Plant(pygame.sprite.Sprite):
    def __init__(self, x, y, plant_type="peaShooter"):
        super().__init__()
        self.type = plant_type
        self.image = pygame.Surface((40,40))
        if plant_type=="peaShooter":
            self.image.fill(GREEN)
        elif plant_type=="sunflower":
            self.image.fill(YELLOW)
        elif plant_type=="cactus":
            self.image.fill((0,150,0))
        self.rect = self.image.get_rect(center=(x,y))
        self.timer = 0
    def update(self):
        self.timer += 1
        if self.type=="peaShooter" and self.timer>60:
            peas.add(Pea(self.rect.centerx, self.rect.centery))
            self.timer=0
        elif self.type=="cactus" and self.timer>40:
            peas.add(Pea(self.rect.centerx, self.rect.centery,strong=True))
            self.timer=0
        elif self.type=="sunflower" and self.timer>180:
            suns.add(Sun(self.rect.centerx, self.rect.centery))
            self.timer=0

class Pea(pygame.sprite.Sprite):
    def __init__(self, x, y, strong=False):
        super().__init__()
        self.image = pygame.Surface((10,10))
        self.image.fill((0,100,0) if strong else YELLOW)
        self.rect = self.image.get_rect(center=(x,y))
        self.strong = strong
    def update(self):
        self.rect.x += 5
        if self.rect.x > WIDTH: self.kill()

class Zombie(pygame.sprite.Sprite):
    def __init__(self, y, speed):
        super().__init__()
        self.image = pygame.Surface((40,60))
        self.image.fill(GRAY)
        self.rect = self.image.get_rect(center=(WIDTH+20,y))
        self.speed = speed
    def update(self):
        self.rect.x -= self.speed
        if self.rect.x < 0:
            global lives
            lives -= 1
            self.kill()

class Sun(pygame.sprite.Sprite):
    def __init__(self,x,y):
        super().__init__()
        self.image = pygame.Surface((20,20))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect(center=(x,y))

# Groups
plants = pygame.sprite.Group()
peas = pygame.sprite.Group()
zombies = pygame.sprite.Group()
suns = pygame.sprite.Group()

# Variables
lives = 5
score = 0
sunCount = 150
game_state = "start"  # start, play, end
plant_choice = "peaShooter"
difficulty = "easy"

def draw_text(text, x, y, color=(0,0,0)):
    img = font.render(text, True, color)
    screen.blit(img, (x,y))

def reset_game():
    global lives, score, sunCount, plants, peas, zombies, suns
    lives = 5
    score = 0
    sunCount = 150
    plants.empty(); peas.empty(); zombies.empty(); suns.empty()

# Game loop
running = True
while running:
    screen.fill(WHITE)
    for event in pygame.event.get():
        if event.type == pygame.QUIT: running=False
        if game_state == "play":
            if event.type == pygame.MOUSEBUTTONDOWN:
                x,y = event.pos
                cost = 100 if plant_choice=="peaShooter" else 50 if plant_choice=="sunflower" else 150
                if sunCount>=cost:
                    plants.add(Plant(x,y,plant_choice))
                    sunCount-=cost
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1: plant_choice="peaShooter"
                if event.key == pygame.K_2: plant_choice="sunflower"
                if event.key == pygame.K_3: plant_choice="cactus"
        if game_state == "start":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1: difficulty="easy"; game_state="play"; reset_game()
                if event.key == pygame.K_2: difficulty="medium"; game_state="play"; reset_game()
                if event.key == pygame.K_3: difficulty="hard"; game_state="play"; reset_game()
        if game_state == "end" and event.type == pygame.MOUSEBUTTONDOWN:
            game_state = "start"

    if game_state == "start":
        draw_text("🌻 Plants vs Zombies 🌻", 250, 100)
        draw_text("Choose difficulty level:", 300, 160)
        draw_text("1 - Easy | 2 - Medium | 3 - Hard", 220, 200)
        draw_text("In game: keys 1-3 to choose plant", 200, 240)
    elif game_state == "play":
        # Difficulty affects speed and spawn rate
        if difficulty=="easy":
            speed=1; chance=200   # slower zombies, appear less often
        elif difficulty=="medium":
            speed=1; chance=150   # still slow, appear a bit more
        else:
            speed=2; chance=100   # harder, but not too fast

        if random.randint(1,chance)==1:
            zombies.add(Zombie(random.choice([80,160,240,320]),speed))

        plants.update(); peas.update(); zombies.update(); suns.update()
        for pea in peas:
            hit = pygame.sprite.spritecollide(pea, zombies, True)
            if hit:
                pea.kill()
                # More rewarding points
                score += 20 if pea.strong else 10

                # Sometimes also give sun points, more in harder levels
                if random.randint(1,3) == 1:   # 1 out of 3 chance
                    sun_bonus = 25
                    if difficulty == "medium":
                        sun_bonus = 35
                    elif difficulty == "hard":
                        sun_bonus = 50
                    sunCount += sun_bonus

        for sun in suns:
            if pygame.mouse.get_pressed()[0] and sun.rect.collidepoint(pygame.mouse.get_pos()):
                sunCount+=25; sun.kill()

        plants.draw(screen); peas.draw(screen); zombies.draw(screen); suns.draw(screen)
        draw_text(f"Lives: {lives}", 10, 10)
        draw_text(f"Score: {score}", 10, 50)
        draw_text(f"Sun: {sunCount}", 10, 90)
        draw_text(f"Selected plant: {plant_choice}", 10, 130)
        draw_text(f"Difficulty: {difficulty}", 10, 170)

        if lives <= 0: game_state = "end"
    elif game_state == "end":
        draw_text("Game Over!", 320, 150)
        draw_text(f"Final Score: {score}", 320, 200)
        draw_text("Click to restart", 220, 250)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
import pygame
from random import randint


class Sprite:
    def __init__(self, center, image):
        self.image = image
        self.rect = image.get_frect(center=center)

    def render(self):
        surface.blit(self.image, self.rect.move(0, -offset_y))

class Platform(Sprite):
    def update(self):
        pass

class DisappearingPlatform(Platform):
    def update(self):
        if self.rect.colliderect(player.rect) and player.velocity_y > 0:
            platforms.remove(self)

class MovingPlatform(Platform):
    def __init__(self, center, image, speed):
        super().__init__(center, image)
        self.speed = speed

    def update(self):
        self.rect.x += self.speed
        if self.rect.right >= 400:
            self.rect.right = 400
            self.speed = -self.speed
        if self.rect.right <= 0:
            self.rect.right = 0
            self.speed = -self.speed



class Player(Sprite):
    def __init__(self, center, image, speed, gravity, jump_power):
        super().__init__(center, image)
        self.original_image = image.copy()
        self.gravity = gravity
        self.jump_power = jump_power
        self.speed = speed
        self.velocity_y = 0

    def update(self, platforms: list[Sprite]):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.rect.x -= self.speed
            self.image = self.original_image.copy()
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.rect.x += self.speed
            self.image = pygame.transform.flip(self.original_image, True, False)
        if self.rect.left > 400:
            self.rect.right = 0
        if self.rect.right < 0:
            self.rect.left = 400

        self.velocity_y += self.gravity
        self.rect.y += self.velocity_y

        for platform in platforms:
            if player.rect.colliderect(platform.rect) and self.velocity_y > 0:
                self.rect.bottom = platform.rect.top
                self.velocity_y = -self.jump_power

def spawn_platforms():
    platforms.clear()
    platforms.append(Platform([200,570],platform_image))
    for i in range(int(600 / platform_step)):
        x = randint(platform_image.width // 2, 400 - platform_image.width // 2)
        y = platform_step * (i + 1)
        platforms.append(Platform([x,y], platform_image))
        jump_sound.play()
    
pygame.init()

pygame.mixer.music.load("background.mp3")
pygame.mixer.music.set_volume(0.1)
pygame.mixer.music.play(-1)

fall_sound = pygame.Sound("fall.mp3")
fall_sound.set_volume(0.4)
jump_sound = pygame.Sound("jump.wav")
jump_sound.set_volume(0.4)

font = pygame.Font(None, 64)
font_small = pygame.Font(None, 32)

window = pygame.Window("Doodle Jump", [400, 600])
surface = window.get_surface()
clock = pygame.Clock()

background_image = pygame.image.load("крабс.png").convert_alpha()
background_image = pygame.transform.scale(background_image, [400, 600])

player_image = pygame.image.load("губкабоб.png").convert_alpha()
player_image = pygame.transform.scale(player_image, [50, 50])
player = Player([200, 500], player_image, 5, 0.97, 20)

platform_image = pygame.image.load("бургер.png").convert_alpha()
platform_image = pygame.transform.scale(platform_image, [100, 100])
platforms = [Sprite([200, 550], platform_image), Sprite([200, 350], platform_image)]

running = True
lose = False
offset_y = 0
platform_step = player.jump_power**2 /(3 * player.gravity)
spawn_platforms()

while running:
    for event in pygame.event.get():
        if event.type == pygame.WINDOWCLOSE:
            running = False
        elif event.type == pygame.KEYDOWN:
            if lose and event.key == pygame.K_r:
                lose = False
                offset_y = 0
                spawn_platforms()
                player.rect.center = [200, 500]
                player.velocity_y = 0

    if not lose:
        player.update(platforms)
        lose = player.rect.top - offset_y >= 600
        if player.rect.y - offset_y < 200:
            offset_y = player.rect.y - 200

        if platforms[-1].rect.top - offset_y > platform_step:
            x = randint(platform_image.width // 2, 400 - platform_image.width // 2)
            r = randint(1, 100)
            if r <= 60:
                platforms.append(Platform([x, offset_y], platform_image))
            elif r <= 80:
                platforms.append(DisappearingPlatform([x, offset_y], platform_image))
            elif r <= 100:
                platforms.append(MovingPlatform([x, offset_y], platform_image, randint(2, 10)))

        for platform in platforms:
            platform.update()
            if platform.rect.top - offset_y >= 600:
                platforms.remove(platform)

    surface.blit(background_image)
    for platform in platforms:
        platform.render()
    player.render()

    if lose:
        pygame.draw.rect(surface, "white", [(50, 200), (300, 200)])
        pygame.draw.rect(surface, "black", [(50, 200), (300, 200)], 2)
        img_text = font.render(str(round(-offset_y/10)), True, "black")
        surface.blit(img_text, img_text.get_rect(midtop=[200, 210]))

        txt = "Нажмите r, чтобы начать \n заново"
        img_txt = font_small.render(txt, True, "black")
        surface.blit(img_txt, img_txt.get_rect(midtop=[200, 300]))
    else:
        img_text = font.render(str(round(-offset_y/10)), True, "black")
        surface.blit(img_text, img_text.get_rect(midtop=[200, 10]))

    window.flip()
    clock.tick(60)
import pygame
import sys
from settings import *

class Wall(pygame.sprite.Sprite):
    def __init__(self, pos, groups):
        super().__init__(groups)
        self.image = pygame.Surface((TILESIZE, TILESIZE))
        self.image.fill(WALL_COLOR)
        self.rect = self.image.get_rect(topleft=pos)


class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups, obstacle_sprites):
        super().__init__(groups)
        self.image = pygame.Surface((TILESIZE, TILESIZE))
        self.image.fill(PLAYER_COLOR)
        self.rect = self.image.get_rect(topleft=pos)

        # Рух
        self.direction = pygame.math.Vector2()
        self.speed = 5
        self.obstacle_sprites = obstacle_sprites

    def input(self):
        keys = pygame.key.get_pressed()

        # Рух по вертикалі
        if keys[pygame.K_UP]:
            self.direction.y = -1
        elif keys[pygame.K_DOWN]:
            self.direction.y = 1
        else:
            self.direction.y = 0

        # Рух по горизонталі
        if keys[pygame.K_RIGHT]:
            self.direction.x = 1
        elif keys[pygame.K_LEFT]:
            self.direction.x = -1
        else:
            self.direction.x = 0

    def move(self):
        # Нормалізація (щоб гравець не рухався швидше по діагоналі)
        if self.direction.magnitude() != 0:
            self.direction = self.direction.normalize()

        # Рух по X та перевірка зіткнень
        self.rect.x += self.direction.x * self.speed
        self.collision('horizontal')

        # Рух по Y та перевірка зіткнень
        self.rect.y += self.direction.y * self.speed
        self.collision('vertical')

    def collision(self, direction):
        for sprite in self.obstacle_sprites:
            if sprite.rect.colliderect(self.rect):
                if direction == 'horizontal':
                    if self.direction.x > 0:  # Рухаємось вправо
                        self.rect.right = sprite.rect.left
                    if self.direction.x < 0:  # Рухаємось вліво
                        self.rect.left = sprite.rect.right

                if direction == 'vertical':
                    if self.direction.y > 0:  # Рухаємось вниз
                        self.rect.bottom = sprite.rect.top
                    if self.direction.y < 0:  # Рухаємось вгору
                        self.rect.top = sprite.rect.bottom

    def update(self):
        self.input()
        self.move()


class Enemy(pygame.sprite.Sprite):
    def __init__(self, pos, groups):
        super().__init__(groups)
        self.image = pygame.Surface((TILESIZE, TILESIZE))
        self.image.fill(ENEMY_COLOR)
        self.rect = self.image.get_rect(topleft=pos)
        self.speed = 2

    def update(self, player):
        # Дуже проста логіка: ворог завжди йде в сторону гравця
        if player.rect.x > self.rect.x: self.rect.x += self.speed
        if player.rect.x < self.rect.x: self.rect.x -= self.speed
        if player.rect.y > self.rect.y: self.rect.y += self.speed
        if player.rect.y < self.rect.y: self.rect.y -= self.speed


# --- ГОЛОВНИЙ КЛАС ГРИ ---

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Проста RPG для навчання")
        self.clock = pygame.time.Clock()

        # Групи спрайтів (для зручного малювання та перевірки колізій)
        self.all_sprites = pygame.sprite.Group()
        self.obstacle_sprites = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()

        self.create_map()

    def create_map(self):
        # Читаємо текстовий масив і створюємо об'єкти
        for row_index, row in enumerate(LEVEL_MAP):
            for col_index, col in enumerate(row):
                x = col_index * TILESIZE
                y = row_index * TILESIZE

                if col == 'X':
                    Wall((x, y), [self.all_sprites, self.obstacle_sprites])
                elif col == 'P':
                    self.player = Player((x, y), [self.all_sprites], self.obstacle_sprites)
                elif col == 'E':
                    Enemy((x, y), [self.all_sprites, self.enemies])

    def run(self):
        while True:
            # Обробка подій (наприклад, закриття вікна)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            # 1. Заливка фону
            self.screen.fill(BG_COLOR)

            # 2. Оновлення логіки (рух гравця та ворогів)
            self.player.update()
            self.enemies.update(self.player)

            # 3. Малювання всіх об'єктів
            self.all_sprites.draw(self.screen)

            # 4. Оновлення екрану та контроль кадрів
            pygame.display.update()
            self.clock.tick(FPS)


if __name__ == '__main__':
    game = Game()
    game.run()
"""Модуль игры 'Змейка' на Pygame."""

from random import randint

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета:
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

# Скорость игры:
SPEED = 15

# Глобальные переменные (требование структуры проекта):
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption("Змейка")
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс для всех игровых объектов."""

    def __init__(self, position=(0, 0)):
        """Инициализация базового объекта.

        Args:
            position: Кортеж координат (x, y) начальной позиции.
        """
        self.position = position
        self.body_color = None

    def draw(self):
        """Отрисовка объекта на экране."""
        pass


class Apple(GameObject):
    """Класс яблока — цели для змейки."""

    def __init__(self, position=(0, 0)):
        """Инициализация яблока.

        Args:
            position: Кортеж координат (x, y) позиции яблока.
        """
        super().__init__(position)
        self.body_color = APPLE_COLOR

    def draw(self):
        """Отрисовка яблока с цветной рамкой."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

    def randomize_position(self):
        """Устанавливает случайную позицию яблока на сетке."""
        self.position = (
            randint(0, GRID_WIDTH - 1) * GRID_SIZE,
            randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
        )


class Snake(GameObject):
    """Класс змейки — управляемого игроком объекта."""

    def __init__(self, position=(0, 0)):
        """Инициализация змейки.

        Args:
            position: Кортеж координат (x, y) начальной позиции головы.
        """
        super().__init__(position)
        self.body_color = SNAKE_COLOR
        self.positions = [position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def update_direction(self):
        """Применяет отложенное направление движения."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def get_head_position(self):
        """Возвращает текущую позицию головы змейки.

        Returns:
            tuple[int, int]: Координаты головы (x, y).
        """
        return self.positions[0]

    def move(self):
        """Перемещает змейку в текущем направлении.

        При проходе сквозь границы экрана змейка телепортируется
        на противоположную сторону. Хвост удаляется автоматически.
        """
        head_x, head_y = self.get_head_position()
        dir_x, dir_y = self.direction

        new_head = (
            (head_x + dir_x * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dir_y * GRID_SIZE) % SCREEN_HEIGHT,
        )

        self.last = self.positions[-1]
        self.positions.insert(0, new_head)

        # Удаляем хвост (рост обрабатывается отдельно в main)
        if len(self.positions) > 1:
            self.positions.pop()

    def reset(self):
        """Сбрасывает змейку в начальное состояние."""
        self.__init__()

    def check_self_collision(self):
        """Проверяет столкновение головы змейки с её телом.

        Returns:
            bool: True, если голова пересекает любой сегмент тела.
        """
        head = self.get_head_position()
        return head in self.positions[1:]

    def draw(self):
        """Отрисовывает змейку и очищает след от хвоста."""
        for position in self.positions[:-1]:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

        head_rect = pygame.Rect(
            self.get_head_position(), (GRID_SIZE, GRID_SIZE)
        )
        pygame.draw.rect(screen, self.body_color, head_rect)
        pygame.draw.rect(screen, BORDER_COLOR, head_rect, 1)

        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)


def handle_keys(game_object):
    """Обрабатывает события клавиатуры и закрытия окна.

    Args:
        game_object: Объект змейки для обновления направления.
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pygame.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pygame.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Точка входа в игру. Запускает основной игровой цикл."""
    snake = Snake(((SCREEN_WIDTH // 2), (SCREEN_HEIGHT // 2)))
    apple = Apple()
    apple.randomize_position()

    while True:
        clock.tick(SPEED)

        handle_keys(snake)
        snake.update_direction()
        snake.move()

        # Проверка поедания яблока и рост
        if snake.get_head_position() == apple.position:
            # Восстанавливаем удаленный хвост (эффект роста)
            snake.positions.append(snake.last)
            apple.randomize_position()
            # Убедимся, что яблоко не появилось внутри змейки
            while apple.position in snake.positions:
                apple.randomize_position()

        if snake.check_self_collision():
            print("Game Over! Змейка врезалась в себя.")
            break

        screen.fill(BOARD_BACKGROUND_COLOR)
        snake.draw()
        apple.draw()
        pygame.display.flip()


if __name__ == "__main__":
    main()

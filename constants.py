import enum

WIDTH, HEIGHT = 600, 600
CELL_SIZE = 20
FPS = 15
WIN_SCORE = 15

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
RED = (200, 0, 0)
GRAY = (50, 50, 50)

class Menu(enum.Enum):
    StartGame = "Начать игру"
    ChangeNickname = "Изменить никнейм"
    ShowTop = "Посмотреть топ"
    Help = "Как играть"

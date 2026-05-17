import pygame
import sys
import os
import asyncio

def resource_path(filename):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, filename)

def load_and_scale_image(filename, size, colorkey = None):
    try:
        image = pygame.image.load(resource_path(filename)).convert_alpha()
        scaled_image = pygame.transform.scale(image, size)
        return scaled_image
    except pygame.error:
        print(f"【警告】画像の読み込みに失敗しました: {filename}")
        print("画像ファイルがコードと同じフォルダにあるか確認してください。")
        sys.exit()


class GyreGame:
    def __init__(self):
        self.board = [0] * 16
        self.current_color = 1
        self.selected_idx = None
        self.has_moved_opponent = False
        self.needs_rotation = False
        self.full_board_rotations = 0

    def rotate_board(self):
        if not self.needs_rotation:
            return

        new_board = self.board[:]

        outer_path = [0, 4, 8, 12, 13, 14, 15, 11, 7, 3, 2, 1]
        for i in range(len(outer_path)):
            current_idx = outer_path[i]
            new_idx = outer_path[(i + 1) % 12]
            new_board[new_idx] = self.board[current_idx]

        inner_path = [5, 9, 10, 6]
        for i in range(len(inner_path)):
            current_idx = inner_path[i]
            new_idx = inner_path[(i + 1) % 4]
            new_board[new_idx] = self.board[current_idx]

        self.board = new_board

        if 0 not in self.board:
            self.full_board_rotations += 1

        self.needs_rotation = False

    def handle_click(self,mouse_x,mouse_y):
        if self.needs_rotation:
            return

        if mouse_x < 400 and mouse_y < 400:
            col = mouse_x // 100
            row = mouse_y // 100
            idx = row * 4 + col

            opponent_color = 2 if self.current_color == 1 else 1

            if self.selected_idx is not None:
                if idx == self.selected_idx:
                    self.selected_idx = None
                elif self.board[idx] == 0 and self.is_adjacent(self.selected_idx,idx):
                    self.board[idx] = opponent_color
                    self.board[self.selected_idx] = 0
                    self.selected_idx = None
                    self.has_moved_opponent = True
                else:
                    print("そこには移動できません")

            else:
                if self.board[idx] == opponent_color and not self.has_moved_opponent:
                    self.selected_idx = idx
                elif self.board[idx] == 0:
                    self.board[idx] = self.current_color
                    self.needs_rotation = True

                    self.current_color = opponent_color #ターン交代
                    self.has_moved_opponent = False

    def draw(self,screen,board_img, blue_crystal_img, red_crystal_img):
        screen.blit(board_img,(0,0))
        for i in range(16):
            row = i // 4
            col = i % 4

            x = col * 100 + 50
            y = row * 100 + 50

            if self.board[i] == 1:
                crystal_x = x - 40
                crystal_y = y - 40
                screen.blit(blue_crystal_img, (crystal_x, crystal_y))
            elif self.board[i] == 2:
                crystal_x = x - 40
                crystal_y = y - 40
                screen.blit(red_crystal_img, (crystal_x, crystal_y))

            if i == self.selected_idx:
                pygame.draw.circle(screen,(255,255,0),(x,y),45,5)

    def is_adjacent(self,idx1,idx2):
        row1, col1 = idx1 //4, idx1 % 4
        row2, col2 = idx2 //4, idx2 % 4
        return abs(row1 - row2) + abs(col1 - col2) == 1

    def check_win(self):
        win_patterns = [
            [0,1,2,3],[4,5,6,7],[8,9,10,11],[12,13,14,15],
            [0,4,8,12],[1,5,9,13],[2,6,10,14],[3,7,11,15],
            [0,5,10,15],[3,6,9,12]
        ]

        win_1 = False
        win_2 = False

        for pattern in win_patterns:
            p1, p2, p3, p4 = pattern

            if self.board[p1] == self.board[p2] == self.board[p3] == self.board[p4] != 0:
                if self.board[p1] == 1:
                    win_1 = True
                elif self.board[p2] == 2:
                    win_2 = True

        if win_1 and win_2:
            return 3
        elif win_1:
            return 1
        elif win_2:
            return 2
        elif self.full_board_rotations >= 5:
            return 3

        return 0

    async def play_rotation_animation(self,screen,board_img,blue_crystal_img,red_crystal_img):
        moves = []

        outer_path = [0, 4, 8, 12, 13, 14, 15, 11, 7, 3, 2, 1]
        for i in range(len(outer_path)):
            curr_idx = outer_path[i]
            next_idx = outer_path[(i + 1) % 12]
            if self.board[curr_idx] != 0:
                moves.append({
                    'color':self.board[curr_idx],
                    'start_x':(curr_idx % 4) * 100 + 50,
                    'start_y': (curr_idx // 4) * 100 + 50,
                    'end_x': (next_idx % 4) * 100 + 50,
                    'end_y': (next_idx // 4) * 100 + 50
                })

        inner_path = [5, 9, 10, 6]
        for i in range(len(inner_path)):
            curr_idx = inner_path[i]
            next_idx = inner_path[(i + 1) % 4]
            if self.board[curr_idx] != 0:
                moves.append({
                    'color': self.board[curr_idx],
                    'start_x': (curr_idx % 4) * 100 + 50,
                    'start_y': (curr_idx // 4) * 100 + 50,
                    'end_x': (next_idx % 4) * 100 + 50,
                    'end_y': (next_idx // 4) * 100 + 50
                })

        frames = 30
        clock = pygame.time.Clock()

        for step in range(1, frames + 1):
            screen.blit(board_img, (0,0))

            for m in moves:
                progress = step / frames
                curr_x = m['start_x'] + (m['end_x'] - m['start_x']) * progress
                curr_y = m['start_y'] + (m['end_y'] - m['start_y']) * progress
                img = blue_crystal_img if m['color'] == 1 else red_crystal_img
                screen.blit(img, (curr_x - 40, curr_y - 40))

            pygame.display.update()
            await asyncio.sleep(1/60)
        self.rotate_board()

async def main():
    pygame.init()
    screen = pygame.display.set_mode((400,500))
    pygame.display.set_caption('Gyre')

    board_img = load_and_scale_image("board_gyre.png", (400, 400))
    blue_crystal_img = load_and_scale_image("crystal_blue.png", (80, 80))
    red_crystal_img = load_and_scale_image("crystal_red.png", (80, 80))
    title_img = load_and_scale_image("title_gyre.png",(400,500), colorkey = "auto")

    background_color = board_img.get_at((10, 10))

    font = pygame.font.Font("font.ttf", 50)
    medium_font = pygame.font.Font("font.ttf", 26) # ⭕ Font("font.ttf", サイズ) に変更！
    small_font = pygame.font.Font("font.ttf", 20)  # ⭕ Font("font.ttf", サイズ) に変更！

    START_BTN_RECT = pygame.Rect(100, 390, 200, 55) # これだけ残す

    def draw_rule_scene(screen):
        screen.fill((28, 30, 48))

        # タイトル
        title_surf = medium_font.render("ルール説明", True, (240, 240, 240))
        screen.blit(title_surf, title_surf.get_rect(center=(200, 60)))

        # ルール文（あなたの作ったGyre/Orbitoのルールです！）
        rules = [
            "① 交互に自分の駒を空きマスに置きます。",
            "② 置く前に1度だけ、相手の駒を",
            "　 隣の空きマスに移動できます。",
            "③ ターン終了時、盤面が回転します！",
            "　 (画面をタップして回転)",
            "④ 縦・横・斜めのいずれかに",
            "　 自分の駒を4つ並べたら勝利です！"
        ]

        # テキストを順番に描画
        start_y = 120
        for i, text in enumerate(rules):
            rule_surf = small_font.render(text, True, (200, 200, 220))
            screen.blit(rule_surf, (20, start_y + i * 35))

        # スタートボタン
        pygame.draw.rect(screen, (70, 170, 90), START_BTN_RECT, border_radius=10)
        start_label = medium_font.render("ゲーム開始", True, (255, 255, 255))
        screen.blit(start_label, start_label.get_rect(center=START_BTN_RECT.center))

    game = GyreGame()
    winner = 0
    scene = "title"

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            if scene == "title":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    scene = "setup"
            elif scene == "setup":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = pygame.mouse.get_pos()
                    if START_BTN_RECT.collidepoint(mx, my):
                        scene = "game"
            elif scene == "game":
                if winner == 0:
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        if game.needs_rotation:
                            await game.play_rotation_animation(screen, board_img, blue_crystal_img, red_crystal_img)
                            winner = game.check_win()
                        else:
                            mouse_x, mouse_y = pygame.mouse.get_pos()
                            game.handle_click(mouse_x,mouse_y)
                            winner = game.check_win()

                else:
                    if event.type == pygame.MOUSEBUTTONDOWN: # ★ Rキーではなくタップでリトライ！
                        game = GyreGame()
                        winner = 0
                        scene = "title"
        if scene == "game" and winner == 0:
            if 0 not in game.board and not game.needs_rotation:
                game.needs_rotation  = True

        if scene == "title":
            screen.blit(title_img, (0, 0))

        elif scene == "setup":
            draw_rule_scene(screen)
        elif scene == "game":
            screen.fill(background_color)
            game.draw(screen, board_img, blue_crystal_img, red_crystal_img)

            if winner == 0 and game.needs_rotation:
                guide_surface = small_font.render("画面タップで回転！", True, (0, 150, 0))
                guide_rect = guide_surface.get_rect(center=(200, 470))
                screen.blit(guide_surface, guide_rect)

            if winner != 0:
                if winner == 3:
                    text_str = ("引き分け")
                    text_color = (0,150,0)

                else:
                    text_str = "青の勝利" if winner == 1 else "赤の勝利"
                    text_color = (0,0,255) if winner == 1 else (255,0,0)

                text_surface = font.render(text_str,True,text_color)
                text_rect = text_surface.get_rect(center = (200,430))
                screen.blit(text_surface,text_rect)

                retry_surface = small_font.render("画面タップでリトライ",True,(100,100,100))
                retry_rect = retry_surface.get_rect(center=(200,480))
                screen.blit(retry_surface,retry_rect)

        pygame.display.update()
        await asyncio.sleep(0)

asyncio.run(main())
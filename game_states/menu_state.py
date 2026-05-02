import pygame
from .base_state import BaseState
from ui.button import Button
from ui.text import TextRenderer
from ui.particle import ParticleSystem
from core.song import SongManager, Song
from config import SCREEN_WIDTH, SCREEN_HEIGHT, BLACK, WHITE, GRAY, ORANGE, RED, GREEN, BLUE

class MenuState(BaseState):
    def __init__(self, state_manager, screen):
        super().__init__(state_manager, screen)
        
        self.song_manager = SongManager()
        self.songs = self.song_manager.get_all_songs()
        self.selected_song_index = 0
        
        self.title_renderer = TextRenderer(64)
        self.song_title_renderer = TextRenderer(48)
        self.song_info_renderer = TextRenderer(28)
        self.hint_renderer = TextRenderer(24)
        
        self.particle_system = ParticleSystem()
        
        self._setup_buttons()
        
        self.animation_time = 0
        self.background_offsets = [0, 0, 0, 0]
    
    def _setup_buttons(self):
        button_width = 200
        button_height = 60
        center_x = self.screen_width // 2
        bottom_y = self.screen_height - 120
        
        self.buttons = []
        
        prev_btn = Button(
            center_x - button_width - 30, bottom_y,
            button_width, button_height,
            "上一首", callback=self._prev_song
        )
        
        play_btn = Button(
            center_x - button_width // 2, bottom_y,
            button_width, button_height,
            "开始游戏", callback=self._start_game,
            bg_color=GREEN, hover_color=ORANGE
        )
        
        next_btn = Button(
            center_x + 30, bottom_y,
            button_width, button_height,
            "下一首", callback=self._next_song
        )
        
        self.buttons = [prev_btn, play_btn, next_btn]
    
    def _prev_song(self):
        self.selected_song_index = (self.selected_song_index - 1) % len(self.songs)
        self.particle_system.emit(
            self.screen_width // 2, self.screen_height // 2,
            count=20, colors=[WHITE, BLUE]
        )
    
    def _next_song(self):
        self.selected_song_index = (self.selected_song_index + 1) % len(self.songs)
        self.particle_system.emit(
            self.screen_width // 2, self.screen_height // 2,
            count=20, colors=[WHITE, RED]
        )
    
    def _start_game(self):
        if self.songs:
            selected_song = self.songs[self.selected_song_index]
            self.state_manager.states['gameplay'].set_song(selected_song)
            self.state_manager.change_state('gameplay')
            self.particle_system.emit(
                self.screen_width // 2, self.screen_height // 2,
                count=50, colors=[GREEN, YELLOW, WHITE]
            )
    
    def enter(self):
        self.animation_time = 0
        self.particle_system.clear()
    
    def exit(self):
        pass
    
    def handle_event(self, event):
        for button in self.buttons:
            button.handle_event(event)
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                self._prev_song()
            elif event.key == pygame.K_RIGHT:
                self._next_song()
            elif event.key == pygame.K_RETURN:
                self._start_game()
            elif event.key == pygame.K_ESCAPE:
                pygame.event.post(pygame.event.Event(pygame.QUIT))
    
    def update(self):
        self.animation_time += 1
        self.particle_system.update()
        
        for i in range(4):
            self.background_offsets[i] = (self.background_offsets[i] + 2 + i) % self.screen_height
    
    def render(self):
        self.screen.fill(BLACK)
        
        self._draw_background()
        
        title_text = self.title_renderer.render_with_shadow(
            "节奏舞台挑战", WHITE, (50, 50, 50), (3, 3)
        )
        title_rect = title_text.get_rect(centerx=self.screen_width // 2, y=60)
        self.screen.blit(title_text, title_rect)
        
        if self.songs:
            self._draw_song_selection()
        
        for button in self.buttons:
            button.draw(self.screen)
        
        hint_text = self.hint_renderer.render(
            "使用 左右键 或 鼠标 选择歌曲，Enter 或 点击按钮 开始游戏", GRAY
        )
        hint_rect = hint_text.get_rect(centerx=self.screen_width // 2, bottom=self.screen_height - 30)
        self.screen.blit(hint_text, hint_rect)
        
        self.particle_system.draw(self.screen)
    
    def _draw_background(self):
        track_width = self.screen_width // 4
        
        for i in range(4):
            alpha = (self.animation_time * 2 + i * 30) % 255
            color = (10 + alpha // 20, 10 + alpha // 20, 15 + alpha // 15)
            
            rect = pygame.Rect(
                i * track_width + 10,
                self.background_offsets[i] - self.screen_height,
                track_width - 20,
                80
            )
            pygame.draw.rect(self.screen, color, rect)
            
            rect2 = rect.copy()
            rect2.y += self.screen_height
            pygame.draw.rect(self.screen, color, rect2)
        
        for i in range(5):
            x = i * track_width
            pygame.draw.line(self.screen, (30, 30, 40), (x, 0), (x, self.screen_height), 2)
    
    def _draw_song_selection(self):
        song = self.songs[self.selected_song_index]
        center_y = self.screen_height // 2
        
        song_title = self.song_title_renderer.render_with_shadow(
            song.title, ORANGE, (50, 30, 0), (2, 2)
        )
        song_title_rect = song_title.get_rect(centerx=self.screen_width // 2, y=center_y - 80)
        self.screen.blit(song_title, song_title_rect)
        
        artist_text = self.song_info_renderer.render(f"艺术家: {song.artist}", WHITE)
        artist_rect = artist_text.get_rect(centerx=self.screen_width // 2, y=center_y - 20)
        self.screen.blit(artist_text, artist_rect)
        
        bpm_text = self.song_info_renderer.render(f"BPM: {song.bpm}", WHITE)
        bpm_rect = bpm_text.get_rect(centerx=self.screen_width // 2 - 100, y=center_y + 20)
        self.screen.blit(bpm_text, bpm_rect)
        
        duration_text = self.song_info_renderer.render(
            f"时长: {song.get_duration_seconds():.1f}秒", WHITE
        )
        duration_rect = duration_text.get_rect(centerx=self.screen_width // 2 + 100, y=center_y + 20)
        self.screen.blit(duration_text, duration_rect)
        
        difficulty_color = self._get_difficulty_color(song.difficulty)
        difficulty_text = self.song_info_renderer.render(
            f"难度: {song.difficulty.upper()}", difficulty_color
        )
        difficulty_rect = difficulty_text.get_rect(centerx=self.screen_width // 2, y=center_y + 60)
        self.screen.blit(difficulty_text, difficulty_rect)
        
        total_songs_text = self.hint_renderer.render(
            f"{self.selected_song_index + 1} / {len(self.songs)}", GRAY
        )
        total_rect = total_songs_text.get_rect(centerx=self.screen_width // 2, y=center_y + 100)
        self.screen.blit(total_songs_text, total_rect)
        
        if self.selected_song_index > 0:
            left_arrow = self.song_info_renderer.render("<", GRAY)
            self.screen.blit(left_arrow, (100, center_y - 20))
        
        if self.selected_song_index < len(self.songs) - 1:
            right_arrow = self.song_info_renderer.render(">", GRAY)
            self.screen.blit(right_arrow, (self.screen_width - 120, center_y - 20))
    
    def _get_difficulty_color(self, difficulty: str):
        if difficulty == 'easy':
            return GREEN
        elif difficulty == 'normal':
            return BLUE
        elif difficulty == 'hard':
            return RED
        return WHITE

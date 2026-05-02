import pygame
from .base_state import BaseState
from ui.button import Button
from ui.text import TextRenderer
from ui.particle import ParticleSystem
from core.score import Score
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, BLACK, WHITE, GRAY, DARK_GRAY,
    RED, GREEN, BLUE, YELLOW, ORANGE, PURPLE
)

class ResultState(BaseState):
    def __init__(self, state_manager, screen):
        super().__init__(state_manager, screen)
        
        self.score = None
        self.song_title = ""
        
        self.title_renderer = TextRenderer(48)
        self.rank_renderer = TextRenderer(120)
        self.score_renderer = TextRenderer(56)
        self.stat_renderer = TextRenderer(32)
        self.hint_renderer = TextRenderer(24)
        
        self.particle_system = ParticleSystem()
        
        self._setup_buttons()
        
        self.animation_time = 0
        self.rank_show_time = 0
        self.is_rank_shown = False
    
    def _setup_buttons(self):
        button_width = 200
        button_height = 60
        center_x = self.screen_width // 2
        bottom_y = self.screen_height - 100
        
        self.retry_button = Button(
            center_x - button_width - 30, bottom_y,
            button_width, button_height,
            "再来一次", callback=self._retry,
            bg_color=GREEN, hover_color=ORANGE
        )
        
        self.menu_button = Button(
            center_x + 30, bottom_y,
            button_width, button_height,
            "返回菜单", callback=self._back_to_menu
        )
    
    def set_score_data(self, score: Score, song_title: str):
        self.score = score
        self.song_title = song_title
    
    def _retry(self):
        try:
            gameplay = self.state_manager.states['gameplay']
            if hasattr(gameplay, 'song') and gameplay.song:
                self.state_manager.change_state('gameplay')
                self.particle_system.emit(
                    self.screen_width // 2, self.screen_height // 2,
                    count=50, colors=[GREEN, YELLOW, WHITE]
                )
            else:
                print("警告：无法重试，没有选择歌曲")
                self.state_manager.change_state('menu')
        except Exception as e:
            print(f"重试失败: {e}")
            self.state_manager.change_state('menu')
    
    def _back_to_menu(self):
        self.state_manager.change_state('menu')
        self.particle_system.emit(
            self.screen_width // 2, self.screen_height // 2,
            count=30, colors=[WHITE, BLUE]
        )
    
    def enter(self):
        self.animation_time = 0
        self.rank_show_time = 0
        self.is_rank_shown = False
        self.particle_system.clear()
        
        if self.score:
            for _ in range(3):
                self.particle_system.emit(
                    self.screen_width // 2, self.screen_height // 3,
                    count=30, colors=[YELLOW, WHITE, ORANGE]
                )
    
    def exit(self):
        pass
    
    def handle_event(self, event):
        self.retry_button.handle_event(event)
        self.menu_button.handle_event(event)
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                self._retry()
            elif event.key == pygame.K_ESCAPE or event.key == pygame.K_m:
                self._back_to_menu()
            elif event.key == pygame.K_RETURN:
                self._retry()
    
    def update(self):
        self.animation_time += 1
        self.particle_system.update()
        
        if self.animation_time > 60 and not self.is_rank_shown:
            self.rank_show_time += 1
            if self.rank_show_time > 30:
                self.is_rank_shown = True
        
        if self.is_rank_shown and self.animation_time % 30 == 0:
            self.particle_system.emit(
                self.screen_width // 2, self.screen_height // 3,
                count=5, colors=[YELLOW, WHITE]
            )
    
    def render(self):
        self.screen.fill(BLACK)
        
        self._draw_background()
        
        if self.score:
            self._draw_result()
        
        self.particle_system.draw(self.screen)
        
        self.retry_button.draw(self.screen)
        self.menu_button.draw(self.screen)
        
        hint_text = self.hint_renderer.render(
            "按 R 重试 | 按 ESC 或 M 返回菜单", GRAY
        )
        hint_rect = hint_text.get_rect(centerx=self.screen_width // 2, bottom=self.screen_height - 20)
        self.screen.blit(hint_text, hint_rect)
    
    def _draw_background(self):
        for i in range(5):
            offset = (self.animation_time * (i + 1)) % self.screen_height
            alpha = 100 - (offset * 100 // self.screen_height)
            color = (
                10 + i * 5,
                10 + i * 3,
                20 + i * 8
            )
            
            pygame.draw.rect(
                self.screen, color,
                (0, offset, self.screen_width, 20)
            )
        
        for i in range(4):
            x = (i + 0.5) * (self.screen_width // 4)
            alpha = abs((self.animation_time + i * 15) % 360 - 180)
            color = (50 + alpha // 5, 50 + alpha // 5, 70 + alpha // 4)
            
            pygame.draw.circle(
                self.screen, color,
                (int(x), self.screen_height // 2),
                50 + (alpha // 10)
            )
    
    def _draw_result(self):
        center_x = self.screen_width // 2
        center_y = self.screen_height // 2
        
        title_text = self.title_renderer.render_with_shadow(
            self.song_title, WHITE, (50, 50, 50), (2, 2)
        )
        title_rect = title_text.get_rect(centerx=center_x, y=50)
        self.screen.blit(title_text, title_rect)
        
        if self.is_rank_shown:
            rank = self.score.get_rank()
            rank_color = self._get_rank_color(rank)
            
            rank_text = self.rank_renderer.render_with_shadow(
                rank, rank_color, (50, 30, 0), (3, 3)
            )
            rank_rect = rank_text.get_rect(centerx=center_x, y=center_y - 150)
            self.screen.blit(rank_text, rank_rect)
            
            if self.score.is_all_perfect():
                ap_text = self.title_renderer.render("ALL PERFECT!", YELLOW)
                ap_rect = ap_text.get_rect(centerx=center_x, y=center_y - 80)
                self.screen.blit(ap_text, ap_rect)
            elif self.score.is_full_combo():
                fc_text = self.title_renderer.render("FULL COMBO!", GREEN)
                fc_rect = fc_text.get_rect(centerx=center_x, y=center_y - 80)
                self.screen.blit(fc_text, fc_rect)
        elif self.rank_show_time > 0:
            alpha = min(255, self.rank_show_time * 8)
            rank = self.score.get_rank()
            rank_color = self._get_rank_color(rank)
            
            scale = min(1.0, self.rank_show_time / 30)
            scaled_size = int(120 * scale)
            if scaled_size > 0:
                temp_font = pygame.font.Font(None, scaled_size)
                rank_surface = temp_font.render(rank, True, rank_color)
                rank_rect = rank_surface.get_rect(centerx=center_x, y=center_y - 150)
                rank_surface.set_alpha(alpha)
                self.screen.blit(rank_surface, rank_rect)
        
        score_text = self.score_renderer.render(f"分数: {self.score.get_total_score()}", WHITE)
        score_rect = score_text.get_rect(centerx=center_x, y=center_y - 20)
        self.screen.blit(score_text, score_rect)
        
        accuracy = self.score.get_accuracy_percent()
        accuracy_text = self.stat_renderer.render(f"准确率: {accuracy:.2f}%", YELLOW)
        accuracy_rect = accuracy_text.get_rect(centerx=center_x, y=center_y + 30)
        self.screen.blit(accuracy_text, accuracy_rect)
        
        stat_y = center_y + 80
        
        perfect_text = self.stat_renderer.render(
            f"PERFECT: {self.score.get_perfect_count()}", YELLOW
        )
        perfect_rect = perfect_text.get_rect(x=center_x - 200, y=stat_y)
        self.screen.blit(perfect_text, perfect_rect)
        
        good_text = self.stat_renderer.render(
            f"GOOD: {self.score.get_good_count()}", BLUE
        )
        good_rect = good_text.get_rect(x=center_x - 200, y=stat_y + 40)
        self.screen.blit(good_text, good_rect)
        
        miss_text = self.stat_renderer.render(
            f"MISS: {self.score.get_miss_count()}", RED
        )
        miss_rect = miss_text.get_rect(x=center_x - 200, y=stat_y + 80)
        self.screen.blit(miss_text, miss_rect)
        
        max_combo_text = self.stat_renderer.render(
            f"最高连击: {self.score.get_max_combo()}", ORANGE
        )
        max_combo_rect = max_combo_text.get_rect(x=center_x + 50, y=stat_y)
        self.screen.blit(max_combo_text, max_combo_rect)
        
        total_notes = (
            self.score.get_perfect_count() + 
            self.score.get_good_count() + 
            self.score.get_miss_count()
        )
        total_text = self.stat_renderer.render(
            f"总音符: {total_notes}", WHITE
        )
        total_rect = total_text.get_rect(x=center_x + 50, y=stat_y + 40)
        self.screen.blit(total_text, total_rect)
    
    def _get_rank_color(self, rank: str):
        if rank == 'SSS':
            return ORANGE
        elif rank == 'SS':
            return YELLOW
        elif rank == 'S':
            return GREEN
        elif rank == 'A':
            return BLUE
        elif rank == 'B':
            return PURPLE
        elif rank == 'C':
            return GRAY
        else:
            return RED

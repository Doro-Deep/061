import pygame
from typing import Callable, Optional, Tuple
from config import WHITE, BLACK, GRAY, DARK_GRAY, ORANGE
from utils.font_manager import FontManager

class Button:
    def __init__(self, x: int, y: int, width: int, height: int, text: str,
                 callback: Optional[Callable] = None,
                 font: Optional[pygame.font.Font] = None,
                 text_color: Tuple[int, int, int] = WHITE,
                 bg_color: Tuple[int, int, int] = GRAY,
                 hover_color: Tuple[int, int, int] = ORANGE,
                 border_color: Tuple[int, int, int] = WHITE,
                 border_width: int = 2):
        
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        
        self.text_color = text_color
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.border_color = border_color
        self.border_width = border_width
        
        self.font = font if font else FontManager.create_font(36)
        self._render_text()
        
        self.is_hovered = False
        self.is_pressed = False
    
    def _render_text(self):
        try:
            self.text_surface = self.font.render(self.text, True, self.text_color)
            self.text_rect = self.text_surface.get_rect(center=self.rect.center)
        except Exception as e:
            print(f"按钮文本渲染失败: {self.text}, 错误: {e}")
            self.text_surface = pygame.Surface((1, 1), pygame.SRCALPHA)
            self.text_rect = self.text_surface.get_rect(center=self.rect.center)
    
    def handle_event(self, event: pygame.event.Event):
        try:
            if event.type == pygame.MOUSEMOTION:
                self.is_hovered = self.rect.collidepoint(event.pos)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and self.is_hovered:
                    self.is_pressed = True
            
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1 and self.is_pressed and self.is_hovered:
                    if self.callback:
                        self.callback()
                self.is_pressed = False
        except Exception as e:
            print(f"按钮事件处理失败: {e}")
        
        return False
    
    def draw(self, surface: pygame.Surface):
        try:
            current_color = self.hover_color if self.is_hovered else self.bg_color
            
            if self.is_pressed:
                pressed_rect = self.rect.inflate(-4, -4)
                pygame.draw.rect(surface, current_color, pressed_rect)
                pygame.draw.rect(surface, self.border_color, pressed_rect, self.border_width)
            else:
                pygame.draw.rect(surface, current_color, self.rect)
                pygame.draw.rect(surface, self.border_color, self.rect, self.border_width)
            
            surface.blit(self.text_surface, self.text_rect)
        except Exception as e:
            print(f"按钮绘制失败: {e}")
    
    def update_text(self, text: str):
        self.text = text
        self._render_text()
    
    def set_position(self, x: int, y: int):
        self.rect.topleft = (x, y)
        self.text_rect.center = self.rect.center
    
    def set_size(self, width: int, height: int):
        self.rect.width = width
        self.rect.height = height
        self.text_rect.center = self.rect.center

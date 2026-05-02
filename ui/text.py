import pygame
from typing import Tuple, Optional
from config import WHITE

class TextRenderer:
    def __init__(self, font_size: int = 24, font_name: Optional[str] = None):
        self.font = pygame.font.Font(font_name, font_size)
        self.font_size = font_size
    
    def render(self, text: str, color: Tuple[int, int, int] = WHITE,
               antialias: bool = True) -> pygame.Surface:
        return self.font.render(text, antialias, color)
    
    def render_with_shadow(self, text: str, color: Tuple[int, int, int] = WHITE,
                            shadow_color: Tuple[int, int, int] = (0, 0, 0),
                            shadow_offset: Tuple[int, int] = (2, 2),
                            antialias: bool = True) -> pygame.Surface:
        shadow_surface = self.font.render(text, antialias, shadow_color)
        text_surface = self.font.render(text, antialias, color)
        
        width = text_surface.get_width() + abs(shadow_offset[0])
        height = text_surface.get_height() + abs(shadow_offset[1])
        
        combined = pygame.Surface((width, height), pygame.SRCALPHA)
        
        shadow_x = shadow_offset[0] if shadow_offset[0] > 0 else 0
        shadow_y = shadow_offset[1] if shadow_offset[1] > 0 else 0
        combined.blit(shadow_surface, (shadow_x, shadow_y))
        
        text_x = 0 if shadow_offset[0] > 0 else abs(shadow_offset[0])
        text_y = 0 if shadow_offset[1] > 0 else abs(shadow_offset[1])
        combined.blit(text_surface, (text_x, text_y))
        
        return combined
    
    def render_centered(self, text: str, surface: pygame.Surface,
                         y_offset: int = 0, color: Tuple[int, int, int] = WHITE,
                         antialias: bool = True):
        text_surface = self.render(text, color, antialias)
        text_rect = text_surface.get_rect()
        text_rect.centerx = surface.get_width() // 2
        text_rect.centery = surface.get_height() // 2 + y_offset
        surface.blit(text_surface, text_rect)
    
    def get_text_size(self, text: str) -> Tuple[int, int]:
        return self.font.size(text)

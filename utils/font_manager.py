import pygame
import os
import sys
from typing import Optional, List

class FontManager:
    CHINESE_FONT_NAMES = [
        'msyh.ttc',
        'simhei.ttf',
        'simsun.ttc',
        'simkai.ttf',
        'simfang.ttf',
        'Deng.ttf',
        'Dengl.ttf',
        'msyhbd.ttc',
    ]
    
    FONT_PATHS = []
    
    @classmethod
    def _init_font_paths(cls):
        if cls.FONT_PATHS:
            return
        
        if sys.platform == 'win32':
            font_dirs = [
                os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts'),
            ]
        elif sys.platform == 'darwin':
            font_dirs = [
                '/Library/Fonts',
                '~/Library/Fonts',
            ]
        else:
            font_dirs = [
                '/usr/share/fonts',
                '/usr/local/share/fonts',
                '~/.fonts',
            ]
        
        for font_dir in font_dirs:
            expanded_dir = os.path.expanduser(font_dir)
            if os.path.exists(expanded_dir):
                for font_name in cls.CHINESE_FONT_NAMES:
                    font_path = os.path.join(expanded_dir, font_name)
                    if os.path.exists(font_path):
                        cls.FONT_PATHS.append(font_path)
    
    @classmethod
    def get_font_path(cls) -> Optional[str]:
        cls._init_font_paths()
        return cls.FONT_PATHS[0] if cls.FONT_PATHS else None
    
    @classmethod
    def create_font(cls, size: int, font_path: Optional[str] = None) -> pygame.font.Font:
        if font_path is None:
            font_path = cls.get_font_path()
        
        if font_path and os.path.exists(font_path):
            try:
                return pygame.font.Font(font_path, size)
            except Exception as e:
                print(f"加载字体失败: {font_path}, 错误: {e}")
        
        try:
            return pygame.font.Font(None, size)
        except Exception:
            return pygame.font.SysFont(None, size)
    
    @classmethod
    def has_chinese_font(cls) -> bool:
        cls._init_font_paths()
        return len(cls.FONT_PATHS) > 0

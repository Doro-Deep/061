import pygame
import random
from typing import Tuple, List
from config import WHITE, RED, BLUE, YELLOW, GREEN, PURPLE

class Particle:
    def __init__(self, x: int, y: int, velocity: Tuple[float, float],
                 color: Tuple[int, int, int], size: int, life: int):
        self.x = x
        self.y = y
        self.velocity_x = velocity[0]
        self.velocity_y = velocity[1]
        self.color = color
        self.size = size
        self.life = life
        self.max_life = life
        self.alpha = 255
    
    def update(self):
        self.x += self.velocity_x
        self.y += self.velocity_y
        self.velocity_y += 0.1
        self.life -= 1
        self.alpha = int(255 * (self.life / self.max_life)) if self.max_life > 0 else 0
    
    def draw(self, surface: pygame.Surface):
        if self.alpha <= 0:
            return
        
        temp_surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(temp_surface, (*self.color, self.alpha), (self.size, self.size), self.size)
        surface.blit(temp_surface, (int(self.x - self.size), int(self.y - self.size)))
    
    def is_dead(self) -> bool:
        return self.life <= 0 or self.alpha <= 0

class ParticleSystem:
    COLORS = [WHITE, RED, BLUE, YELLOW, GREEN, PURPLE]
    
    def __init__(self):
        self.particles: List[Particle] = []
    
    def emit(self, x: int, y: int, count: int = 10, speed_range: Tuple[float, float] = (2, 6),
             size_range: Tuple[int, int] = (3, 8), life_range: Tuple[int, int] = (30, 60),
             colors: List[Tuple[int, int, int]] = None):
        
        colors = colors or self.COLORS
        
        for _ in range(count):
            angle = random.uniform(0, 3.14159 * 2)
            speed = random.uniform(*speed_range)
            velocity = (
                random.uniform(-speed, speed),
                random.uniform(-speed, 0)
            )
            
            color = random.choice(colors)
            size = random.randint(*size_range)
            life = random.randint(*life_range)
            
            particle = Particle(x, y, velocity, color, size, life)
            self.particles.append(particle)
    
    def create_hit_effect(self, x: int, y: int, track_color: Tuple[int, int, int]):
        self.emit(x, y, count=15, speed_range=(3, 8), size_range=(4, 10),
                  life_range=(40, 80), colors=[track_color, WHITE])
    
    def create_combo_effect(self, x: int, y: int, combo: int):
        colors = [RED, YELLOW, WHITE] if combo >= 100 else [YELLOW, WHITE] if combo >= 50 else [WHITE]
        count = min(combo // 2, 30)
        self.emit(x, y, count=count, speed_range=(2, 7), size_range=(3, 8),
                  life_range=(30, 60), colors=colors)
    
    def create_perfect_effect(self, x: int, y: int):
        self.emit(x, y, count=20, speed_range=(4, 10), size_range=(5, 12),
                  life_range=(50, 90), colors=[YELLOW, WHITE, YELLOW])
    
    def create_good_effect(self, x: int, y: int):
        self.emit(x, y, count=12, speed_range=(3, 7), size_range=(4, 9),
                  life_range=(40, 70), colors=[BLUE, WHITE])
    
    def create_miss_effect(self, x: int, y: int):
        self.emit(x, y, count=8, speed_range=(2, 4), size_range=(2, 5),
                  life_range=(20, 40), colors=[RED])
    
    def update(self):
        self.particles = [p for p in self.particles if not p.is_dead()]
        for particle in self.particles:
            particle.update()
    
    def draw(self, surface: pygame.Surface):
        for particle in self.particles:
            particle.draw(surface)
    
    def clear(self):
        self.particles.clear()

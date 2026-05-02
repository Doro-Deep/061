import pygame
import sys
from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from game_states.state_manager import StateManager

def main():
    pygame.init()
    pygame.mixer.init()
    
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("节奏舞台挑战")
    
    clock = pygame.time.Clock()
    
    state_manager = StateManager(screen)
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            state_manager.handle_event(event)
        
        state_manager.update()
        state_manager.render()
        
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()

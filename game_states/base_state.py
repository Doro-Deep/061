class BaseState:
    def __init__(self, state_manager, screen):
        self.state_manager = state_manager
        self.screen = screen
        self.screen_width = screen.get_width()
        self.screen_height = screen.get_height()
    
    def enter(self):
        pass
    
    def exit(self):
        pass
    
    def handle_event(self, event):
        pass
    
    def update(self):
        pass
    
    def render(self):
        pass

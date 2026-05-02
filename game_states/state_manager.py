from .base_state import BaseState
from .menu_state import MenuState
from .gameplay_state import GameplayState
from .result_state import ResultState

class StateManager:
    def __init__(self, screen):
        self.screen = screen
        self.current_state = None
        self.states = {}
        
        self._init_states()
        self.change_state('menu')
    
    def _init_states(self):
        self.states['menu'] = MenuState(self, self.screen)
        self.states['gameplay'] = GameplayState(self, self.screen)
        self.states['result'] = ResultState(self, self.screen)
    
    def change_state(self, state_name):
        if self.current_state is not None:
            self.current_state.exit()
        
        if state_name in self.states:
            self.current_state = self.states[state_name]
            self.current_state.enter()
    
    def handle_event(self, event):
        if self.current_state is not None:
            self.current_state.handle_event(event)
    
    def update(self):
        if self.current_state is not None:
            self.current_state.update()
    
    def render(self):
        if self.current_state is not None:
            self.current_state.render()

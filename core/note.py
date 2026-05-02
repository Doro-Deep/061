from enum import Enum, auto
import pygame
from config import (
    TRACK_COUNT, NOTE_SPEED, SCREEN_WIDTH, SCREEN_HEIGHT,
    HIT_LINE_Y, RED, BLUE, YELLOW, PURPLE
)

class NoteType(Enum):
    TAP = auto()
    HOLD = auto()
    SLIDE = auto()

class JudgeResult(Enum):
    PERFECT = auto()
    GOOD = auto()
    MISS = auto()
    NONE = auto()

class Note:
    TRACK_COLORS = [RED, BLUE, YELLOW, PURPLE]
    
    def __init__(self, track: int, time_ms: int, note_type: NoteType = NoteType.TAP,
                 hold_duration: int = 0, slide_direction: int = 0):
        self.track = track
        self.time_ms = time_ms
        self.note_type = note_type
        self.hold_duration = hold_duration
        self.slide_direction = slide_direction
        
        self.width = 60
        self.height = 30 if note_type == NoteType.TAP else 50
        self.color = self.TRACK_COLORS[track % len(self.TRACK_COLORS)]
        
        track_width = SCREEN_WIDTH // TRACK_COUNT
        self.x = track * track_width + track_width // 2 - self.width // 2
        self.y = -100
        
        self.is_hit = False
        self.is_missed = False
        self.hold_start_time = 0
        self.is_holding = False
        
        self.hold_start_y = 0
        self.hold_end_y = 0
        self.current_hold_progress = 0
        
        self.slide_trail = []
        self.slide_completed = False
        
        self.judge_result = JudgeResult.NONE
        self.judge_display_time = 0
        self.judge_alpha = 255
    
    def update(self, current_time_ms: int, note_speed: float = NOTE_SPEED):
        time_diff = current_time_ms - self.time_ms
        self.y = HIT_LINE_Y - (time_diff * note_speed / 16)
        
        if self.note_type == NoteType.HOLD:
            hold_start_time = self.time_ms + self.hold_duration
            self.hold_end_y = HIT_LINE_Y - ((current_time_ms - hold_start_time) * note_speed / 16)
            self.hold_start_y = self.y
        
        if self.note_type == NoteType.SLIDE and not self.slide_completed:
            if len(self.slide_trail) < 10:
                self.slide_trail.append((self.x, self.y))
    
    def check_hit(self, current_time_ms: int, judge_line_time: int) -> JudgeResult:
        if self.is_hit or self.is_missed:
            return JudgeResult.NONE
        
        time_diff = abs(current_time_ms - self.time_ms)
        
        from config import PERFECT_RANGE, GOOD_RANGE, MISS_RANGE
        
        if time_diff <= PERFECT_RANGE:
            return JudgeResult.PERFECT
        elif time_diff <= GOOD_RANGE:
            return JudgeResult.GOOD
        elif time_diff > MISS_RANGE:
            return JudgeResult.MISS
        
        return JudgeResult.NONE
    
    def hit(self, result: JudgeResult, current_time_ms: int):
        self.is_hit = True
        self.judge_result = result
        self.judge_display_time = current_time_ms
        
        if self.note_type == NoteType.HOLD:
            self.is_holding = True
            self.hold_start_time = current_time_ms
    
    def miss(self, current_time_ms: int):
        self.is_missed = True
        self.judge_result = JudgeResult.MISS
        self.judge_display_time = current_time_ms
    
    def complete_hold(self):
        self.is_holding = False
    
    def get_rect(self) -> pygame.Rect:
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def is_off_screen(self) -> bool:
        return self.y > SCREEN_HEIGHT + 100

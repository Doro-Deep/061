from typing import Dict, List
from .note import Note, JudgeResult

class Judge:
    def __init__(self):
        self.last_judge: JudgeResult = JudgeResult.NONE
        self.last_judge_time: int = 0
        self.judge_display_duration: int = 1000
    
    def judge_note(self, note: Note, current_time_ms: int, judge_line_time: int) -> JudgeResult:
        result = note.check_hit(current_time_ms, judge_line_time)
        
        if result != JudgeResult.NONE:
            if result in [JudgeResult.PERFECT, JudgeResult.GOOD]:
                note.hit(result, current_time_ms)
            elif result == JudgeResult.MISS:
                note.miss(current_time_ms)
            
            self.last_judge = result
            self.last_judge_time = current_time_ms
        
        return result
    
    def check_miss(self, notes: List[Note], current_time_ms: int, judge_line_time: int) -> List[Note]:
        missed_notes = []
        
        for note in notes:
            if not note.is_hit and not note.is_missed:
                time_diff = current_time_ms - note.time_ms
                from config import MISS_RANGE
                
                if time_diff > MISS_RANGE:
                    note.miss(current_time_ms)
                    missed_notes.append(note)
                    self.last_judge = JudgeResult.MISS
                    self.last_judge_time = current_time_ms
        
        return missed_notes
    
    def get_last_judge(self) -> JudgeResult:
        return self.last_judge
    
    def should_display_judge(self, current_time_ms: int) -> bool:
        return (current_time_ms - self.last_judge_time) < self.judge_display_duration
    
    def get_judge_display_alpha(self, current_time_ms: int) -> int:
        elapsed = current_time_ms - self.last_judge_time
        if elapsed >= self.judge_display_duration:
            return 0
        return int(255 * (1 - elapsed / self.judge_display_duration))

from .note import JudgeResult
from config import (
    PERFECT_SCORE, GOOD_SCORE, MISS_SCORE,
    MAX_COMBO_BONUS
)

class Score:
    def __init__(self):
        self.total_score: int = 0
        self.combo: int = 0
        self.max_combo: int = 0
        
        self.perfect_count: int = 0
        self.good_count: int = 0
        self.miss_count: int = 0
        
        self.accuracy: float = 1.0
        
        self.total_notes: int = 0
    
    def set_total_notes(self, total: int):
        self.total_notes = total
    
    def add_note_result(self, result: JudgeResult):
        if result == JudgeResult.PERFECT:
            self.perfect_count += 1
            self.combo += 1
            bonus = 1.0 + min(self.combo * 0.001, MAX_COMBO_BONUS)
            self.total_score += int(PERFECT_SCORE * bonus)
        elif result == JudgeResult.GOOD:
            self.good_count += 1
            self.combo += 1
            bonus = 1.0 + min(self.combo * 0.001, MAX_COMBO_BONUS)
            self.total_score += int(GOOD_SCORE * bonus)
        elif result == JudgeResult.MISS:
            self.miss_count += 1
            if self.combo > self.max_combo:
                self.max_combo = self.combo
            self.combo = 0
        
        self._update_accuracy()
    
    def _update_accuracy(self):
        total_hit = self.perfect_count + self.good_count
        total_processed = total_hit + self.miss_count
        
        if total_processed == 0:
            self.accuracy = 1.0
        else:
            perfect_value = self.perfect_count * 1.0
            good_value = self.good_count * 0.5
            self.accuracy = (perfect_value + good_value) / total_processed
    
    def get_accuracy(self) -> float:
        return self.accuracy
    
    def get_accuracy_percent(self) -> float:
        return self.accuracy * 100
    
    def get_rank(self) -> str:
        if self.accuracy == 1.0 and self.miss_count == 0:
            return 'SSS'
        elif self.accuracy >= 0.95:
            return 'SS'
        elif self.accuracy >= 0.90:
            return 'S'
        elif self.accuracy >= 0.80:
            return 'A'
        elif self.accuracy >= 0.70:
            return 'B'
        elif self.accuracy >= 0.60:
            return 'C'
        else:
            return 'D'
    
    def get_combo(self) -> int:
        return self.combo
    
    def get_max_combo(self) -> int:
        return max(self.max_combo, self.combo)
    
    def get_total_score(self) -> int:
        return self.total_score
    
    def get_perfect_count(self) -> int:
        return self.perfect_count
    
    def get_good_count(self) -> int:
        return self.good_count
    
    def get_miss_count(self) -> int:
        return self.miss_count
    
    def is_full_combo(self) -> bool:
        return self.miss_count == 0 and self.total_notes > 0
    
    def is_all_perfect(self) -> bool:
        return self.perfect_count == self.total_notes and self.total_notes > 0
    
    def reset(self):
        self.total_score = 0
        self.combo = 0
        self.max_combo = 0
        self.perfect_count = 0
        self.good_count = 0
        self.miss_count = 0
        self.accuracy = 1.0

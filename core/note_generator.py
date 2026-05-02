from typing import List
from .note import Note, NoteType

class NoteGenerator:
    def __init__(self, song_data):
        self.song_data = song_data
        self.notes: List[Note] = []
        self.current_note_index = 0
        self._parse_song_data()
    
    def _parse_song_data(self):
        for note_info in self.song_data.get('notes', []):
            track = note_info.get('track', 0)
            time_ms = note_info.get('time', 0)
            note_type_str = note_info.get('type', 'tap').upper()
            
            try:
                note_type = NoteType[note_type_str]
            except KeyError:
                note_type = NoteType.TAP
            
            hold_duration = note_info.get('hold_duration', 0)
            slide_direction = note_info.get('slide_direction', 0)
            
            note = Note(track, time_ms, note_type, hold_duration, slide_direction)
            self.notes.append(note)
        
        self.notes.sort(key=lambda n: n.time_ms)
    
    def get_active_notes(self, current_time_ms: int, look_ahead_ms: int = 3000) -> List[Note]:
        active_notes = []
        
        while self.current_note_index < len(self.notes):
            note = self.notes[self.current_note_index]
            if note.time_ms <= current_time_ms + look_ahead_ms:
                active_notes.append(note)
                self.current_note_index += 1
            else:
                break
        
        return active_notes
    
    def has_more_notes(self) -> bool:
        return self.current_note_index < len(self.notes)
    
    def get_total_notes(self) -> int:
        return len(self.notes)
    
    def reset(self):
        self.current_note_index = 0

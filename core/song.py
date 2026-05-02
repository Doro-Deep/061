import json
import os
from typing import List, Dict, Any

class Song:
    def __init__(self, song_data: Dict[str, Any]):
        self.id = song_data.get('id', 'unknown')
        self.title = song_data.get('title', 'Unknown Song')
        self.artist = song_data.get('artist', 'Unknown Artist')
        self.bpm = song_data.get('bpm', 120)
        self.duration = song_data.get('duration', 60000)
        self.difficulty = song_data.get('difficulty', 'normal')
        self.notes = song_data.get('notes', [])
        self.audio_path = song_data.get('audio_path', None)
        self.cover_path = song_data.get('cover_path', None)
    
    def get_note_count(self) -> int:
        return len(self.notes)
    
    def get_duration_seconds(self) -> float:
        return self.duration / 1000.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'title': self.title,
            'artist': self.artist,
            'bpm': self.bpm,
            'duration': self.duration,
            'difficulty': self.difficulty,
            'notes': self.notes,
            'audio_path': self.audio_path,
            'cover_path': self.cover_path
        }

class SongManager:
    def __init__(self):
        self.songs: Dict[str, Song] = {}
        self._load_sample_songs()
    
    def _load_sample_songs(self):
        sample_songs = self._create_sample_songs()
        for song_data in sample_songs:
            song = Song(song_data)
            self.songs[song.id] = song
    
    def _create_sample_songs(self) -> List[Dict[str, Any]]:
        songs = []
        
        songs.append({
            'id': 'tutorial_beat',
            'title': '新手教程',
            'artist': '节奏大师',
            'bpm': 100,
            'duration': 30000,
            'difficulty': 'easy',
            'notes': self._generate_notes_pattern_1(100, 30000),
            'audio_path': None,
            'cover_path': None
        })
        
        songs.append({
            'id': 'electronic_dream',
            'title': '电子幻境',
            'artist': '节奏大师',
            'bpm': 128,
            'duration': 60000,
            'difficulty': 'normal',
            'notes': self._generate_notes_pattern_2(128, 60000),
            'audio_path': None,
            'cover_path': None
        })
        
        songs.append({
            'id': 'night_fever',
            'title': '狂热之夜',
            'artist': '节奏大师',
            'bpm': 150,
            'duration': 45000,
            'difficulty': 'hard',
            'notes': self._generate_notes_pattern_3(150, 45000),
            'audio_path': None,
            'cover_path': None
        })
        
        return songs
    
    def _generate_notes_pattern_1(self, bpm: int, duration: int) -> List[Dict]:
        notes = []
        beat_ms = 60000 / bpm
        
        track = 0
        current_time = 1000
        
        while current_time < duration - 1000:
            notes.append({
                'track': track % 4,
                'time': current_time,
                'type': 'tap'
            })
            
            if track % 8 == 3:
                notes.append({
                    'track': (track + 1) % 4,
                    'time': current_time + beat_ms,
                    'type': 'hold',
                    'hold_duration': int(beat_ms * 2)
                })
            
            track += 1
            current_time += int(beat_ms * 2)
        
        return notes
    
    def _generate_notes_pattern_2(self, bpm: int, duration: int) -> List[Dict]:
        notes = []
        beat_ms = 60000 / bpm
        
        current_time = 1000
        pattern_index = 0
        
        while current_time < duration - 1000:
            pattern = pattern_index % 5
            
            if pattern == 0:
                for i in range(4):
                    notes.append({
                        'track': i,
                        'time': current_time + i * int(beat_ms / 2),
                        'type': 'tap'
                    })
            
            elif pattern == 1:
                for i in range(4):
                    notes.append({
                        'track': 3 - i,
                        'time': current_time + i * int(beat_ms / 2),
                        'type': 'tap'
                    })
            
            elif pattern == 2:
                notes.append({
                    'track': 0,
                    'time': current_time,
                    'type': 'hold',
                    'hold_duration': int(beat_ms * 3)
                })
                notes.append({
                    'track': 3,
                    'time': current_time,
                    'type': 'hold',
                    'hold_duration': int(beat_ms * 3)
                })
            
            elif pattern == 3:
                notes.append({
                    'track': 1,
                    'time': current_time,
                    'type': 'slide',
                    'slide_direction': 1
                })
                notes.append({
                    'track': 2,
                    'time': current_time + int(beat_ms),
                    'type': 'slide',
                    'slide_direction': -1
                })
            
            else:
                for i in range(4):
                    notes.append({
                        'track': i,
                        'time': current_time,
                        'type': 'tap'
                    })
            
            pattern_index += 1
            current_time += int(beat_ms * 4)
        
        return notes
    
    def _generate_notes_pattern_3(self, bpm: int, duration: int) -> List[Dict]:
        notes = []
        beat_ms = 60000 / bpm
        
        current_time = 1000
        
        while current_time < duration - 1000:
            for i in range(8):
                track = i % 4
                if i % 2 == 0:
                    notes.append({
                        'track': track,
                        'time': current_time + i * int(beat_ms / 2),
                        'type': 'tap'
                    })
                else:
                    notes.append({
                        'track': 3 - track,
                        'time': current_time + i * int(beat_ms / 2),
                        'type': 'tap'
                    })
            
            current_time += int(beat_ms * 4)
            
            for i in range(2):
                notes.append({
                    'track': i * 3,
                    'time': current_time + i * int(beat_ms),
                    'type': 'hold',
                    'hold_duration': int(beat_ms * 2)
                })
            
            current_time += int(beat_ms * 4)
        
        return notes
    
    def get_song(self, song_id: str) -> Song:
        return self.songs.get(song_id)
    
    def get_all_songs(self) -> List[Song]:
        return list(self.songs.values())
    
    def get_songs_by_difficulty(self, difficulty: str) -> List[Song]:
        return [song for song in self.songs.values() if song.difficulty == difficulty]
    
    def load_song_from_file(self, filepath: str) -> bool:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                song_data = json.load(f)
            
            song = Song(song_data)
            self.songs[song.id] = song
            return True
        except Exception as e:
            print(f"加载歌曲失败: {e}")
            return False
    
    def save_song_to_file(self, song_id: str, filepath: str) -> bool:
        song = self.get_song(song_id)
        if not song:
            return False
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(song.to_dict(), f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"保存歌曲失败: {e}")
            return False

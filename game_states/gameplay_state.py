import pygame
import time
from typing import List, Dict
from .base_state import BaseState
from ui.button import Button
from ui.text import TextRenderer
from ui.particle import ParticleSystem
from core.note import Note, NoteType, JudgeResult
from core.note_generator import NoteGenerator
from core.judge import Judge
from core.score import Score
from core.song import Song
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, TRACK_COUNT,
    HIT_LINE_Y, JUDGE_LINE_Y,
    NOTE_SPEED, BLACK, WHITE, GRAY, DARK_GRAY,
    RED, GREEN, BLUE, YELLOW, ORANGE, PURPLE
)

class GameplayState(BaseState):
    KEY_MAP = {
        pygame.K_d: 0,
        pygame.K_f: 1,
        pygame.K_j: 2,
        pygame.K_k: 3
    }
    
    def __init__(self, state_manager, screen):
        super().__init__(state_manager, screen)
        
        self.song = None
        self.note_generator = None
        self.active_notes: List[Note] = []
        self.holding_notes: Dict[int, Note] = {}
        
        self.judge = Judge()
        self.score = Score()
        self.particle_system = ParticleSystem()
        
        self.is_paused = False
        self.is_started = False
        self.start_time = 0
        self.current_time_ms = 0
        
        self.title_renderer = TextRenderer(36)
        self.score_renderer = TextRenderer(48)
        self.combo_renderer = TextRenderer(64)
        self.judge_renderer = TextRenderer(48)
        self.hint_renderer = TextRenderer(24)
        
        self.track_width = self.screen_width // TRACK_COUNT
        self.track_colors = [RED, BLUE, YELLOW, PURPLE]
        
        self._setup_buttons()
        
        self.hold_keys_pressed: Dict[int, bool] = {0: False, 1: False, 2: False, 3: False}
        self.pressed_tracks: set = set()
        
        self.last_judge_text = JudgeResult.NONE
        self.judge_display_timer = 0
        
        self.character_animation = 0
        self.stage_brightness = 0
    
    def _setup_buttons(self):
        button_width = 150
        button_height = 50
        
        self.pause_button = Button(
            self.screen_width - button_width - 20, 20,
            button_width, button_height,
            "暂停", callback=self._toggle_pause
        )
        
        self.resume_button = Button(
            self.screen_width // 2 - button_width // 2,
            self.screen_height // 2 - 30,
            button_width, button_height,
            "继续", callback=self._toggle_pause
        )
        
        self.quit_button = Button(
            self.screen_width // 2 - button_width // 2,
            self.screen_height // 2 + 40,
            button_width, button_height,
            "退出", callback=self._exit_to_menu
        )
    
    def set_song(self, song: Song):
        self.song = song
        self.note_generator = NoteGenerator(song.to_dict())
        self.score.set_total_notes(self.note_generator.get_total_notes())
    
    def _toggle_pause(self):
        self.is_paused = not self.is_paused
    
    def _exit_to_menu(self):
        self.state_manager.change_state('menu')
    
    def enter(self):
        try:
            self.active_notes = []
            self.holding_notes = {}
            self.is_paused = False
            self.is_started = False
            self.start_time = 0
            self.current_time_ms = 0
            
            if self.note_generator:
                self.note_generator.reset()
            
            self.score.reset()
            self.particle_system.clear()
            
            self.hold_keys_pressed = {0: False, 1: False, 2: False, 3: False}
            self.pressed_tracks = set()
            
            self.last_judge_text = JudgeResult.NONE
            self.judge_display_timer = 0
            
            self.character_animation = 0
            self.stage_brightness = 0
            
            if self.song and self.note_generator:
                self._start_game()
            else:
                print("警告：没有选择歌曲，返回菜单")
                self.state_manager.change_state('menu')
        except Exception as e:
            print(f"进入游戏状态失败: {e}")
            self.state_manager.change_state('menu')
    
    def _start_game(self):
        self.is_started = True
        self.start_time = pygame.time.get_ticks()
    
    def exit(self):
        pass
    
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._toggle_pause()
                return
            
            if not self.is_paused and event.key in self.KEY_MAP:
                track = self.KEY_MAP[event.key]
                if not self.hold_keys_pressed[track]:
                    self.hold_keys_pressed[track] = True
                    self.pressed_tracks.add(track)
                    self._handle_track_press(track)
        
        elif event.type == pygame.KEYUP:
            if event.key in self.KEY_MAP:
                track = self.KEY_MAP[event.key]
                self.hold_keys_pressed[track] = False
                if track in self.pressed_tracks:
                    self.pressed_tracks.discard(track)
                self._handle_track_release(track)
        
        elif event.type == pygame.MOUSEBUTTONDOWN and not self.is_paused:
            track = self._get_track_from_pos(event.pos)
            if track is not None:
                self.pressed_tracks.add(track)
                self._handle_track_press(track)
        
        elif event.type == pygame.MOUSEBUTTONUP:
            track = self._get_track_from_pos(event.pos)
            if track is not None and track in self.pressed_tracks:
                self.pressed_tracks.discard(track)
                self._handle_track_release(track)
        
        if self.is_paused:
            self.resume_button.handle_event(event)
            self.quit_button.handle_event(event)
        else:
            self.pause_button.handle_event(event)
    
    def _get_track_from_pos(self, pos):
        x, y = pos
        if y < HIT_LINE_Y - 100 or y > JUDGE_LINE_Y + 50:
            return None
        
        track_width = self.screen_width // TRACK_COUNT
        track = x // track_width
        if 0 <= track < TRACK_COUNT:
            return track
        return None
    
    def _handle_track_press(self, track: int):
        for note in self.active_notes:
            if note.track == track and not note.is_hit and not note.is_missed:
                result = self.judge.judge_note(note, self.current_time_ms, 0)
                
                if result in [JudgeResult.PERFECT, JudgeResult.GOOD]:
                    self.score.add_note_result(result)
                    self.last_judge_text = result
                    self.judge_display_timer = self.current_time_ms
                    
                    center_x = track * self.track_width + self.track_width // 2
                    
                    if result == JudgeResult.PERFECT:
                        self.particle_system.create_perfect_effect(center_x, JUDGE_LINE_Y)
                    else:
                        self.particle_system.create_good_effect(center_x, JUDGE_LINE_Y)
                    
                    if self.score.get_combo() % 10 == 0 and self.score.get_combo() > 0:
                        self.particle_system.create_combo_effect(self.screen_width // 2, self.screen_height // 2, self.score.get_combo())
                    
                    self.character_animation = 20
                    self.stage_brightness = 15
                    
                    if note.note_type == NoteType.HOLD:
                        self.holding_notes[track] = note
                    
                    break
                
                elif result == JudgeResult.MISS:
                    self.score.add_note_result(result)
                    self.last_judge_text = result
                    self.judge_display_timer = self.current_time_ms
                    
                    center_x = track * self.track_width + self.track_width // 2
                    self.particle_system.create_miss_effect(center_x, JUDGE_LINE_Y)
                    
                    break
    
    def _handle_track_release(self, track: int):
        if track in self.holding_notes:
            note = self.holding_notes[track]
            if note.is_holding:
                hold_duration = self.current_time_ms - note.hold_start_time
                
                if hold_duration >= note.hold_duration * 0.8:
                    result = JudgeResult.PERFECT
                elif hold_duration >= note.hold_duration * 0.5:
                    result = JudgeResult.GOOD
                else:
                    result = JudgeResult.MISS
                
                self.score.add_note_result(result)
                note.complete_hold()
                
                center_x = track * self.track_width + self.track_width // 2
                if result == JudgeResult.PERFECT:
                    self.particle_system.create_perfect_effect(center_x, JUDGE_LINE_Y)
                elif result == JudgeResult.GOOD:
                    self.particle_system.create_good_effect(center_x, JUDGE_LINE_Y)
                else:
                    self.particle_system.create_miss_effect(center_x, JUDGE_LINE_Y)
            
            del self.holding_notes[track]
    
    def update(self):
        try:
            self.particle_system.update()
            
            if self.is_paused or not self.is_started:
                return
            
            current_ticks = pygame.time.get_ticks()
            self.current_time_ms = current_ticks - self.start_time
            
            if self.note_generator:
                new_notes = self.note_generator.get_active_notes(self.current_time_ms)
                self.active_notes.extend(new_notes)
            
            for note in self.active_notes:
                note.update(self.current_time_ms, NOTE_SPEED)
            
            missed_notes = self.judge.check_miss(self.active_notes, self.current_time_ms, 0)
            for note in missed_notes:
                if not note.is_holding:
                    self.score.add_note_result(JudgeResult.MISS)
                    self.last_judge_text = JudgeResult.MISS
                    self.judge_display_timer = self.current_time_ms
                    
                    try:
                        center_x = note.track * self.track_width + self.track_width // 2
                        self.particle_system.create_miss_effect(center_x, JUDGE_LINE_Y)
                    except Exception:
                        pass
            
            for track, note in list(self.holding_notes.items()):
                try:
                    if note.is_holding and note.hold_duration > 0:
                        hold_progress = (self.current_time_ms - note.hold_start_time) / note.hold_duration
                        if hold_progress >= 1.0:
                            self._handle_track_release(track)
                except Exception:
                    pass
            
            self.active_notes = [n for n in self.active_notes if not n.is_off_screen() or n.is_holding]
            
            if self.character_animation > 0:
                self.character_animation -= 1
            if self.stage_brightness > 0:
                self.stage_brightness -= 0.5
            
            self._check_game_end()
        except Exception as e:
            print(f"更新游戏状态失败: {e}")
    
    def _check_game_end(self):
        if self.note_generator:
            all_notes_processed = not self.note_generator.has_more_notes() and len(self.active_notes) == 0
            
            if all_notes_processed and self.is_started:
                last_note_time = max([n.time_ms for n in self.note_generator.notes], default=0)
                if self.current_time_ms > last_note_time + 2000:
                    self._show_result()
    
    def _show_result(self):
        self.state_manager.states['result'].set_score_data(
            self.score,
            self.song.title if self.song else "Unknown"
        )
        self.state_manager.change_state('result')
    
    def render(self):
        try:
            self.screen.fill(BLACK)
            
            self._draw_background()
            
            self._draw_tracks()
            
            for note in self.active_notes:
                try:
                    self._draw_note(note)
                except Exception:
                    pass
            
            self._draw_judge_line()
            
            self._draw_character()
            
            self._draw_ui()
            
            self.particle_system.draw(self.screen)
            
            if self.is_paused:
                self._draw_pause_overlay()
            
            self.pause_button.draw(self.screen)
        except Exception as e:
            print(f"渲染游戏界面失败: {e}")
    
    def _draw_background(self):
        stage_color = (
            int(20 + self.stage_brightness),
            int(20 + self.stage_brightness),
            int(30 + self.stage_brightness)
        )
        
        pygame.draw.rect(
            self.screen, stage_color,
            (0, HIT_LINE_Y - 50, self.screen_width, self.screen_height - HIT_LINE_Y + 50)
        )
        
        pygame.draw.rect(
            self.screen, (50, 50, 60),
            (0, HIT_LINE_Y - 50, self.screen_width, 5)
        )
    
    def _draw_tracks(self):
        for i in range(TRACK_COUNT + 1):
            x = i * self.track_width
            pygame.draw.line(self.screen, (40, 40, 50), (x, 0), (x, self.screen_height), 2)
        
        for i in range(TRACK_COUNT):
            if i in self.pressed_tracks:
                track_x = i * self.track_width
                color = self.track_colors[i]
                highlight = (
                    min(color[0] + 50, 255),
                    min(color[1] + 50, 255),
                    min(color[2] + 50, 255)
                )
                
                pygame.draw.rect(
                    self.screen, (*highlight, 80),
                    (track_x, JUDGE_LINE_Y - 100, self.track_width, 150)
                )
    
    def _draw_note(self, note: Note):
        if note.is_missed and not note.is_holding:
            return
        
        alpha = 255
        if note.is_hit and not note.is_holding:
            elapsed = self.current_time_ms - note.judge_display_time
            alpha = max(0, 255 - elapsed // 2)
        
        track_width = self.track_width
        track_x = note.track * track_width
        
        if note.note_type == NoteType.HOLD:
            if note.is_holding or not note.is_hit:
                hold_y = note.y
                hold_height = JUDGE_LINE_Y - hold_y
                
                if note.is_holding:
                    hold_height = JUDGE_LINE_Y - note.y - 10
                
                if hold_height > 0:
                    hold_surface = pygame.Surface((note.width, hold_height), pygame.SRCALPHA)
                    hold_color = (*note.color, alpha // 2)
                    pygame.draw.rect(hold_surface, hold_color, (0, 0, note.width, hold_height))
                    pygame.draw.rect(hold_surface, (*WHITE, alpha // 3), (0, 0, note.width, hold_height), 2)
                    self.screen.blit(hold_surface, (note.x, note.y))
        
        note_surface = pygame.Surface((note.width, note.height), pygame.SRCALPHA)
        
        if note.note_type == NoteType.SLIDE:
            pygame.draw.polygon(
                note_surface, (*note.color, alpha),
                [(note.width // 2, 0),
                (note.width, note.height // 2),
                (note.width // 2, note.height),
                (0, note.height // 2)]
            )
        else:
            pygame.draw.rect(note_surface, (*note.color, alpha), (0, 0, note.width, note.height), border_radius=5)
            pygame.draw.rect(note_surface, (*WHITE, alpha // 2), (0, 0, note.width, note.height), 2, border_radius=5)
        
        if note.note_type == NoteType.HOLD:
            hold_indicator = pygame.Surface((note.width - 10, 6), pygame.SRCALPHA)
            pygame.draw.rect(hold_indicator, (*WHITE, alpha), (0, 0, note.width - 10, 6), border_radius=3)
            note_surface.blit(hold_indicator, (5, note.height - 15))
        
        self.screen.blit(note_surface, (note.x, note.y))
    
    def _draw_judge_line(self):
        pygame.draw.line(
            self.screen, WHITE,
            (0, JUDGE_LINE_Y), (self.screen_width, JUDGE_LINE_Y), 4
        )
        
        pygame.draw.line(
            self.screen, GRAY,
            (0, HIT_LINE_Y), (self.screen_width, HIT_LINE_Y), 2
        )
        
        for i in range(TRACK_COUNT):
            track_x = i * self.track_width + self.track_width // 2
            pygame.draw.circle(
                self.screen, self.track_colors[i],
                (track_x, JUDGE_LINE_Y), 8
            )
    
    def _draw_character(self):
        center_x = self.screen_width // 2
        base_y = HIT_LINE_Y - 30
        
        bounce = self.character_animation * 2
        
        body_width = 60
        body_height = 80
        
        body_color = (200, 150, 100)
        pygame.draw.ellipse(
            self.screen, body_color,
            (center_x - body_width // 2, base_y - body_height - bounce, body_width, body_height)
        )
        
        head_radius = 30
        pygame.draw.circle(
            self.screen, (255, 220, 180),
            (center_x, base_y - body_height - head_radius - bounce), head_radius
        )
        
        eye_y = base_y - body_height - head_radius - 5 - bounce
        pygame.draw.circle(self.screen, BLACK, (center_x - 10, eye_y), 4)
        pygame.draw.circle(self.screen, BLACK, (center_x + 10, eye_y), 4)
        
        if self.character_animation > 0:
            pygame.draw.arc(
                self.screen, (255, 100, 100),
                (center_x - 15, eye_y + 5, 30, 15),
                3.14, 0, 3
            )
    
    def _draw_ui(self):
        score_text = self.score_renderer.render(f"分数: {self.score.get_total_score()}", WHITE)
        self.screen.blit(score_text, (20, 20))
        
        combo = self.score.get_combo()
        if combo > 0:
            combo_color = ORANGE if combo >= 50 else YELLOW if combo >= 20 else WHITE
            combo_text = self.combo_renderer.render(f"{combo} COMBO!", combo_color)
            combo_rect = combo_text.get_rect(centerx=self.screen_width // 2, y=100)
            self.screen.blit(combo_text, combo_rect)
        
        if self.current_time_ms - self.judge_display_timer < 1000:
            judge_text = ""
            judge_color = WHITE
            
            if self.last_judge_text == JudgeResult.PERFECT:
                judge_text = "PERFECT!"
                judge_color = YELLOW
            elif self.last_judge_text == JudgeResult.GOOD:
                judge_text = "GOOD!"
                judge_color = BLUE
            elif self.last_judge_text == JudgeResult.MISS:
                judge_text = "MISS..."
                judge_color = RED
            
            if judge_text:
                alpha = 255 - int((self.current_time_ms - self.judge_display_timer) / 1000 * 255)
                judge_surface = self.judge_renderer.render(judge_text, judge_color)
                judge_surface.set_alpha(alpha)
                judge_rect = judge_surface.get_rect(centerx=self.screen_width // 2, y=200)
                self.screen.blit(judge_surface, judge_rect)
        
        if self.song:
            song_text = self.title_renderer.render(self.song.title, GRAY)
            song_rect = song_text.get_rect(centerx=self.screen_width // 2, y=20)
            self.screen.blit(song_text, song_rect)
        
        accuracy = self.score.get_accuracy_percent()
        accuracy_text = self.hint_renderer.render(f"准确率: {accuracy:.1f}%", GRAY)
        self.screen.blit(accuracy_text, (20, 80))
        
        progress = 0
        if self.song and self.song.duration > 0:
            progress = min(1.0, self.current_time_ms / self.song.duration)
        
        progress_bar_width = 300
        progress_bar_height = 10
        progress_bar_x = self.screen_width - progress_bar_width - 20
        progress_bar_y = 100
        
        pygame.draw.rect(self.screen, DARK_GRAY, (progress_bar_x, progress_bar_y, progress_bar_width, progress_bar_height))
        pygame.draw.rect(self.screen, ORANGE, (progress_bar_x, progress_bar_y, int(progress_bar_width * progress), progress_bar_height))
    
    def _draw_pause_overlay(self):
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        pause_title = self.combo_renderer.render("游戏暂停", WHITE)
        pause_rect = pause_title.get_rect(centerx=self.screen_width // 2, y=self.screen_height // 2 - 100)
        self.screen.blit(pause_title, pause_rect)
        
        self.resume_button.draw(self.screen)
        self.quit_button.draw(self.screen)

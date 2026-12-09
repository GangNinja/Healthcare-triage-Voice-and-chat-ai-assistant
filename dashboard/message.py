"""Fullscreen interactive music player
   - Fullscreen by default (F toggles)
   - Top-center: Song name + status
   - Bottom-center: interactive progress bar (click/drag to seek)
   - Buttons for -5s and +5s (clickable + Left/Right keys)
   - Bottom-center-right: current_time / total_time
   - Bottom-right: small volume slider (click/drag)
   - Background image: "Image.png" (optional)
   - Keys: Enter=Play/Pause, Esc=Quit, M=Mute, F=Fullscreen, ←/→ seek 5s
"""
import pygame
import sys
import os

# ------------- CONFIG -------------
song = "C:/Users/HOMELANDER/Music/MOLIY, Shenseea, Skillibeng, Silent Addy - Shake It To The Max (Fly) (Remix) (OFFICIAL MUSIC VIDEO) - MOLIY.mp3"   # <- your file
ICON = "C:/Users/HOMELANDER/Downloads/screen.png"     # optional
BG_IMAGE = "C:/Users/HOMELANDER/Pictures/Wallpapers/mitsuha-and-taki-anime-4k-orzuxcv9hfef7s1r.jfif"            # background image (optional)
SEEK_STEP = 5.0                   # seconds for forward/back buttons
# ----------------------------------

pygame.init()
pygame.font.init()
try:
    pygame.mixer.init()
except Exception as e:
    print("Audio init error:", e)
    pygame.quit()
    sys.exit(1)

# safe icon
if os.path.isfile(ICON):
    try:
        pygame.display.set_icon(pygame.image.load(ICON))
    except Exception:
        pass

if not os.path.isfile(song):
    print(f"Song file not found: {song}")
    pygame.quit()
    sys.exit(1)

try:
    pygame.mixer.music.load(song)
except Exception as e:
    print("Error loading song:", e)
    pygame.quit()
    sys.exit(1)

# Try to know song length (secs)
song_length = None
try:
    snd = pygame.mixer.Sound(song)
    song_length = snd.get_length()
except Exception:
    song_length = None

# Try load background image (non-fatal)
bg_image = None
if os.path.isfile(BG_IMAGE):
    try:
        bg_image = pygame.image.load(BG_IMAGE).convert()
    except Exception:
        bg_image = None

TITLE_FONT = pygame.font.Font(None, 48)
SMALL_FONT = pygame.font.Font(None, 20)

# State
volume = 1.0
pygame.mixer.music.set_volume(volume)
playing = False
paused = False
muted = False

# Time tracking across pause/unpause
play_start_ticks = None
accumulated_play_time = 0.0

# Display / fullscreen
fullscreen = True
info = pygame.display.Info()
screen_w, screen_h = info.current_w, info.current_h
if fullscreen:
    screen = pygame.display.set_mode((screen_w, screen_h), pygame.FULLSCREEN)
else:
    screen = pygame.display.set_mode((800, 480))
pygame.display.set_caption(f"Music Player - {os.path.basename(song)}")

clock = pygame.time.Clock()
FPS = 60

# Volume slider geometry (relative size)
SLIDER_WIDTH = 180
SLIDER_HEIGHT = 12
KNOB_W, KNOB_H = 12, 20

# Progress bar geometry (relative)
PROG_WIDTH_RATIO = 0.55
PROG_HEIGHT = 18
PROG_Y_OFFSET = 120

# Seeking / dragging flags
dragging_volume = False
dragging_progress = False
progress_drag_seconds = None

def format_time(seconds):
    if seconds is None:
        return "--:--"
    s = int(round(seconds))
    if s < 0:
        s = 0
    m = s // 60
    sec = s % 60
    return f"{m:02d}:{sec:02d}"

def get_elapsed_seconds():
    global accumulated_play_time, play_start_ticks
    if play_start_ticks is None:
        return accumulated_play_time
    else:
        return accumulated_play_time + (pygame.time.get_ticks() - play_start_ticks) / 1000.0

def start_playing(from_beginning=False):
    global play_start_ticks, accumulated_play_time, playing, paused
    if from_beginning:
        try:
            pygame.mixer.music.play(start=0.0)
        except TypeError:
            pygame.mixer.music.play()
        accumulated_play_time = 0.0
    else:
        if accumulated_play_time == 0.0 and not paused:
            try:
                pygame.mixer.music.play()
            except Exception:
                pygame.mixer.music.play()
        else:
            try:
                pygame.mixer.music.unpause()
            except Exception:
                try:
                    pygame.mixer.music.play()
                except Exception:
                    pass
    play_start_ticks = pygame.time.get_ticks()
    playing = True
    paused = False

def pause_playback():
    global play_start_ticks, accumulated_play_time, playing, paused
    try:
        pygame.mixer.music.pause()
    except Exception:
        pass
    if play_start_ticks is not None:
        accumulated_play_time += (pygame.time.get_ticks() - play_start_ticks) / 1000.0
    play_start_ticks = None
    playing = False
    paused = True

def stop_and_reset():
    global play_start_ticks, accumulated_play_time, playing, paused
    try:
        pygame.mixer.music.stop()
    except Exception:
        pass
    play_start_ticks = None
    accumulated_play_time = 0.0
    playing = False
    paused = False

def seek_to(seconds):
    """Seek to an absolute position (seconds). Updates playback state and timers."""
    global accumulated_play_time, play_start_ticks, playing, paused
    if seconds is None:
        return
    # clamp if we know length
    if song_length is not None:
        seconds = max(0.0, min(song_length, seconds))
    else:
        seconds = max(0.0, seconds)

    accumulated_play_time = float(seconds)
    # If currently playing, start from new position
    if playing:
        try:
            # use start=... where supported
            pygame.mixer.music.play(start=seconds)
        except TypeError:
            # older pygame may raise TypeError if start kw not supported
            try:
                pygame.mixer.music.play()
            except Exception:
                pass
        play_start_ticks = pygame.time.get_ticks()
    else:
        # if paused or stopped, set position and remain paused
        try:
            pygame.mixer.music.play(start=seconds)
            pygame.mixer.music.pause()
        except TypeError:
            try:
                pygame.mixer.music.play()
                pygame.mixer.music.pause()
            except Exception:
                pass
        play_start_ticks = None

def change_position(delta_seconds):
    """Move forward/back by delta (can be negative)."""
    cur = get_elapsed_seconds()
    new = cur + delta_seconds
    seek_to(new)

# MAIN LOOP
running = True
while running:
    # dynamic sizes
    info = pygame.display.Info()
    screen_w, screen_h = info.current_w, info.current_h

    # background
    if bg_image is not None:
        try:
            bg_scaled = pygame.transform.smoothscale(bg_image, (screen_w, screen_h))
            screen.blit(bg_scaled, (0,0))
        except Exception:
            screen.fill((18,18,18))
    else:
        screen.fill((18,18,18))

    # progress geometry
    prog_w = int(screen_w * PROG_WIDTH_RATIO)
    prog_h = PROG_HEIGHT
    prog_x = (screen_w - prog_w) // 2
    prog_y = screen_h - PROG_Y_OFFSET
    prog_rect = pygame.Rect(prog_x, prog_y, prog_w, prog_h)

    # volume slider geometry
    slider_w = SLIDER_WIDTH
    slider_h = SLIDER_HEIGHT
    slider_x = screen_w - slider_w - 28
    slider_y = screen_h - 60
    slider_rect = pygame.Rect(slider_x, slider_y, slider_w, slider_h)
    usable_w = slider_w - KNOB_W
    knob_x = slider_x + int(volume * usable_w)
    knob_rect = pygame.Rect(knob_x, slider_y - (KNOB_H - slider_h)//2, KNOB_W, KNOB_H)

    # forward/back button geometry (left/right of progress)
    btn_w, btn_h = 44, 36
    btn_gap = 12
    left_btn_rect = pygame.Rect(prog_x - btn_w - btn_gap, prog_y + prog_h//2 - btn_h//2, btn_w, btn_h)
    right_btn_rect = pygame.Rect(prog_x + prog_w + btn_gap, prog_y + prog_h//2 - btn_h//2, btn_w, btn_h)

    # event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:  # play/pause
                if not playing:
                    start_playing(from_beginning=False)
                else:
                    pause_playback()

            elif event.key == pygame.K_ESCAPE:
                running = False

            elif event.key == pygame.K_f:
                fullscreen = not fullscreen
                if fullscreen:
                    screen = pygame.display.set_mode((0,0), pygame.FULLSCREEN)
                else:
                    screen = pygame.display.set_mode((800,480))

            elif event.key == pygame.K_m:
                if muted:
                    muted = False
                    pygame.mixer.music.set_volume(volume)
                else:
                    muted = True
                    pygame.mixer.music.set_volume(0.0)

            elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                volume = min(1.0, volume + 0.05)
                if not muted:
                    pygame.mixer.music.set_volume(volume)

            elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                volume = max(0.0, volume - 0.05)
                if not muted:
                    pygame.mixer.music.set_volume(volume)

            elif event.key == pygame.K_RIGHT:
                change_position(SEEK_STEP)
            elif event.key == pygame.K_LEFT:
                change_position(-SEEK_STEP)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            # Volume knob/slider
            if knob_rect.collidepoint(mx, my):
                dragging_volume = True
            elif slider_rect.collidepoint(mx, my):
                # click on slider: set volume
                rel = (mx - slider_x - (KNOB_W // 2)) / usable_w
                volume = max(0.0, min(1.0, rel))
                if not muted:
                    pygame.mixer.music.set_volume(volume)
                # knob_rect.x = slider_x + int(volume * usable_w)  # will be recomputed next frame
                dragging_volume = True

            # Progress bar (seek)
            if prog_rect.collidepoint(mx, my):
                if song_length is not None:
                    pct = (mx - prog_x) / prog_w
                    progress_drag_seconds = pct * song_length
                    dragging_progress = True
                else:
                    # if length unknown, approximate using get_pos fallback
                    pos_ms = pygame.mixer.music.get_pos()
                    if pos_ms >= 0:
                        progress_drag_seconds = (mx - prog_x) / prog_w * (pos_ms/1000.0 + 10.0)  # rough
                        dragging_progress = True

            # Buttons
            if left_btn_rect.collidepoint(mx, my):
                change_position(-SEEK_STEP)
            if right_btn_rect.collidepoint(mx, my):
                change_position(SEEK_STEP)

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            # apply pending progress seek when mouse released
            if dragging_progress and progress_drag_seconds is not None:
                seek_to(progress_drag_seconds)
            dragging_progress = False
            progress_drag_seconds = None
            dragging_volume = False

        elif event.type == pygame.MOUSEMOTION:
            mx, my = event.pos
            if pygame.mouse.get_pressed()[0] and dragging_volume:
                rel = (mx - slider_x - (KNOB_W // 2)) / usable_w
                volume = max(0.0, min(1.0, rel))
                if not muted:
                    pygame.mixer.music.set_volume(volume)
            if pygame.mouse.get_pressed()[0] and dragging_progress:
                if prog_w > 0:
                    pct = max(0.0, min(1.0, (mx - prog_x) / prog_w))
                    if song_length is not None:
                        progress_drag_seconds = pct * song_length
                    else:
                        pos_ms = pygame.mixer.music.get_pos()
                        if pos_ms >= 0:
                            progress_drag_seconds = pct * (pos_ms / 1000.0 + 10.0)

    # Determine elapsed time (use drag value if actively dragging progress)
    if dragging_progress and progress_drag_seconds is not None:
        elapsed = progress_drag_seconds
    else:
        elapsed = get_elapsed_seconds()

    # Cap and handle natural end-of-song
    if song_length is not None:
        if elapsed >= song_length:
            stop_and_reset()
            elapsed = min(elapsed, song_length)

    # DRAW UI (over background)
    # Title top-center
    song_title = os.path.basename(song).rsplit(".", 1)[0]
    title_surf = TITLE_FONT.render(song_title, True, (240, 240, 240))
    title_rect = title_surf.get_rect(center=(screen_w//2, 60))
    screen.blit(title_surf, title_rect)

    # status under title
    status_text = "Playing" if playing else "Paused"
    status_surf = SMALL_FONT.render(status_text, True, (200, 200, 200))
    status_rect = status_surf.get_rect(center=(screen_w//2, 110))
    screen.blit(status_surf, status_rect)

    # Draw progress bar background & fill
    pygame.draw.rect(screen, (60,60,60), prog_rect, border_radius=8)
    if song_length:
        pct = max(0.0, min(1.0, elapsed / song_length))
    else:
        try:
            pos_ms = pygame.mixer.music.get_pos()
            pct = max(0.0, min(1.0, (pos_ms/1000.0) / max(1.0, (pos_ms/1000.0 + 1e-6))))
        except Exception:
            pct = 0.0
    fill_w = int(prog_w * pct)
    fill_rect = pygame.Rect(prog_x, prog_y, fill_w, prog_h)
    pygame.draw.rect(screen, (30,160,255), fill_rect, border_radius=8)

    # Progress knob
    knob_px = prog_x + fill_w
    pygame.draw.circle(screen, (230,230,230), (knob_px, prog_y + prog_h//2), 8)

    # Draw forward/back buttons (simple triangles inside rounded rect)
    pygame.draw.rect(screen, (40,40,40), left_btn_rect, border_radius=8)
    pygame.draw.rect(screen, (40,40,40), right_btn_rect, border_radius=8)
    # left triangle
    lcx = left_btn_rect.centerx
    lcy = left_btn_rect.centery
    pygame.draw.polygon(screen, (220,220,220), [(lcx+10, lcy-12), (lcx+10, lcy+12), (lcx-6, lcy)])
    # right triangle
    rcx = right_btn_rect.centerx
    rcy = right_btn_rect.centery
    pygame.draw.polygon(screen, (220,220,220), [(rcx-10, rcy-12), (rcx-10, rcy+12), (rcx+6, rcy)])

    # Time text
    cur_time_s = format_time(elapsed if song_length is not None or elapsed >= 0 else None)
    total_time_s = format_time(song_length)
    time_text = f"{cur_time_s} / {total_time_s}"
    time_surf = SMALL_FONT.render(time_text, True, (220,220,220))
    # place it between progress and slider while preventing overlap
    time_x = min(prog_x + prog_w + 16 + btn_w + 8, slider_x - 110)
    time_rect = time_surf.get_rect(midleft=(time_x, prog_y + prog_h//2))
    screen.blit(time_surf, time_rect)

    # Volume slider
    pygame.draw.rect(screen, (80,80,80), slider_rect, border_radius=6)
    filled_vol_rect = pygame.Rect(slider_x, slider_y, knob_rect.centerx - slider_x, slider_h)
    pygame.draw.rect(screen, (30,160,255), filled_vol_rect, border_radius=6)
    shadow = knob_rect.copy()
    shadow.move_ip(1,2)
    pygame.draw.rect(screen, (10,10,10), shadow, border_radius=6)
    pygame.draw.rect(screen, (240,240,240), knob_rect, border_radius=6)
    vol_pct = int(volume * 100)
    vol_surf = SMALL_FONT.render(f"{vol_pct}%", True, (200,200,200))
    vs_rect = vol_surf.get_rect(midright=(slider_x - 12, slider_y + slider_h//2))
    screen.blit(vol_surf, vs_rect)

    # Instructions bottom-left
    instr = SMALL_FONT.render("Enter=Play/Pause  ←/→ = ±5s  F=FullScreen  M=Mute  Esc=Quit", True, (160,160,160))
    screen.blit(instr, (20, screen_h - 40))

    pygame.display.flip()
    clock.tick(FPS)

# cleanup
pygame.mixer.music.stop()
pygame.quit()
sys.exit(0)
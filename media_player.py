import pygame
import os

def play_song(song_path):
    pygame.mixer.init()
    pygame.mixer.music.load(song_path)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

def play_video(video_path):
    # For simplicity, we'll just open the video with default player
    os.startfile(video_path)

def stop_media():
    pygame.mixer.music.stop()
import pygame
import numpy as np
import threading
import time

# ─────────────────────────────────────────────
# PLAY CLASS
# ─────────────────────────────────────────────

class PlayClass:
    SAMPLE_RATE = 44100
    NOTES = {
        'Do':  261.63, 'Re':  293.66, 'Mi':  329.63, 'Fa':  349.23,
        'Sol': 392.00, 'La':  440.00, 'Si':  493.88, 'Dol': 523.25,
    }
    FINGER_NOTES = {
        (0, 0): 'Fa',  (0, 1): 'Mi',  (0, 2): 'Re',  (0, 3): 'Do',
        (1, 0): 'Sol', (1, 1): 'La',  (1, 2): 'Si',  (1, 3): 'Dol',
    }

    def __init__(self):
        pygame.mixer.init(frequency=self.SAMPLE_RATE, size=-16, channels=2, buffer=512)
        pygame.mixer.set_num_channels(16)
        self._active = {}  # key: (HandNo, FingerId) → channel

    def _build_wave(self, frequency, volume):
        t = np.linspace(0, 1.0, self.SAMPLE_RATE, False)
        wave = np.sin(2 * np.pi * frequency * t) * volume
        fade = int(self.SAMPLE_RATE * 0.01)
        wave[:fade]  *= np.linspace(0, 1, fade)
        wave[-fade:] *= np.linspace(1, 0, fade)
        wave = (wave * 32767).astype(np.int16)
        return pygame.sndarray.make_sound(np.column_stack([wave, wave]))

    def _stop_after_delay(self, key, hold_time):
        def _run():
            time.sleep(hold_time)
            if key in self._active:
                self._active[key].stop()
                del self._active[key]
        threading.Thread(target=_run, daemon=True).start()

    def play(self, HandNo, FingerId, velocity):
        """
        Play a note for a finger.
        velocity → volume + hold time.
        """
        key = (HandNo, FingerId)
        note = self.FINGER_NOTES.get(key)
        if not note:
            return

        hold_time = 0.1 + (velocity * 0.9)  # 0.1s → 1.0s based on velocity

        if key in self._active:
            self._active[key].set_volume(velocity)
        else:
            sound = self._build_wave(self.NOTES[note], volume=velocity)
            channel = pygame.mixer.find_channel()
            if not channel:
                return
            channel.play(sound, loops=-1)
            self._active[key] = channel
            print(f"PLAY Hand:{HandNo} Finger:{FingerId} Note:{note} Vol:{velocity:.2f} Hold:{hold_time:.2f}s")

        self._stop_after_delay(key, hold_time)


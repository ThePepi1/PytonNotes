import pygame
import numpy as np
import threading

class PlayClass:
    SAMPLE_RATE = 44100

    NOTES = {
        'Do':  261.63, 'Re':  293.66, 'Mi':  329.63, 'Fa':  349.23,
        'Sol': 392.00, 'La':  440.00, 'Si':  493.88, 'Dol': 523.25,
    }
    NOTES2 = {
        'Do':  261.63, 'Re':  293.66, 'Mi':  329.63, 'Fa':  349.23,
        'Sol': 392.00, 'La':  440.00, 'Si':  493.88, 'Dol': 523.25,
    }

    FINGER_NOTES = {
        (0, 0): 'Fa',  (0, 1): 'Mi',  (0, 2): 'Re',  (0, 3): 'Do',
        (1, 0): 'Sol', (1, 1): 'La',  (1, 2): 'Si',  (1, 3): 'Dol',
    }

    def __init__(self):
        pygame.mixer.init(frequency=self.SAMPLE_RATE, size=-16, channels=2, buffer=2048)
        pygame.mixer.set_num_channels(len(self.NOTES))

        self._waves = {
            note: self._build_wave(freq)
            for note, freq in self.NOTES.items()
        }

        self._channels = {
            note: pygame.mixer.Channel(i)
            for i, note in enumerate(self.NOTES.keys())
        }

        self._contributors = {note: {} for note in self.NOTES}

        self._timers = {}

        self._lock = threading.Lock()

    def _build_wave(self, frequency):
        t = np.linspace(0, 1.0, self.SAMPLE_RATE, False)
        wave = np.sin(2 * np.pi * frequency * t)
        fade = int(self.SAMPLE_RATE * 0.01)
        wave[:fade]  *= np.linspace(0, 1, fade)
        wave[-fade:] *= np.linspace(1, 0, fade)
        wave = (wave * 32767).astype(np.int16)
        return pygame.sndarray.make_sound(np.column_stack([wave, wave]))

    def _combined_volume(self, note):

        velocities = self._contributors[note].values()
        if not velocities:
            return 0.0
        return min(sum(velocities), 1.0)

    def _schedule_stop(self, note, finger_key, hold_time):
        timer_key = (note, finger_key)
        if timer_key in self._timers:
            self._timers[timer_key].cancel()

        def _run():
            with self._lock:
                self._contributors[note].pop(finger_key, None)
                if not self._contributors[note]:
                    self._channels[note].stop()
                else:
                    self._channels[note].set_volume(self._combined_volume(note))
                self._timers.pop(timer_key, None)

        timer = threading.Timer(hold_time, _run)
        timer.daemon = True
        timer.start()
        self._timers[timer_key] = timer

    def play(self, HandNo, FingerId, velocity):

        finger_key = (HandNo, FingerId)
        note = self.FINGER_NOTES.get(finger_key)
        if not note:
            return

        hold_time = 0.1 + (velocity * 0.9)
        channel   = self._channels[note]

        with self._lock:
            self._contributors[note][finger_key] = velocity
            combined = self._combined_volume(note)

            if channel.get_busy():
                channel.set_volume(combined)
            else:
                channel.set_volume(combined)
                channel.play(self._waves[note], loops=-1)

        self._schedule_stop(note, finger_key, hold_time)

        print(f"PLAY Hand:{HandNo} Finger:{FingerId} Note:{note} "
              f"Vol:{velocity:.2f} Blended:{combined:.2f} Hold:{hold_time:.2f}s")

    def stop_all(self):
        for timer in self._timers.values():
            timer.cancel()
        for channel in self._channels.values():
            channel.stop()
        self._timers.clear()
        self._contributors = {note: {} for note in self.NOTES}
#!/usr/bin/env python3
"""
AudioManager - Opus codec wrapper with PyAudio I/O.
Optimized for low latency and CPU usage.
"""

import os
import threading
import time
import queue
import opuslib

# On Linux, prefer PulseAudio/pipewire over ALSA to avoid ALSA misconfiguration crashes.
# This disables the ALSA host API in PortAudio, forcing it to use PulseAudio or other backends.
if os.name != 'nt':  # Not Windows
    os.environ.setdefault('PORTAUDIO_DISABLE_ALSA', '1')

import pyaudio

class AudioStream:
    """Individual audio stream for a peer (capture or playback)."""

    def __init__(self, is_playback=False, pyaudio_instance=None):
        self.is_playback = is_playback
        self.running = False
        self.thread = None
        self.callback = None
        self.input_queue = None  # For playback: receive encoded audio

        # PyAudio – use shared instance if provided
        self.p = pyaudio_instance
        self.stream = None

        # Opus codec
        self.encoder = None
        self.decoder = None

        # Audio settings
        self.sample_rate = 48000  # 48kHz (Opus standard)
        self.channels = 1  # Mono (saves bandwidth, voice is typically mono)
        self.frame_size = 960  # 20ms at 48kHz (960 samples)
        self.bitrate = 64000  # 64 kbps (good voice quality)
        self.application = opuslib.APPLICATION_VOIP

    def start_capture(self, callback):
        """Start audio capture and encoding."""
        self.callback = callback
        self.running = True
        self.thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.thread.start()

    def start_playback(self, input_queue):
        """Start audio playback and decoding."""
        self.input_queue = input_queue
        self.running = True
        self.thread = threading.Thread(target=self._playback_loop, daemon=True)
        self.thread.start()

    def _init_encoder(self):
        """Initialize Opus encoder."""
        self.encoder = opuslib.Encoder(
            self.sample_rate,
            self.channels,
            self.application
        )
        self.encoder.bitrate = self.bitrate
        # Optimize for voice
        self.encoder.lsb_depth = 16
        self.encoder.signals = opuslib.SIGNAL_VOICE

    def _init_decoder(self):
        """Initialize Opus decoder."""
        self.decoder = opuslib.Decoder(
            self.sample_rate,
            self.channels
        )

    def _capture_loop(self):
        """Capture audio from microphone, encode, send to callback."""
        if self.p is None:
            print("ERROR: PyAudio instance not provided")
            return

        try:
            # Find a suitable input device
            device_index = self._find_input_device()
            if device_index is None:
                print("ERROR: No audio input device found. Ensure microphone is connected and permissions granted.")
                return

            self.stream = self.p.open(
                format=pyaudio.paInt16,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=self.frame_size
            )
            self._init_encoder()

            while self.running:
                try:
                    # Read raw audio
                    raw_data = self.stream.read(self.frame_size, exception_on_overflow=False)
                    if raw_data and len(raw_data) == self.frame_size * 2:  # 16-bit = 2 bytes per sample
                        # Encode to Opus (opuslib requires frame_size)
                        encoded = self.encoder.encode(raw_data, self.frame_size)
                        # Send to callback
                        if self.callback and not self.muted:
                            self.callback(encoded)
                except Exception as e:
                    print(f"Capture error: {e}")
                    time.sleep(0.001)

        except Exception as e:
            print(f"Failed to open audio input: {e}")
        finally:
            self._cleanup()

    def _find_input_device(self):
        """Find a working input device. Prefer pipewire or pulse, fall back to any."""
        # Preferred backends (PipeWire/PulseAudio virtual devices)
        preferred_keywords = ['pipewire', 'pulse', 'default']

        # First pass: look for preferred devices
        for i in range(self.p.get_device_count()):
            try:
                info = self.p.get_device_info_by_index(i)
                if info['maxInputChannels'] > 0:
                    name = info['name'].lower()
                    if any(keyword in name for keyword in preferred_keywords):
                        print(f"Using input device: {info['name']}")
                        return i
            except Exception:
                continue

        # Second pass: any input device
        for i in range(self.p.get_device_count()):
            try:
                info = self.p.get_device_info_by_index(i)
                if info['maxInputChannels'] > 0:
                    print(f"Using input device (fallback): {info['name']}")
                    return i
            except Exception:
                continue

        return None

    def _playback_loop(self):
        """Receive encoded audio, decode, play to speakers."""
        if self.p is None:
            print("ERROR: PyAudio instance not provided")
            return

        try:
            # Find a suitable output device
            device_index = self._find_output_device()
            if device_index is None:
                print("ERROR: No audio output device found. Ensure speakers/headphones are connected.")
                return

            self.stream = self.p.open(
                format=pyaudio.paInt16,
                channels=self.channels,
                rate=self.sample_rate,
                output=True,
                output_device_index=device_index,
                frames_per_buffer=self.frame_size
            )
            self._init_decoder()

            while self.running:
                try:
                    # Get encoded audio from queue (with small timeout)
                    try:
                        addr, encoded_data = self.input_queue.get(timeout=0.05)
                    except queue.Empty:
                        continue

                    if encoded_data:
                        # Decode Opus to PCM
                        pcm_data = self.decoder.decode(encoded_data)
                        if pcm_data:
                            # Play audio
                            self.stream.write(pcm_data)
                except Exception as e:
                    print(f"Playback error: {e}")

        except Exception as e:
            print(f"Failed to open audio output: {e}")
        finally:
            self._cleanup()

    def _find_output_device(self):
        """Find a working output device. Prefer pipewire or pulse, fall back to any."""
        # Preferred backends (PipeWire/PulseAudio virtual devices)
        preferred_keywords = ['pipewire', 'pulse', 'default']

        # First pass: look for preferred devices
        for i in range(self.p.get_device_count()):
            try:
                info = self.p.get_device_info_by_index(i)
                if info['maxOutputChannels'] > 0:
                    name = info['name'].lower()
                    if any(keyword in name for keyword in preferred_keywords):
                        print(f"Using output device: {info['name']}")
                        return i
            except Exception:
                continue

        # Second pass: any output device
        for i in range(self.p.get_device_count()):
            try:
                info = self.p.get_device_info_by_index(i)
                if info['maxOutputChannels'] > 0:
                    print(f"Using output device (fallback): {info['name']}")
                    return i
            except Exception:
                continue

        return None

    def _cleanup(self):
        """Clean up stream resources (PyAudio instance is shared, do not terminate)."""
        try:
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
        except:
            pass
        # Note: PyAudio instance is managed by AudioManager, do not terminate here.

    def stop(self):
        """Stop audio stream gracefully."""
        self.running = False
        # Interrupt blocking I/O to exit thread quickly
        try:
            if self.stream:
                self.stream.stop_stream()
        except:
            pass
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=1.0)
        self._cleanup()


class AudioManager:
    """Manages multiple audio streams for different peers."""

    def __init__(self):
        self.muted = False
        self.capture_active = False
        self.playback_streams = {}  # (addr) -> AudioStream for playback

        # Shared PyAudio instance to avoid multiple initializations
        self.p = pyaudio.PyAudio()

        # For host/multi-peer: separate audio thread per peer for playback
        self.capture_stream = AudioStream(is_playback=False, pyaudio_instance=self.p)
        self.capture_stream.muted = False

    def start_capture(self, send_callback):
        """Start microphone capture (single for all peers)."""
        if not self.capture_active:
            self.capture_stream.callback = send_callback
            self.capture_stream.start_capture(None)  # thread manages its own send loop
            self.capture_active = True

    def start_playback(self, receive_queue):
        """
        Start playback for incoming audio.
        Note: For simplicity in this version, we use a single shared playback stream.
        All incoming audio (from different peers) plays on same output.
        """
        # Use a dedicated AudioStream for playback
        playback = AudioStream(is_playback=True, pyaudio_instance=self.p)
        playback.input_queue = receive_queue
        playback.start_playback(receive_queue)
        self.playback_streams["main"] = playback

    def mute(self, is_muted):
        """Toggle mute state."""
        self.muted = is_muted
        if hasattr(self.capture_stream, 'muted'):
            self.capture_stream.muted = is_muted

    def stop(self):
        """Stop all audio streams and terminate shared PyAudio."""
        self.capture_active = False
        if self.capture_stream:
            self.capture_stream.stop()
        for stream in self.playback_streams.values():
            stream.stop()
        self.playback_streams.clear()
        # Terminate shared PyAudio after all streams are closed
        try:
            self.p.terminate()
        except:
            pass

#!/usr/bin/env python3
"""
VoiceChat P2P - Entry Point
A lightweight UDP-based peer-to-peer voice chat application.
"""

import sys
import signal
import threading
import queue
import select
import socket
import time
from gui import VoiceChatGUI
from network import NetworkHandler
from audio import AudioManager

class VoiceChatApp:
    """Main application coordinator."""
    def __init__(self):
        self.network = NetworkHandler()
        self.audio = AudioManager()
        self.gui = VoiceChatGUI(self)
        self.running = True
        self.audio_playback_queue = None  # Queue for audio playback (separate from network receive)

        # Handle Ctrl+C gracefully
        signal.signal(signal.SIGINT, self.signal_handler)

    def signal_handler(self, sig, frame):
        """Handle Ctrl+C."""
        self.quit()

    def host(self, port: int, use_upnp: bool):
        """Start as host."""
        try:
            host_ip = "0.0.0.0"

            # Try UPnP if requested
            external_ip = None
            if use_upnp:
                try:
                    from upnp import add_port_mapping
                    external_ip = add_port_mapping(port, "UDP")
                    print(f"UPnP: External IP = {external_ip}")
                except Exception as e:
                    print(f"UPnP failed: {e}")
                    external_ip = None

            # Start network listener
            self.network.start_listening(port)
            print(f"Host listening on {host_ip}:{port}")

            # Create playback queue for this session
            self.audio_playback_queue = queue.Queue(maxsize=100)

            # Start audio capture for host's own voice
            def send_callback(data):
                # Host sends to all connected peers
                self.network.broadcast(data)

            self.audio.start_capture(send_callback)
            self.audio.start_playback(self.audio_playback_queue)

            # Update GUI with connection info
            if external_ip:
                self.gui.set_host_info(external_ip, port, upnp_success=True)
            else:
                local_ip = self.get_local_ip()
                self.gui.set_host_info(local_ip, port, upnp_success=False)

            # Start network receiver loop in separate thread
            self.network_thread = threading.Thread(target=self._network_receiver, daemon=True)
            self.network_thread.start()

        except Exception as e:
            self.gui.show_error(f"Failed to host: {e}")
            self.gui.reset()

    def join(self, host_ip: str, port: int):
        """Join a host."""
        try:
            host_addr = (host_ip, port)

            # Start network (bind to any port)
            self.network.start_listening(0)  # 0 = any available port
            print(f"Client prepared, will connect to {host_addr}")

            # Send JOIN message
            self.network.sendto(b"JOIN", host_addr)

            # Create playback queue for this session
            self.audio_playback_queue = queue.Queue(maxsize=100)

            # Start audio capture and playback
            def send_callback(data):
                # Client only sends to host
                self.network.sendto(data, host_addr)

            self.audio.start_capture(send_callback)
            self.audio.start_playback(self.audio_playback_queue)

            self.gui.set_status(f"Connected to {host_ip}:{port}")

            # Start network receiver loop in separate thread
            self.network_thread = threading.Thread(target=self._network_receiver, daemon=True)
            self.network_thread.start()

        except Exception as e:
            self.gui.show_error(f"Failed to join: {e}")
            self.gui.reset()

    def _network_receiver(self):
        """Network receive loop - runs in separate thread."""
        while self.running:
            try:
                # Block with timeout waiting for socket readability
                rlist, _, _ = select.select([self.network.sock], [], [], 0.1)
                if self.network.sock in rlist:
                    try:
                        data, addr = self.network.sock.recvfrom(4096)
                        if data:
                            self._handle_packet(addr, data)
                    except socket.error:
                        pass
            except Exception as e:
                if self.running:
                    print(f"Network receive error: {e}")

    def _handle_packet(self, addr, data):
        """Handle incoming packet from any peer."""
        # Protocol messages
        if data == b"JOIN":
            # A client wants to join (only host handles this)
            if self.gui.is_hosting:
                print(f"Peer {addr} wants to join")
                # Add to peers list
                self.network.add_peer(addr)
                # Send ACK back
                self.network.sendto(b"ACK", addr)
                self.gui.update_peer_count(len(self.network.peers))
            return

        elif data == b"ACK":
            # Host acknowledged our join
            print(f"Connection acknowledged by {addr}")
            return

        elif data == b"LEAVE":
            # Peer leaving
            if addr in self.network.peers:
                self.network.remove_peer(addr)
                self.gui.update_peer_count(len(self.network.peers))
            return

        # Audio data: host receives from client, client receives from host
        # Put audio in queue for playback thread (separate from network message queue)
        if self.audio_playback_queue:
            try:
                # Non-blocking, drop oldest if full (real-time voice)
                try:
                    self.audio_playback_queue.put((addr, data), block=False)
                except queue.Full:
                    try:
                        self.audio_playback_queue.get_nowait()
                        self.audio_playback_queue.put((addr, data), block=False)
                    except queue.Empty:
                        pass
            except Exception as e:
                print(f"Queue error: {e}")

        # Routing logic
        if self.gui.is_hosting:
            # Host: Broadcast to all other peers (exclude sender)
            self.network.broadcast(data, exclude_addr=addr)

    def mute(self, is_muted: bool):
        """Toggle mute."""
        self.audio.muted = is_muted

    def _stop_session(self):
        """Internal: Stop all audio/network, cleanup UPnP."""
        self.running = False
        self.audio.stop()
        if self.gui.is_hosting:
            try:
                from upnp import remove_port_mapping
                remove_port_mapping(self.network.port)
            except:
                pass
        self.network.stop()
        # Give threads time to exit
        time.sleep(0.1)
        self.running = True

    def quit(self):
        """Clean shutdown (app exit)."""
        print("Shutting down...")
        self._stop_session()
        self.gui.destroy()
        sys.exit(0)

    def stop_session(self):
        """Stop current hosting/joining session but keep GUI alive."""
        self._stop_session()
        self.gui.reset()

    def get_local_ip(self):
        """Get local IP address."""
        try:
            import socket
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"

def main():
    """Application entry point."""
    try:
        app = VoiceChatApp()
        app.gui.run()
    except KeyboardInterrupt:
        print("\nExiting...")
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

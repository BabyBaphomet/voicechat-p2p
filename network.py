#!/usr/bin/env python3
"""
NetworkHandler - Lightweight UDP socket wrapper.
No internal threading; caller manages receive loop.
"""

import socket
import select

class NetworkHandler:
    """UDP network handler without internal threading."""

    def __init__(self):
        self.sock = None
        self.port = None
        self.peers = {}  # addr -> peer_id mapping
        self.local_addr = None

    def start_listening(self, port=0):
        """Bind UDP socket."""
        self.port = port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        # Non-blocking for select
        self.sock.setblocking(False)

        try:
            self.sock.bind(("0.0.0.0", port))
            self.local_addr = self.sock.getsockname()
            self.port = self.local_addr[1]
        except OSError as e:
            raise Exception(f"Failed to bind port {port}: {e}")

    def sendto(self, data: bytes, addr):
        """Send data to specific address."""
        if self.sock:
            try:
                self.sock.sendto(data, addr)
            except Exception as e:
                print(f"Send error to {addr}: {e}")

    def broadcast(self, data: bytes, exclude_addr=None):
        """Send data to all connected peers except exclude_addr."""
        for peer_addr in list(self.peers.keys()):
            if peer_addr != exclude_addr:
                self.sendto(data, peer_addr)

    def add_peer(self, addr):
        """Add a peer to the known list."""
        if addr not in self.peers:
            peer_id = len(self.peers) + 1
            self.peers[addr] = peer_id
            print(f"Peer added: {addr} (ID: {peer_id})")

    def remove_peer(self, addr):
        """Remove a peer from the list."""
        if addr in self.peers:
            del self.peers[addr]
            print(f"Peer removed: {addr}")

    def stop(self):
        """Close socket."""
        if self.sock:
            try:
                self.sock.close()
            except:
                pass
        self.sock = None

    def get_local_addr(self):
        """Return local bound address tuple."""
        return self.local_addr

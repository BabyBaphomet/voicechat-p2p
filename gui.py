#!/usr/bin/env python3
"""
VoiceChat GUI - Enhanced Tkinter interface with copyable connection info.
"""

import tkinter as tk
from tkinter import ttk, messagebox

class VoiceChatGUI:
    """Enhanced GUI for voice chat application."""

    def __init__(self, app_controller):
        self.app = app_controller
        self.root = tk.Tk()
        self.root.title("VoiceChat P2P")
        self.root.geometry("500x450")
        self.root.resizable(False, False)

        # State
        self.is_hosting = False
        self.peer_count = 0
        self.muted = False
        self.host_ip = None
        self.host_port = None

        # Build UI
        self._build_ui()

        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        """Build all UI widgets."""
        pad = 10

        # Title
        title = tk.Label(self.root, text="🎤 VoiceChat P2P", font=("Arial", 18, "bold"))
        title.pack(pady=pad)

        # Mode selection
        mode_frame = tk.Frame(self.root)
        mode_frame.pack(pady=pad)

        self.host_btn = tk.Button(mode_frame, text="📢 Host", command=self._on_host_click, width=15, height=2, font=("Arial", 10, "bold"))
        self.host_btn.grid(row=0, column=0, padx=10)

        self.join_btn = tk.Button(mode_frame, text="🔗 Join", command=self._on_join_click, width=15, height=2, font=("Arial", 10, "bold"))
        self.join_btn.grid(row=0, column=1, padx=10)

        # Notebook for tabs (Host / Join)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=pad, pady=pad)

        # === HOST TAB ===
        self.host_tab = tk.Frame(self.notebook)
        self.notebook.add(self.host_tab, text="Host")
        self._build_host_tab()

        # === JOIN TAB ===
        self.join_tab = tk.Frame(self.notebook)
        self.notebook.add(self.join_tab, text="Join")
        self._build_join_tab()

        # === CONNECTION INFO TAB ===
        self.info_tab = tk.Frame(self.notebook)
        self.notebook.add(self.info_tab, text="Connection Info")
        self._build_info_tab()

        # Status frame (always visible at bottom)
        status_frame = tk.LabelFrame(self.root, text="Status", padx=pad, pady=pad)
        status_frame.pack(fill=tk.X, padx=pad, pady=pad)

        self.status_label = tk.Label(status_frame, text="Ready to host or join", fg="blue", font=("Arial", 10))
        self.status_label.pack(anchor=tk.W)

        self.peer_label = tk.Label(status_frame, text="Connected peers: 0", font=("Arial", 9))
        self.peer_label.pack(anchor=tk.W, pady=2)

        # Mute button (always accessible)
        self.mute_btn = tk.Button(self.root, text="🔊 Mute", command=self._on_mute_click, width=15, bg="lightgray")
        self.mute_btn.pack(pady=pad)
        self.mute_btn.config(state=tk.DISABLED)

    def _build_host_tab(self):
        """Build host mode controls."""
        pad = 10

        # Port configuration
        port_frame = tk.Frame(self.host_tab)
        port_frame.pack(anchor=tk.W, padx=pad, pady=5)

        tk.Label(port_frame, text="Port to host on:").pack(side=tk.LEFT)
        self.host_port_var = tk.StringVar(value="5000")
        self.host_port_entry = tk.Entry(port_frame, textvariable=self.host_port_var, width=10)
        self.host_port_entry.pack(side=tk.LEFT, padx=5)

        # UPnP option
        self.host_upnp_var = tk.BooleanVar(value=True)
        self.host_upnp_check = tk.Checkbutton(self.host_tab, text="Use UPnP (automatic port forwarding)", variable=self.host_upnp_var)
        self.host_upnp_check.pack(anchor=tk.W, padx=pad, pady=5)

        # Start hosting button
        self.host_start_btn = tk.Button(self.host_tab, text="🚀 Start Hosting", command=self._confirm_host_start, bg="lightgreen", font=("Arial", 11, "bold"), width=20)
        self.host_start_btn.pack(pady=pad*2)

        # Stop hosting button (shown when hosting)
        self.host_stop_btn = tk.Button(self.host_tab, text="⏹️ Stop Hosting", command=self._stop_hosting, bg="lightcoral", font=("Arial", 11, "bold"), width=20)
        self.host_stop_btn.pack(pady=pad*2)
        self.host_stop_btn.pack_forget()

        # Instructions
        instr = tk.Label(self.host_tab, text="After starting, your connection info will appear in the 'Connection Info' tab. Share that with friends!", wraplength=400, justify=tk.LEFT, fg="gray")
        instr.pack(anchor=tk.W, padx=pad, pady=10)

    def _build_join_tab(self):
        """Build join mode controls."""
        pad = 10

        # Host IP
        ip_frame = tk.Frame(self.join_tab)
        ip_frame.pack(anchor=tk.W, padx=pad, pady=5)

        tk.Label(ip_frame, text="Host IP Address:").pack(side=tk.LEFT)
        self.join_ip_var = tk.StringVar()
        self.join_ip_entry = tk.Entry(ip_frame, textvariable=self.join_ip_var, width=15)
        self.join_ip_entry.pack(side=tk.LEFT, padx=5)

        # Port
        port_frame = tk.Frame(self.join_tab)
        port_frame.pack(anchor=tk.W, padx=pad, pady=5)

        tk.Label(port_frame, text="Port:").pack(side=tk.LEFT)
        self.join_port_var = tk.StringVar(value="5000")
        self.join_port_entry = tk.Entry(port_frame, textvariable=self.join_port_var, width=10)
        self.join_port_entry.pack(side=tk.LEFT, padx=5)

        # Connect button
        self.join_start_btn = tk.Button(self.join_tab, text="🔗 Connect", command=self._confirm_join_start, bg="lightblue", font=("Arial", 11, "bold"), width=20)
        self.join_start_btn.pack(pady=pad*2)

        # Disconnect button (shown when connected)
        self.join_disconnect_btn = tk.Button(self.join_tab, text="❌ Disconnect", command=self._disconnect, bg="lightcoral", font=("Arial", 11, "bold"), width=20)
        self.join_disconnect_btn.pack(pady=pad*2)
        self.join_disconnect_btn.pack_forget()

        # Instructions
        instr = tk.Label(self.join_tab, text="Enter the host's IP address and port, then click Connect. You can get this info from the host's 'Connection Info' tab.", wraplength=400, justify=tk.LEFT, fg="gray")
        instr.pack(anchor=tk.W, padx=pad, pady=10)

    def _build_info_tab(self):
        """Build connection info display."""
        pad = 10

        # Host info section
        host_info_frame = tk.LabelFrame(self.info_tab, text="Your Connection Info (as Host)", padx=pad, pady=pad)
        host_info_frame.pack(fill=tk.X, padx=pad, pady=pad)

        tk.Label(host_info_frame, text="Share this with friends to let them join:", anchor=tk.W, justify=tk.LEFT).pack(anchor=tk.W)

        # IP display
        ip_frame = tk.Frame(host_info_frame)
        ip_frame.pack(fill=tk.X, pady=5)
        tk.Label(ip_frame, text="Your IP:").pack(side=tk.LEFT)
        self.host_ip_label = tk.Entry(ip_frame, width=30, state="readonly", font=("Consolas", 10))
        self.host_ip_label.pack(side=tk.LEFT, padx=5)
        tk.Button(ip_frame, text="📋", command=lambda: self._copy_to_clipboard(self.host_ip_label.get()), width=3).pack(side=tk.LEFT)

        # Port display
        port_frame = tk.Frame(host_info_frame)
        port_frame.pack(fill=tk.X, pady=5)
        tk.Label(port_frame, text="Port:").pack(side=tk.LEFT)
        self.host_port_label = tk.Entry(port_frame, width=10, state="readonly", font=("Consolas", 10))
        self.host_port_label.pack(side=tk.LEFT, padx=5)
        tk.Button(port_frame, text="📋", command=lambda: self._copy_to_clipboard(self.host_port_label.get()), width=3).pack(side=tk.LEFT)

        # Copy all button
        tk.Button(host_info_frame, text="📋 Copy All (IP:Port)", command=self._copy_connection_info, bg="lightblue").pack(pady=5)

        # Separator
        tk.Frame(self.info_tab, height=2, bg="gray").pack(fill=tk.X, padx=pad, pady=10)

        # How to join instructions
        join_help_frame = tk.LabelFrame(self.info_tab, text="How to Join", padx=pad, pady=pad)
        join_help_frame.pack(fill=tk.X, padx=pad, pady=pad)

        help_text = "1. As host, share your IP:Port from above\n2. Friends open this app and go to 'Join' tab\n3. They enter your IP and port\n4. Click 'Connect'"
        tk.Label(join_help_frame, text=help_text, justify=tk.LEFT, wraplength=400).pack(anchor=tk.W)

        # UPnP status
        upnp_frame = tk.LabelFrame(self.info_tab, text="NAT Status", padx=pad, pady=pad)
        upnp_frame.pack(fill=tk.X, padx=pad, pady=pad)

        self.upnp_status_label = tk.Label(upnp_frame, text="Not hosting yet", fg="gray")
        self.upnp_status_label.pack(anchor=tk.W)

        upnp_help = "UPnP automatically opens your router port. If it fails, you'll need to manually forward the port in your router settings."
        tk.Label(upnp_frame, text=upnp_help, justify=tk.LEFT, wraplength=400, fg="gray").pack(anchor=tk.W, pady=5)

    def _copy_to_clipboard(self, text):
        """Copy text to clipboard."""
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()

    def _copy_connection_info(self):
        """Copy IP:Port to clipboard."""
        ip = self.host_ip_label.get()
        port = self.host_port_label.get()
        if ip and port:
            self._copy_to_clipboard(f"{ip}:{port}")
            messagebox.showinfo("Copied!", f"Copied {ip}:{port} to clipboard!")

    def _on_host_click(self):
        """Switch to host tab."""
        self.notebook.select(self.host_tab)

    def _on_join_click(self):
        """Switch to join tab."""
        self.notebook.select(self.join_tab)

    def _confirm_host_start(self):
        """Validate and start hosting."""
        try:
            port = int(self.host_port_var.get())
            if port < 1 or port > 65535:
                raise ValueError("Port must be 1-65535")
        except ValueError:
            messagebox.showerror("Invalid Port", "Please enter a valid port number (1-65535)")
            return

        use_upnp = self.host_upnp_var.get()

        # UI updates
        self._set_status("Starting host...", "orange")
        self.host_start_btn.config(state=tk.DISABLED)
        self.root.update()

        # Start host
        self.is_hosting = True
        self.host_port = port
        self._enable_mute(True)
        self.host_btn.config(state=tk.DISABLED)
        self.join_btn.config(state=tk.DISABLED)

        # Show stop button
        self.host_start_btn.pack_forget()
        self.host_stop_btn.pack(pady=10)

        # Start
        self.app.host(port, use_upnp)

    def _confirm_join_start(self):
        """Validate and start joining."""
        host_ip = self.join_ip_var.get().strip()
        try:
            port = int(self.join_port_var.get())
            if port < 1 or port > 65535:
                raise ValueError("Port must be 1-65535")
            if not host_ip:
                raise ValueError("IP address required")
        except ValueError as e:
            messagebox.showerror("Invalid Input", str(e))
            return

        self._set_status("Connecting...", "orange")
        self.join_start_btn.config(state=tk.DISABLED)
        self.root.update()

        self.is_hosting = False
        self._enable_mute(True)

        self.host_btn.config(state=tk.DISABLED)
        self.join_btn.config(state=tk.DISABLED)

        # Show disconnect button
        self.join_start_btn.pack_forget()
        self.join_disconnect_btn.pack(pady=10)

        # Start join
        self.app.join(host_ip, port)

    def _stop_hosting(self):
        """Stop hosting session (keep GUI alive)."""
        self.app.stop_session()

    def _disconnect(self):
        """Disconnect from host (keep GUI alive)."""
        self.app.stop_session()

    def _on_mute_click(self):
        """Toggle mute."""
        self.muted = not self.muted
        self.app.mute(self.muted)
        if self.muted:
            self.mute_btn.config(text="🔇 Unmute", bg="red")
        else:
            self.mute_btn.config(text="🔊 Mute", bg="lightgray")

    def _set_status(self, text: str, color: str = "black"):
        """Update status label."""
        self.status_label.config(text=text, fg=color)

    def set_host_info(self, external_ip: str, port: int, upnp_success: bool = True):
        """Display host connection info."""
        self.host_ip = external_ip
        self.host_port = port

        # Update info tab
        self.host_ip_label.config(state="normal")
        self.host_ip_label.delete(0, tk.END)
        self.host_ip_label.insert(0, external_ip)
        self.host_ip_label.config(state="readonly")

        self.host_port_label.config(state="normal")
        self.host_port_label.delete(0, tk.END)
        self.host_port_label.insert(0, str(port))
        self.host_port_label.config(state="readonly")

        # UPnP status
        if upnp_success:
            self.upnp_status_label.config(text=f"✓ UPnP successful - port {port} open", fg="green")
        else:
            self.upnp_status_label.config(text=f"⚠ UPnP failed - manual port forward required (port {port})", fg="orange")

        # Switch to info tab
        self.notebook.select(self.info_tab)

    def update_peer_count(self, count: int):
        """Update peer connection count."""
        self.peer_count = count
        self.peer_label.config(text=f"Connected peers: {count}")

    def _enable_mute(self, enable: bool):
        """Enable/disable mute button."""
        state = tk.NORMAL if enable else tk.DISABLED
        self.mute_btn.config(state=state)

    def show_error(self, message: str):
        """Show error dialog."""
        messagebox.showerror("Error", message)
        self._set_status("Error - see details", "red")

    def show_info(self, message: str):
        """Show info dialog."""
        messagebox.showinfo("Info", message)

    def _reset_ui(self):
        """Reset UI to initial state."""
        self.host_btn.config(state=tk.NORMAL)
        self.join_btn.config(state=tk.NORMAL)
        self.host_start_btn.config(state=tk.NORMAL)
        self.join_start_btn.config(state=tk.NORMAL)

        self.host_start_btn.pack(pady=10)
        self.host_stop_btn.pack_forget()
        self.join_start_btn.pack(pady=10)
        self.join_disconnect_btn.pack_forget()

        self.is_hosting = False
        self.peer_count = 0
        self.update_peer_count(0)
        self._enable_mute(False)
        self._set_status("Ready to host or join", "blue")

        # Reset mute button
        self.muted = False
        self.mute_btn.config(text="🔊 Mute", bg="lightgray")

    def reset(self):
        """Public reset method."""
        self._reset_ui()

    def _on_close(self):
        """Handle window close."""
        self.app.quit()

    def run(self):
        """Start Tkinter main loop."""
        self.root.mainloop()

    def destroy(self):
        """Destroy GUI."""
        try:
            self.root.destroy()
        except:
            pass

# VoiceChat P2P

Lightweight peer-to-peer voice chat with UDP, UPnP port forwarding, and Opus audio codec.

## Features

- P2P architecture (host + clients, up to 5 participants)
- UDP-based streaming (<100ms latency)
- Automatic port forwarding via UPnP
- Manual port forward option if UPnP unavailable
- Opus codec (~64 kbps, Discord-quality audio)
- Minimal Tkinter GUI
- Resource optimized: low CPU, ~100MB RAM
- Cross-platform: Windows & Linux

## Dependencies

**Linux (Ubuntu/Debian)**:
```bash
sudo apt-get install libopus0 portaudio19-dev python3-dev
```

**Windows**: Pre-built wheels available for PyAudio.

## Installation

```bash
# Clone or extract the project
cd voice_chat

# Create virtual environment (recommended)
python3 -m venv venv

# Activate it
# Linux: source venv/bin/activate
# Windows: venv\Scripts\activate

# Install Python packages
pip install -r requirements.txt
```

## Quick Start (End Users)

**Download the pre-built executable** from the [Releases page](https://github.com/YOUR_USERNAME/voicechat-p2p/releases) (or from GitHub Actions artifacts) – no installation required!

- **Windows**: Download `VoiceChat.exe`, double-click to run
- **Linux**: Download `VoiceChat`, make executable (`chmod +x VoiceChat`), run

**Note**: The first run may take a few seconds as the executable unpacks itself.

---

## Development / Running from Source

If you want to run from source (contribute, modify, etc.):

```bash
# Clone the repo
cd voice_chat

# Create virtual environment
python3 -m venv venv

# Activate it
# Linux: source venv/bin/activate
# Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run
python main.py
```

### Host a Call

1. Go to **Host** tab
2. Enter port (default: 5000)
3. Check "Use UPnP" for automatic port forwarding (recommended)
4. Click **🚀 Start Hosting**
5. Go to **Connection Info** tab to see your IP and port
6. Click **📋 Copy All (IP:Port)** and share with friends

**If UPnP fails**: The app shows your local IP. You must manually forward the chosen port in your router settings to your local IP. Then share your external IP (from https://whatismyipaddress.com/) with friends.

### Join a Call

1. Go to **Join** tab
2. Enter the host's IP address and port (default: 5000)
3. Click **🔗 Connect**
4. You should see "Connected" status

### During a Call

- **Mute** button: Toggle microphone on/off (always accessible)
- **Stop Hosting** / **Disconnect**: End current session and return to main screen
- **Connection Info** tab: View/copy your connection details while hosting

### Features

- **Copyable IP:Port**: One-click copy for easy sharing
- **Connection Info tab**: Central place to see your hosting details
- **NAT Status**: Shows if UPnP succeeded or if manual port forward is needed
- **Plug-and-play**: Everything from within the app, no need to manually check external IP

## Troubleshooting

### No sound?
- Check microphone and speaker permissions
- Try lowering system audio buffer size (edit `audio.py` if needed)
- Use headphones to avoid echo

### Can't connect?
- Verify port is open (UPnP success or manual forward)
- Check firewall allows Python/this app
- Confirm host's external IP is correct

### High latency?
- Ensure good network connection
- Reduce number of participants
- Close bandwidth-heavy apps

## File Structure

```
voice_chat/
├── main.py         # App coordination, host/client logic
├── network.py      # UDP socket handling
├── audio.py        # Opus codec + PyAudio I/O
├── upnp.py         # UPnP port mapping
├── gui.py          # Tkinter interface
├── requirements.txt
└── README.md
```

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Host      │────▶│   Network    │────▶│   Client    │
│ (GUI + Audio)│    │   (UDP)      │    │(GUI + Audio)│
└─────────────┘     └──────────────┘     └─────────────┘
        │                    │
        │                    │
        ▼                    ▼
   Capture → Opus → Send  Recv → Opus → Playback
```

**Threads** (minimized):
- Main thread: Tkinter GUI
- Audio capture thread: microphone → Opus encode
- Audio playback thread: Opus decode → speakers
- Network thread: UDP receive loop (single thread for all peers)

## Performance

Target: <5% CPU, <100MB RAM on idle.
Tested on 5 participants with Discord-like audio quality.

## Limitations

- No encryption (assumes trusted peers)
- Host is single point of failure
- Simple audio mixing (broadcast model)
- No voice activity detection
- Clients must be able to receive from host (NAT traversal works one-way - host's UPnP opens inbound for clients, but client's firewall must allow outbound)

## Future Ideas

- Push-to-talk
- Per-user volume control
- Connection encryption (DTLS)
- Better NAT traversal (STUN)
- Audio level meters
- User names/identification

## Packaging (Standalone Executable)

Create a single executable that runs without installing Python or dependencies:

```bash
# Install PyInstaller
pip install pyinstaller

# Build for your current OS
python build.py

# Output will be in dist/VoiceChat (or VoiceChat.exe on Windows)
```

**Distribution:**
- Copy the `dist/VoiceChat` executable to other computers with the same OS (Windows → Windows, Linux → Linux)
- No installation required – just run it!
- The binary includes Python, all libraries, and audio codecs (~30-40 MB)

**Cross‑platform notes:**
- You must build on each target OS (cannot cross‑compile from Linux to Windows)
- On Windows, you may want to uncomment `--windowed` in `build.py` to hide the console
- For best compatibility, build on the oldest target OS version you plan to support

## License

MIT - Use freely.

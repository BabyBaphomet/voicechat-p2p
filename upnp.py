#!/usr/bin/env python3
"""
UPnP Port Mapping - Automatic port forwarding with manual fallback.
Uses miniupnpc library for NAT traversal.
"""

import socket
import time

# miniupnpc might not be installed, handle gracefully
try:
    import miniupnpc
    HAS_UPNP = True
except ImportError:
    HAS_UPNP = False

_mapped_ports = []  # Track mapped ports for cleanup

def add_port_mapping(port: int, protocol: str = "UDP", description: str = "VoiceChat P2P"):
    """
    Create UPnP port mapping. Returns external IP if successful, raises otherwise.

    Args:
        port: Internal port to map
        protocol: 'UDP' or 'TCP'
        description: Description for router

    Returns:
        External IP address as string

    Raises:
        Exception if UPnP unavailable or mapping failed
    """
    if not HAS_UPNP:
        raise Exception("miniupnpc library not installed")

    upnp = miniupnpc.UPnP()
    upnp.discoverdelay = 200  # ms
    upnp.discover()
    upnp.selectigd()

    # Get external IP
    external_ip = upnp.externalipaddress()
    if not external_ip or external_ip == "0.0.0.0":
        raise Exception("Failed to get external IP from UPnP")

    # Map port – miniupnpc API varies by version.
    # Newer: addportmapping(external_port, protocol, internal_port, description, lease_seconds, remote_host)
    # Older: addportmapping(external_port, protocol, internal_port, description, lease_seconds)
    lease_seconds = 0  # 0 = infinite lease? or maybe '0' string. Use '' for default?
    remote_host = ''  # Empty for all interfaces

    # Try 6-arg first
    try:
        port_mapped = upnp.addportmapping(
            port, protocol, port, description, lease_seconds, remote_host
        )
    except TypeError as e:
        # Might be old version that doesn't accept 6th argument – try 5-arg
        try:
            port_mapped = upnp.addportmapping(
                port, protocol, port, description, lease_seconds
            )
        except TypeError:
            # Some versions might only take 4? Unlikely. Re-raise original error for debugging
            raise Exception(f"UPnP addportmapping signature mismatch. Tried 6 and 5 args.") from e

    if not port_mapped:
        raise Exception(f"UPnP failed to map port {port}")

    # Track for cleanup
    _mapped_ports.append((port, protocol))

    print(f"UPnP: Mapped {protocol} port {port} -> {external_ip}:{port}")
    return external_ip

def remove_port_mapping(port: int, protocol: str = "UDP"):
    """Remove UPnP port mapping."""
    if not HAS_UPNP:
        return

    try:
        upnp = miniupnpc.UPnP()
        upnp.discoverdelay = 200
        upnp.discover()
        upnp.selectigd()
        # Try 3 args first (newer), fall back to 2 (older)
        try:
            upnp.deleteportmapping(port, protocol, '')
        except TypeError:
            upnp.deleteportmapping(port, protocol)
        print(f"UPnP: Removed mapping for {protocol} port {port}")
    except Exception as e:
        print(f"UPnP cleanup error: {e}")

def cleanup_all():
    """Remove all UPnP mappings created by this app."""
    for port, protocol in _mapped_ports:
        remove_port_mapping(port, protocol)
    _mapped_ports.clear()

def get_local_ip():
    """Get local LAN IP address."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # Doesn't actually connect, just triggers route lookup
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def get_external_ip_manual():
    """
    Suggest user get external IP via web service.
    Returns instructions string.
    """
    return (f"Your local IP is: {get_local_ip()}\n"
            f"To find your external IP, visit:\n"
            f"  - https://www.whatismyipaddress.com/\n"
            f"  - or search 'what is my ip' on Google\n"
            f"Then share that IP with friends and have them connect to that address and Your Port.")


if __name__ == "__main__":
    print("UPnP Test:")
    if HAS_UPNP:
        try:
            ext_ip = add_port_mapping(5000, "UDP")
            print(f"External IP: {ext_ip}")
            remove_port_mapping(5000, "UDP")
        except Exception as e:
            print(f"Error: {e}")
    else:
        print("miniupnpc not installed. Install with: pip install miniupnpc")

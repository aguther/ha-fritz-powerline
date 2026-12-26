"""Minimal Linux HomePlug AV transport. All calls run in a worker thread."""
from pathlib import Path
import socket
import time

ETH = 0x88E1
VERSION = 0xA000
RESET = 0xA01C
OUI = bytes.fromhex("00b052")


def interfaces():
    result = []
    for _, name in socket.if_nameindex():
        try:
            if (Path("/sys/class/net") / name / "type").read_text().strip() == "1":
                result.append(name)
        except OSError:
            continue
    return sorted(result, key=lambda n: (not n.startswith(("eth", "en", "end")), n))


def target(mac):
    addr = bytes.fromhex(mac.replace(":", "").replace("-", ""))
    if len(addr) != 6 or addr[0] & 1 or not any(addr) or addr == bytes.fromhex("00b052000001"):
        raise ValueError("Invalid unicast MAC")
    return addr


def header(cmd):
    return b"\x00" + cmd.to_bytes(2, "little") + OUI


def exchange(interface, mac, cmd):
    dest = target(mac)
    with socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.htons(ETH)) as sock:
        sock.bind((interface, ETH))
        src = sock.getsockname()[4]
        if len(src) != 6 or src == dest:
            raise OSError("Invalid Ethernet interface")
        proto = ETH.to_bytes(2, "big")
        expected = src + dest + proto + header(cmd + 1)
        sock.send((dest + src + proto + header(cmd)).ljust(60, b"\x00"))
        deadline = time.monotonic() + 2
        while (remaining := deadline - time.monotonic()) > 0:
            sock.settimeout(remaining)
            try:
                frame = sock.recv(2048)
            except socket.timeout:
                break
            if len(frame) >= 21 and frame.startswith(expected):
                return frame[20:]
    return None


def firmware(interface, mac):
    data = exchange(interface, mac, VERSION)
    if not data or data[0] or len(data) < 3 or not 0 < data[2] <= len(data) - 3:
        return None
    return data[3:3 + data[2]].rstrip(b"\x00").decode("ascii", "replace") or None


def reboot(interface, mac):
    if not firmware(interface, mac):
        raise OSError("Keine Management-Antwort. Kein Neustart gesendet.")
    reply = exchange(interface, mac, RESET)
    if reply is None:
        raise OSError("Neustart gesendet, Bestätigung fehlt. Verbindung prüfen.")
    if reply[0]:
        raise OSError(f"Neustart abgelehnt (Status {reply[0]}).")

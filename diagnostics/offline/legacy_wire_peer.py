#!/usr/bin/env python3
# Exact independent peer mDNS/RTSP test, reused from test_receiver_isolated_startup.sh.
import re
import socket
import struct
import time

GROUP = "224.0.0.251"
PEER = "192.0.2.2"
SERVER = "192.0.2.1"
SERVICE = "_raop._tcp.local"
INSTANCE = re.compile(r"^[0-9a-f]{12}@frank-lab\._raop\._tcp\.local$", re.I)

def dns_name(buf, pos):
    labels, end, seen = [], None, set()
    while True:
        if pos >= len(buf) or pos in seen:
            raise ValueError("invalid DNS name")
        seen.add(pos)
        n = buf[pos]
        if n & 0xc0 == 0xc0:
            if pos + 1 >= len(buf):
                raise ValueError("truncated pointer")
            if end is None:
                end = pos + 2
            pos = ((n & 63) << 8) | buf[pos + 1]
            continue
        pos += 1
        if n == 0:
            return ".".join(labels).lower(), end if end is not None else pos
        if n > 63 or pos + n > len(buf):
            raise ValueError("invalid label")
        labels.append(buf[pos:pos+n].decode("ascii"))
        pos += n

def encode_name(name):
    return b"".join(bytes([len(label)]) + label.encode("ascii")
                    for label in name.split(".")) + b"\0"

def query(sock, name, kind):
    packet = struct.pack("!6H", 0, 0, 1, 0, 0, 0)
    packet += encode_name(name) + struct.pack("!HH", kind, 1)
    sock.sendto(packet, (GROUP, 5353))

def records(buf):
    ident, flags, qd, an, ns, ar = struct.unpack_from("!6H", buf)
    if ident or not flags & 0x8000 or flags & 0x000f:
        return
    pos = 12
    for _ in range(qd):
        _, pos = dns_name(buf, pos)
        pos += 4
    for _ in range(an + ns + ar):
        name, pos = dns_name(buf, pos)
        kind, cls, ttl, size = struct.unpack_from("!HHIH", buf, pos)
        pos += 10
        end = pos + size
        if end > len(buf):
            raise ValueError("truncated RR")
        if cls & 0x7fff == 1 and ttl > 0:
            if kind == 12:
                value, consumed = dns_name(buf, pos)
                if consumed != end:
                    raise ValueError("invalid PTR")
                yield name, kind, value
            elif kind == 33 and size >= 7:
                _, _, port = struct.unpack_from("!HHH", buf, pos)
                host, consumed = dns_name(buf, pos + 6)
                if consumed != end:
                    raise ValueError("invalid SRV")
                yield name, kind, (host, port)
            elif kind == 16:
                values = []
                i = pos
                while i < end:
                    n = buf[i]
                    i += 1
                    if i + n > end:
                        raise ValueError("truncated TXT")
                    values.append(buf[i:i+n].decode("ascii"))
                    i += n
                yield name, kind, values
            elif kind == 1 and size == 4:
                yield name, kind, socket.inet_ntoa(buf[pos:end])
        pos = end

# Exercise parser against a compressed name before reading network packets.
assert dns_name(b"\x03foo\x05local\0\xc0\x00", 11) == ("foo.local", 13)
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
    sock.bind(("", 5353))
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP,
                    socket.inet_aton(GROUP) + socket.inet_aton(PEER))
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_IF, socket.inet_aton(PEER))
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 255)
    sock.settimeout(0.4)
    found = {}
    instance = host = None
    deadline = time.monotonic() + 25
    next_query = 0
    while time.monotonic() < deadline:
        now = time.monotonic()
        if now >= next_query:
            query(sock, SERVICE, 12)
            if instance:
                query(sock, instance, 33)
                query(sock, instance, 16)
            if host:
                query(sock, host, 1)
            next_query = now + 1
        try:
            packet, source = sock.recvfrom(65535)
        except socket.timeout:
            continue
        if source != (SERVER, 5353):
            continue
        for name, kind, value in records(packet):
            found[name, kind] = value
            if name == SERVICE and kind == 12 and INSTANCE.fullmatch(value):
                instance = value
        if instance and (instance, 33) in found:
            host, port = found[instance, 33]
            if (instance, 16) in found and (host, 1) in found:
                break
    assert instance and INSTANCE.fullmatch(instance), found
    assert host == "shairport-192-0-2-1-5000.local", found
    assert port == 5000 and found[host, 1] == SERVER, found
    txt = set(found[instance, 16])
    assert {"ch=2", "ss=16", "sr=44100", "txtvers=1"} <= txt, txt
    print("PTR", instance)
    print("SRV", host, port)
    print("A", found[host, 1])
    print("TXT", " ".join(sorted(txt)))
    print("PASS: independent IPv4 multicast DNS resolution from peer")

# The target address and port below are taken from the received SRV/A records.
with socket.create_connection((found[host, 1], port), timeout=5,
                              source_address=(PEER, 0)) as conn:
    conn.settimeout(5)
    assert conn.getsockname()[0] == PEER
    conn.sendall(b"OPTIONS * RTSP/1.0\r\nCSeq: 1\r\n\r\n")
    response = b""
    while b"\r\n\r\n" not in response:
        chunk = conn.recv(4096)
        if not chunk or len(response) + len(chunk) > 65536:
            raise RuntimeError("invalid RTSP response")
        response += chunk
    header = response.split(b"\r\n\r\n", 1)[0].decode("ascii")
    lines = header.split("\r\n")
    fields = dict((k.lower(), v.strip()) for k, v in
                  (line.split(":", 1) for line in lines[1:]))
    assert lines[0] == "RTSP/1.0 200 OK" and fields["cseq"] == "1", header
    assert {"ANNOUNCE", "SETUP", "RECORD"} <= set(
        method.strip() for method in fields["public"].split(","))
    print(header)
    print("PASS: peer RTSP OPTIONS to discovered receiver")

# Separate laboratory acknowledgement only after real discovery and RTSP.
with socket.create_connection((SERVER, 15001), timeout=5, source_address=(PEER, 0)) as ack:
    ack.sendall(b"FRANK_WIRE_PEER_PASS\n")
    ack.shutdown(socket.SHUT_WR)
print("PASS: external peer completed legacy wire probe")

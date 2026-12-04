#!/usr/bin/env python3
"""Independent host OpenSSL reference for no-NIC legacy guest control."""
import ast
import base64
import hashlib
import os
from pathlib import Path
import re
import socket
import subprocess
import sys

SOURCE = Path("/tmp/frank-shairport-integrated/common.c")
PUBLIC = Path("/tmp/frank-legacy-rsa-public.pem")
LAB = Path("/tmp/frank-armv6-initramfs/lab")

def openssl(args, data):
    return subprocess.run(["openssl", *args], input=data, check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10).stdout

def prepare():
    commit = subprocess.check_output(["git", "-C", str(SOURCE.parent), "rev-parse", "HEAD"], text=True).strip()
    assert commit == "7ce90d89529dd760488f20592a7cbff626672f6c"
    match = re.search(r'static char super_secret_key\[\]\s*=\s*((?:"(?:\\.|[^"\\])*"\s*)+);', SOURCE.read_text())
    assert match is not None
    pem = "".join(ast.literal_eval(p) for p in re.findall(r'"(?:\\.|[^"\\])*"', match.group(1))).rstrip("\0")
    assert pem.startswith("-----BEGIN RSA PRIVATE KEY-----\n") and pem.endswith("-----END RSA PRIVATE KEY-----")
    PUBLIC.write_bytes(openssl(["pkey", "-pubout"], pem.encode("ascii") + b"\n"))
    del pem
    der = openssl(["pkey", "-pubin", "-in", str(PUBLIC), "-outform", "DER"], b"")
    print("PUBLIC_KEY_SHA256=" + hashlib.sha256(der).hexdigest())
    LAB.joinpath("rsa-challenge").write_bytes(base64.b64encode(os.urandom(16)).rstrip(b"="))
    for n, name in [(16, "rsa-valid.sdp"), (15, "rsa-invalid.sdp")]:
        wrapped = openssl(["pkeyutl", "-encrypt", "-pubin", "-inkey", str(PUBLIC),
                           "-pkeyopt", "rsa_padding_mode:oaep", "-pkeyopt", "rsa_oaep_md:sha1",
                           "-pkeyopt", "rsa_mgf1_md:sha1"], os.urandom(n))
        assert len(wrapped) == 256
        LAB.joinpath(name).write_bytes(b"a=aesiv:" + base64.b64encode(os.urandom(16)) +
                                      b"\r\na=rsaaeskey:" + base64.b64encode(wrapped) + b"\r\n")

def verify(console):
    log = Path(console).read_text(errors="replace")
    prefixes = set(re.findall(r"^=;dummy0;IPv4;([0-9A-Fa-f]{12})\\064Frank-Lab;_raop\._tcp;local;[^;]+;192\.0\.2\.1;5000;", log, re.M))
    assert len(prefixes) == 1, prefixes
    responses = re.findall(r"^LEGACY_RSA_RESPONSE=([A-Za-z0-9+/=]+)$", log, re.M)
    assert len(responses) == 1
    sig = base64.b64decode(responses[0] + "=" * (-len(responses[0]) % 4), validate=True)
    assert len(sig) == 256
    challenge = base64.b64decode(LAB.joinpath("rsa-challenge").read_bytes() + b"==", validate=True)
    recovered = openssl(["pkeyutl", "-verifyrecover", "-pubin", "-inkey", str(PUBLIC),
                         "-pkeyopt", "rsa_padding_mode:pkcs1"], sig)
    expected = challenge + socket.inet_aton("192.0.2.1") + bytes.fromhex(next(iter(prefixes))) + bytes(6)
    assert len(expected) == 32 and recovered == expected, "legacy RSA challenge payload mismatch"
    assert not re.search(r"PSA RSA (sign|decrypt) error|Error .* reading the private key", log)
    print("PASS: independent OpenSSL legacy RSA challenge exact 32-byte payload")

if __name__ == "__main__":
    if sys.argv[1:] == ["prepare"]:
        prepare()
    elif len(sys.argv) == 3 and sys.argv[1] == "verify":
        verify(sys.argv[2])
    else:
        raise SystemExit("prepare | verify CONSOLE")

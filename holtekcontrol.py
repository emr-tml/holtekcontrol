"""04d9:a09f control. Protocol: github.com/salahmak/holtek-a09f-config"""
import itertools, os, sys, time
import usb.core

MODES = {"static": (1, 255, 0), "breathe": (2, 3, 0), "rainbow": (3, 3, 255), "yoyo": (9, 255, 16)}
HZ = {"1000": 1, "500": 2, "250": 4, "125": 8}
DPI = bytes.fromhex(  # sensor codes for 100..12000 DPI, step 100
    "00020304050607090a0b0c0d0e1011121314161718191a1b1d1e1f20212325262728292a2c2d2e2f"
    "30323334353638393a3b3c3e3f40414244454647484a4b4c4d4e5051525354565758595a5c5d5e5f"
    "60626364656668696a6b6c6e6f70717274757677787a7b7c7d7e8081828384868788898a8c8d8e8f"
)
ADD = (37, -10, -28, 118, 71, 84, -26, 118)
HEX = b"0123456789ABCDEF"
CACHE = os.path.expanduser("~/.a09f-key")
USAGE = """./script.py static|breathe|rainbow|yoyo [RRGGBB]
./script.py RRGGBB
./script.py hz 1000|500|250|125
./script.py DPI1 DPI2 DPI3 DPI4   (100-12000, step 100)"""

def packet(*d):
    d = list(d) + [0] * (7 - len(d))
    return bytes(d + [(255 - sum(d)) & 255])

def send(dev, p, k):
    q = (p[5], p[4] ^ k[0], p[7] ^ k[1], p[6] ^ k[2], p[1] ^ k[3], p[0] ^ k[4], p[3] ^ k[5], p[2])
    data = bytes(((q[i] << 3 | q[(i + 1) % 8] >> 5) + ADD[i]) & 255 for i in range(8))
    dev.ctrl_transfer(0x21, 9, 0x300, 2, data)
    time.sleep(0.02)

def receive(dev):
    data = dev.ctrl_transfer(0xA1, 1, 0x300, 2, 8)
    x = int.from_bytes(bytes((b - a) & 255 for b, a in zip(data, ADD)), "big")
    return ((x >> 3 | x << 61) & (2**64 - 1)).to_bytes(8, "big")

def find_key(dev):
    if not os.path.exists(CACHE):
        print("Searching key, please wait...", flush=True)
    q = receive(dev)
    keys = [q[1:7]] + [bytes((*q[1:4], a, q[5], b)) for a, b in itertools.product(HEX, HEX)]
    keys.insert(0, b"452AEA")  # fixed key of the official LUOM G10 software
    if os.path.exists(CACHE):
        keys.insert(0, open(CACHE, "rb").read())
    send(dev, packet(0, 0xAA, 0xDD, 0x3B, 0x62), b"452AEA")  # G10 hello
    for k in keys:
        if len(k) == 6 and all(c in HEX for c in k):
            send(dev, packet(0x83), k)
            if receive(dev)[5] ^ k[4] == 0x83:
                open(CACHE, "wb").write(k)
                return k
    sys.exit("Key not found. Replug the mouse.")

def parse(a):
    try:
        if a[0] == "hz" and len(a) == 2:
            return [packet(1, HZ[a[1]])]
        if len(a) == 4:
            dpi = [int(x) for x in a]
            if any(d % 100 or not 100 <= d <= 12000 for d in dpi):
                raise ValueError
            block = bytes(DPI[d // 100 - 1] for d in dpi) + b"\x80" * 4  # slots 5-8 off
            return [packet(11, 1), packet(17, 4, 8), block.ljust(32, b"\0")]
        mode = a.pop(0) if a[0] in MODES else "static"
        color = a.pop(0) if a else None
        if a or (color and len(color) != 6):
            raise ValueError
        colors = [packet(12, *bytes.fromhex(color))] if color else []
        return colors + [packet(13, *MODES[mode])]
    except (IndexError, KeyError, ValueError):
        sys.exit(USAGE)

def main():
    packets = parse([x.lower() for x in sys.argv[1:]])
    dev = usb.core.find(idVendor=0x04D9, idProduct=0xA09F)
    if dev is None:
        sys.exit("Mouse not found.")
    try:
        if dev.is_kernel_driver_active(2):
            dev.detach_kernel_driver(2)
        key = find_key(dev)
        for p in packets:
            if len(p) == 8:
                send(dev, p, key)
            else:  # DPI table goes to the OUT endpoint, unencrypted
                out = next(e for e in dev.get_active_configuration()[(2, 0)] if not e.bEndpointAddress & 0x80)
                dev.write(out, p)
        print("Done.")
    except usb.core.USBError as e:
        sys.exit(f"USB error: {e}")


if __name__ == "__main__":
    main()
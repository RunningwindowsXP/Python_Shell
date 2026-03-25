import socket
import sys
import threading
from time import sleep

HOST = "10.72.99.20"
PORT = 12345

def recv_loop(s):
    while True:
        data = s.recv(4096)
        if not data:
            break
        sys.stdout.buffer.write(data)
        sys.stdout.buffer.flush()

def main():
    with socket.create_connection((HOST, PORT)) as s:
        t = threading.Thread(target=recv_loop, args=(s,), daemon=True)
        t.start()
        for line in sys.stdin:
            s.sendall(line.encode("utf-8", errors="replace"))

if __name__ == "__main__":
    main()
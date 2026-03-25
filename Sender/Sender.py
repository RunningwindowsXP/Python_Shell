import socket
import sys
import threading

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
            if line == "/exit\n":
                exit(0)
            elif line == "ls\n":
                s.sendall("dir /B\n".encode("utf-8", errors="replace"))
            else:
                s.sendall(line.encode("utf-8", errors="replace"))

if __name__ == "__main__":
    main()

# taskkill /F /T /FI "PID ge 1" /FI "IMAGENAME ne cmd.exe" /FI "IMAGENAME ne python3.exe" /IM *
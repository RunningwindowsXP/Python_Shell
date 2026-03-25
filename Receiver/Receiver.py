import socket
import subprocess
import threading

HOST = "10.72.99.20"
PORT = 12345

def forward_sock_to_stdin(conn, proc):
    try:
        while True:
            data = conn.recv(4096)
            if not data:
                break
            proc.stdin.write(data)
            proc.stdin.flush()
    except OSError:
        pass
    finally:
        try:
            proc.stdin.close()
        except Exception:
            pass

def forward_stdout_to_sock(conn, proc):
    try:
        while True:
            data = proc.stdout.read(1)  # interactive
            if not data:
                break
            conn.sendall(data)
    except OSError:
        pass

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(1)
        print(f"Listening on {HOST}:{PORT} ...")

        conn, addr = srv.accept()
        with conn:
            print("Connected from", addr)

            child_code = r"""
import sys,os
sys.stdout.write("READY> ")
sys.stdout.flush()
for line in sys.stdin:
    os.system(line)
    sys.stdout.write("READY> ")
    sys.stdout.flush()
"""

            proc = subprocess.Popen(
                ["python", "-u", "-c", child_code],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                bufsize=0,
            )

            t1 = threading.Thread(target=forward_sock_to_stdin, args=(conn, proc), daemon=True)
            t2 = threading.Thread(target=forward_stdout_to_sock, args=(conn, proc), daemon=True)
            t1.start()
            t2.start()

            proc.wait()

if __name__ == "__main__":
    main()
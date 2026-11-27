import socket
import threading
from queue import Queue

# Lock to prevent overlapping console output across threads
print_lock = threading.Lock()
queue = Queue()


def scan_port(target_ip: str, port: int) -> None:
    """Attempt a TCP connection to check if a specific port is open."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1.0)
        result = sock.connect_ex((target_ip, port))
        if result == 0:
            with print_lock:
                print(f"[+] Port {port} is OPEN")
        sock.close()
    except socket.error:
        pass


def worker(target_ip: str) -> None:
    """Pull port numbers from the queue and scan them."""
    while not queue.empty():
        port = queue.get()
        scan_port(target_ip, port)
        queue.task_done()


def run_scanner(target_ip: str, start_port: int, end_port: int, threads: int = 50) -> None:
    """Initialize thread pool and scan the given port range."""
    print(f"Starting high-speed TCP scan on {target_ip} (Ports {start_port}-{end_port})...\n")

    for port in range(start_port, end_port + 1):
        queue.put(port)

    for _ in range(threads):
        t = threading.Thread(target=worker, args=(target_ip,))
        t.daemon = True
        t.start()

    queue.join()
    print("\nScan completed successfully.")


if __name__ == "__main__":
    # Target localhost for safe testing
    TARGET = "127.0.0.1"
    run_scanner(TARGET, 1, 1024)

import time
import os

def tail_log_file(file_path):
    try:
        with open(file_path, "r") as f:
            f.seek(0, os.SEEK_SET)
            print("[*] Started Monitoring Auth Log File")

            while True:
                line = f.readline()
                if not line:
                    time.sleep(0.1)
                    continue
                yield line.strip()
    except FileNotFoundError:
        print(f"[-] Error: File not found at {file_path}")
    except Exception as e:
        print(f"[-] An error occurred inside the streamer: {e}")
                
if __name__ == "__main__":
    LOG_FILE = "mock_auth.log"
    try:
        for line in tail_log_file(LOG_FILE):
            print(line)
    except KeyboardInterrupt:
        print("\n[*] Stopped Monitoring Auth Log File. Exiting cleanly.")
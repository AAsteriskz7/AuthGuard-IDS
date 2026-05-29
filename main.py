import time
import os
import re #used for string comparision and regex

def tail_log_file(file_path):
    try:
        with open(file_path, "r") as f:
            f.seek(0, os.SEEK_SET)
            print("[*] Started Monitoring auth.log")

            while True:
                line = f.readline()
                if not line:
                    time.sleep(0.1)
                    continue
                yield line.strip()
    except FileNotFoundError:
        print(f"[-] Error: File not found at {file_path}")
    except KeyboardInterrupt:
        print("\n[*] Stopped Monitoring auth.log. Exiting cleanly.")
    except Exception as e:
        print(f"[-] An error occurred inside the streamer: {e}")

def extract_ip_address(line):
    ip_pattern = r"from ([0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)"
    match = re.search(ip_pattern, line)
    if match:
        return match.group(1)
    return None

if __name__ == "__main__":
    LOG_FILE = "mock_auth.log"
    THRESHOLD = 5
    failed_login_attempts = {} # key:value -> {'ip_address' : count}

    try:
        for line in tail_log_file(LOG_FILE):
            ip = extract_ip_address(line)

            if ip:
                if ip in failed_login_attempts:
                    failed_login_attempts[ip] += 1 #Increment the count of failed attempts
                else:
                    failed_login_attempts[ip] = 1 #first failed attempt
                    
                if failed_login_attempts[ip] >= THRESHOLD:
                    print(f"[!] CRITICAL: BRUTE FORCE THRESHOLD EXCEEDED [!]")
                    print(f"[!] Offender IP : {ip}")
                    print(f"[!] Count       : {failed_login_attempts[ip]} failures")
    
    
    except KeyboardInterrupt:
        print("\n[*] Stopped Monitoring auth.log. Exiting cleanly.")
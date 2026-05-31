import time
import os
import re #used for string comparision and regex
import datetime
import requests
import subprocess

def tail_log_file(file_path):
    try:
        with open(file_path, "r") as f:
            f.seek(0, os.SEEK_END)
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

def get_ip_location(ip):
    if ip.startswith("192.168.") or ip.startswith("10.") or ip.startswith("172."):
        return "Local Network"
    else:
        try:
            response = requests.get(f"http://ip-api.com/json/{ip}", timeout=3)
            data = response.json()

            if data.get("status") == "success":
                return f"{data['city']}, {data['country']}"
            else:
                return "Unknown"
        except Exception as e:
            print(f"[-] Error: {e}")
            return "Unknown"

def ban_ip(ip, dry_run=True):
    firewall_command = ["sudo", "iptables", "-A", "INPUT", "-s", ip, "-j", "DROP"]
    
    if dry_run:
        print(F"Dry Run Enabled. Would execute: {' '.join(firewall_command)}")
    else:
        try:
            subprocess.run(firewall_command, check=True, capture_output=True)
            print(f"[+] IP {ip} has been successfully blocked.")
        except subprocess.CalledProcessError as e:
            print(f"[-] Failed to ban IP {ip}: {e.stderr.decode().strip()}")
            
if __name__ == "__main__":
    LOG_FILE = "mock_auth.log"
    THRESHOLD = 5
    TIME_WINDOW_MINUTES =  5
    DRY_RUN = True
    failed_login_attempts = {} # key:value -> {'ip_address' : count}

    try:
        for line in tail_log_file(LOG_FILE):
            ip = extract_ip_address(line)

            if ip:
                current_time = datetime.datetime.now()

                if ip not in failed_login_attempts:
                    failed_login_attempts[ip] = []

                failed_login_attempts[ip].append(current_time)

                limit = current_time - datetime.timedelta(minutes=TIME_WINDOW_MINUTES)

                valid_attempts = []

                for timestamp in failed_login_attempts[ip]:
                    if timestamp > limit:
                        valid_attempts.append(timestamp)
                        
                failed_login_attempts[ip] = valid_attempts

                if len(failed_login_attempts[ip]) >= THRESHOLD:

                    location = get_ip_location(ip)
                    print(f"[!] CRITICAL: BRUTE FORCE THRESHOLD EXCEEDED [!]")
                    print(f"[!] Offender IP : {ip}")
                    print(f"[!] Count       : {len(failed_login_attempts[ip])} failures")
                    print(f"[!] Location    : {location}")
                    print(f"[!] Time Window : {TIME_WINDOW_MINUTES} minutes")

                    ban_ip(ip, dry_run=DRY_RUN)
                    failed_login_attempts[ip] = []
    
    
    except KeyboardInterrupt:
        print("\n[*] Stopped Monitoring auth.log. Exiting cleanly.")
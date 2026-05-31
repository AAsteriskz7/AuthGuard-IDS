import time
import random
import os
from datetime import datetime

LOG_FILE = "mock_auth.log"

# A mix of local network IPs and worldwide public IPs
WORLDWIDE_IPS = [
    # Local network
    "192.168.1.50", "10.0.0.99", "172.16.0.5",
    # Public IPs (Google, Cloudflare, random global IPs, etc.)
    "8.8.8.8",        # US (Google)
    "1.1.1.1",        # AU/US (Cloudflare)
    "185.15.59.224",  # UK
    "210.14.15.1",    # China
    "41.210.11.22",   # Africa / Kenya
    "177.43.10.11",   # Brazil
    "139.130.4.5",    # Australia
    "82.102.20.1",    # UAE
    "94.23.253.100",  # France
    "180.76.15.134"   # China (Baidu)
]

USERS = ["root", "admin", "test", "deployer", "guest", "ubuntu", "user1"]

def generate_log_line():
    current_time = datetime.now().strftime("%b %d %H:%M:%S")
    ip = random.choice(WORLDWIDE_IPS)
    user = random.choice(USERS)
    pid = random.randint(20000, 30000)
    port = random.randint(30000, 65000)
    
    # Randomly choose between a failed password, invalid user, or success
    event_type = random.choices(
        ["failed_password", "invalid_user", "accepted"],
        weights=[0.6, 0.3, 0.1]
    )[0]
    
    if event_type == "failed_password":
        return f"{current_time} ubuntu-server sshd[{pid}]: Failed password for {user} from {ip} port {port} ssh2\n"
    elif event_type == "invalid_user":
        return f"{current_time} ubuntu-server sshd[{pid}]: Invalid user {user} from {ip} port {port} ssh2\n"
    else:
        return f"{current_time} ubuntu-server sshd[{pid}]: Accepted password for {user} from {ip} port {port} ssh2\n"

def main():
    print(f"[*] Starting to generate streaming mock logs to {LOG_FILE}...")
    try:
        while True:
            # Generate a burst of attempts occasionally to trigger the threshold (e.g., > 5 attempts quickly)
            if random.random() < 0.2:
                # Burst from a single IP
                burst_ip = random.choice(WORLDWIDE_IPS)
                burst_user = random.choice(USERS)
                print(f"[*] Simulating brute force burst from {burst_ip}...")
                with open(LOG_FILE, "a") as f:
                    for _ in range(random.randint(6, 10)): # Guarantee we hit the THRESHOLD of 5
                        current_time = datetime.now().strftime("%b %d %H:%M:%S")
                        pid = random.randint(20000, 30000)
                        port = random.randint(30000, 65000)
                        log_line = f"{current_time} ubuntu-server sshd[{pid}]: Failed password for {burst_user} from {burst_ip} port {port} ssh2\n"
                        f.write(log_line)
                        f.flush()
                        time.sleep(0.1)
            else:
                # Normal single event
                log_line = generate_log_line()
                with open(LOG_FILE, "a") as f:
                    f.write(log_line)
                    f.flush()
            
            # Wait a bit before next log entry
            time.sleep(random.uniform(0.5, 2.5))
            
    except KeyboardInterrupt:
        print("\n[*] Stopped generating mock logs.")

if __name__ == '__main__':
    main()

import serial
import requests
import json
import time
from datetime import datetime

# Configuration
SERIAL_PORT = 'COM3'  # Change to your actual port
BAUD_RATE = 9600
SERVER_URL = 'http://127.0.0.1:5000/update_slot_status'

def update_slot_status(data, retries=3):
    """Send data to the Flask server with retry logic."""
    for attempt in range(retries):
        try:
            response = requests.post(SERVER_URL, json=data)
            if response.status_code == 200:
                return True
            else:
                print(f"[{datetime.now()}] Server responded with status code: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"[{datetime.now()}] Request error: {e}")
        time.sleep(1)  # Wait before retrying
    return False

def main():
    try:
        arduino = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)  # Allow Arduino time to reset
        print(f"[{datetime.now()}] Connected to Arduino on {SERIAL_PORT} at {BAUD_RATE} baud.")

        while True:
            if arduino.in_waiting > 0:
                try:
                    raw_line = arduino.readline().decode('utf-8', errors='replace').strip()
                    raw_line = raw_line.replace('\x00', '')  # Remove null bytes
                    
                    # Strip extra data if present after JSON string
                    if "{" in raw_line and "}" in raw_line:
                        json_data = raw_line.split('}')[0] + '}'
                        data = json.loads(json_data)
                        print(f"[{datetime.now()}] Received from Arduino: {data}")

                        if update_slot_status(data):
                            print(f"[{datetime.now()}] Successfully sent to server.")
                        else:
                            print(f"[{datetime.now()}] Failed to send data after retries.")
                    else:
                        print(f"[{datetime.now()}] Invalid input: {raw_line}")

                except (UnicodeDecodeError, json.JSONDecodeError) as e:
                    print(f"[{datetime.now()}] Error parsing data: {e}")
                    print(f"[{datetime.now()}] Raw input: {raw_line}")

            time.sleep(1)  # Reduce CPU usage

    except serial.SerialException as e:
        print(f"[{datetime.now()}] Serial connection error: {e}")
    except KeyboardInterrupt:
        print(f"\n[{datetime.now()}] User interrupted the program. Exiting...")

if __name__ == '__main__':
    main()

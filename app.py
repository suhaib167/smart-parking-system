from flask import Flask, jsonify, request, render_template
from datetime import datetime
import threading

app = Flask(__name__)

# Shared parking data
parking_data = {
    'slot1': {'status': 'Available', 'entry_time': None, 'duration': None, 'payment': None},
    'slot2': {'status': 'Available', 'entry_time': None, 'duration': None, 'payment': None}
}

data_lock = threading.Lock()

@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/status', methods=['GET'])
def get_status():
    with data_lock:
        # Format data for dashboard
        status = {
            'slot1': parking_data['slot1']['status'],
            'slot2': parking_data['slot2']['status'],
            'slot1_info': parking_data['slot1'],
            'slot2_info': parking_data['slot2']
        }
        return jsonify(status)

@app.route('/update_slot_status', methods=['POST'])
def update_slot_status():
    try:
        data = request.get_json()
        now = datetime.now()

        with data_lock:
            for slot in ['slot1', 'slot2']:
                current = parking_data[slot]

                if data[slot] == 'Occupied' and current['status'] == 'Available':
                    # Car just entered
                    current['entry_time'] = now
                    current['duration'] = None
                    current['payment'] = None

                elif data[slot] == 'Available' and current['status'] == 'Occupied':
                    # Car just exited
                    duration = (now - current['entry_time']).total_seconds() / 60  # duration in minutes
                    rate_per_minute = 1  # You can change the rate here
                    current['duration'] = round(duration, 2)
                    current['payment'] = round(duration * rate_per_minute, 2)
                    current['entry_time'] = None

                current['status'] = data[slot]

        print(f"Updated status: {parking_data}")
        return jsonify({"message": "Slot status updated successfully"}), 200

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": "Failed to update slot status"}), 500

if __name__ == '__main__':
    app.run(debug=True)

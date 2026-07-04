import requests

test_data = {"slot1": "Occupied", "slot2": "Available"}
res = requests.post("http://127.0.0.1:5000/update_slot_status", json=test_data)
print(res.status_code, res.text)

import json

# At the top of main.py, after imports
def serialize_list(data):
    return json.dumps(data) if data else None

def deserialize_list(data):
    return json.loads(data) if data else []
import json

def serialize_list(data):
    return json.dumps(data) if data else None

def deserialize_list(data):
    return json.loads(data) if data else []
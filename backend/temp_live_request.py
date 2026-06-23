import urllib.request
import json

url = 'http://127.0.0.1:8000/api/v1/auth/register'
body = {
    'full_name': 'testuser_live',
    'email': 'testuser_live@example.com',
    'password': 'password123',
    'default_arrival_time': '09:00:00'
}
data = json.dumps(body).encode('utf-8')
req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
try:
    with urllib.request.urlopen(req) as resp:
        print('status', resp.status)
        print(resp.read().decode('utf-8'))
except Exception as e:
    print(type(e).__name__, e)
    try:
        if hasattr(e, 'read'):
            print(e.read().decode('utf-8'))
    except Exception:
        pass

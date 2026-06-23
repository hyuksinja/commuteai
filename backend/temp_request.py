import json
import urllib.request

url = 'http://127.0.0.1:8000/api/v1/auth/register'
payload = {
    'full_name': 'live test user',
    'email': 'live-test-user@example.com',
    'password': 'password123',
    'default_arrival_time': '09:00:00'
}
req = urllib.request.Request(
    url,
    data=json.dumps(payload).encode('utf-8'),
    headers={'Content-Type': 'application/json'},
)
try:
    with urllib.request.urlopen(req) as resp:
        print('status', resp.status)
        print(resp.read().decode('utf-8'))
except Exception as e:
    print(type(e).__name__, e)
    if hasattr(e, 'read'):
        try:
            print(e.read().decode('utf-8'))
        except Exception:
            pass

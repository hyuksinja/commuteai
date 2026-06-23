from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

body = {
    'full_name': 'testuser3',
    'email': 'testuser3@example.com',
    'password': 'password123',
    'default_arrival_time': '09:00:00'
}

resp = client.post('/api/v1/auth/register', json=body)
print('status', resp.status_code)
print('headers', resp.headers)
print('text', resp.text)
try:
    print('json', resp.json())
except Exception as e:
    print('json error', e)

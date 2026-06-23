from app.api.routes.auth import register
from app.schemas.auth import RegisterRequest
from app.db.database import SessionLocal
import traceback

payload = RegisterRequest(
    full_name='testuser',
    email='testuser@example.com',
    password='password123',
    default_arrival_time='09:00:00'
)

session = SessionLocal()
try:
    user = register(payload, db=session)
    print('success', user)
except Exception:
    traceback.print_exc()
finally:
    session.close()

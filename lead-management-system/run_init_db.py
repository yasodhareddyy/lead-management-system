from app import create_app
from lead_service import init_db

app = create_app()
with app.app_context():
    init_db()
print('db created')

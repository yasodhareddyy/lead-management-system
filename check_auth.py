from app import create_app
from lead_service import authenticate_user, get_db

app = create_app()
with app.app_context():
    print('Testing server-side authentication')
    admin_user = authenticate_user('admin', 'admin')
    member_user = authenticate_user('member', 'member')
    print('admin auth ->', bool(admin_user))
    print('member auth ->', bool(member_user))

    # Print users table
    db = get_db()
    cur = db.execute('SELECT id, username, role, password FROM users')
    rows = cur.fetchall()
    print('\nUsers in DB:')
    for r in rows:
        try:
            print(dict(r))
        except Exception:
            print(tuple(r))

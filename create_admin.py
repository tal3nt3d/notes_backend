"""Script to create admin user."""

from db_session import SessionLocal
from db import User
from repositories.users import hash_password

def create_admin():
    """Create admin user if not exists."""
    db = SessionLocal()
    
    try:
        admin = db.query(User).filter(User.name == "admin").first()
        if not admin:
            admin = User(
                name="admin",
                password=hash_password("admin123"),
                is_admin=True
            )
            db.add(admin)
            db.commit()
            print("✅ Admin user created successfully!")
            print("   Username: admin")
            print("   Password: admin123")
        else:
            print("⚠️  Admin user already exists")
            print(f"   Username: {admin.name}")
            print(f"   is_admin: {admin.is_admin}")
    except Exception as e:
        print(f"❌ Error creating admin: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_admin()
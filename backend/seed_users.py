"""
Seed script to create test users for different learning modes
"""
from app.core.database import SessionLocal
from app.models.user import User
from app.routes.auth import hash_password
import uuid
from datetime import datetime

def seed_users():
    db = SessionLocal()
    
    try:
        # Check if users already exist
        existing = db.query(User).filter(User.username.in_(['blind_user', 'adhd_user'])).all()
        if existing:
            print(f"Found {len(existing)} existing test users. Deleting...")
            for user in existing:
                db.delete(user)
            db.commit()
        
        # Create Blind User
        blind_user = User(
            id=uuid.uuid4(),
            username="blind_user",
            email="blind@test.com",
            hashed_password=hash_password("password123"),
            full_name="Blind Test User",
            field_of_interest="Science",
            learning_preference="blind",
            role="student",
            is_active=True,
            is_verified=True,
            created_at=datetime.utcnow()
        )
        db.add(blind_user)
        
        # Create ADHD User
        adhd_user = User(
            id=uuid.uuid4(),
            username="adhd_user",
            email="adhd@test.com",
            hashed_password=hash_password("password123"),
            full_name="ADHD Test User",
            field_of_interest="Technology",
            learning_preference="adhd",
            role="student",
            is_active=True,
            is_verified=True,
            created_at=datetime.utcnow()
        )
        db.add(adhd_user)
        
        # Create Deaf User
        deaf_user = User(
            id=uuid.uuid4(),
            username="deaf_user",
            email="deaf@test.com",
            hashed_password=hash_password("password123"),
            full_name="Deaf Test User",
            field_of_interest="Mathematics",
            learning_preference="deaf",
            role="student",
            is_active=True,
            is_verified=True,
            created_at=datetime.utcnow()
        )
        db.add(deaf_user)
        
        db.commit()
        print("✅ Successfully created test users!")
        print("\n📋 Test User Credentials:")
        print("-" * 50)
        print("BLIND MODE:")
        print("  Username: blind_user")
        print("  Password: password123")
        print("-" * 50)
        print("ADHD MODE:")
        print("  Username: adhd_user")
        print("  Password: password123")
        print("-" * 50)
        print("DEAF MODE:")
        print("  Username: deaf_user")
        print("  Password: password123")
        print("-" * 50)
        
    except Exception as e:
        print(f"❌ Error creating users: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_users()

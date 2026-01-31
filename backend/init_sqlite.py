import sys
import os
sys.path.append(os.getcwd())

from app.core.database import Base, engine
from app.models import user, blind_conversation, learning_session, quiz_progress, preferences, streak, goal, achievement, accessibility

if __name__ == "__main__":
    print("Creating tables...")
    try:
        Base.metadata.create_all(bind=engine)
        print("Tables created successfully.")
    except Exception as e:
        print(f"Error creating tables: {e}")

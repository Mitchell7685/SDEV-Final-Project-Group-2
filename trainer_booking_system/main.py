from trainee import Trainee
from trainer import Trainer
from session import Session
from progress_tracker import ProgressTracker
# This is for Testing and not GUI ready
# Create sample trainee and trainer
trainee1 = Trainee("zac123", "securepass", ["Lose weight", "Build muscle"])
trainer1 = Trainer("Coach Mike", "Strength Training")

# Create a session
session1 = Session(trainer1.name, trainee1.username, "2025-09-22", "10:00 AM")
trainee1.book_session(session1)
trainer1.add_session(session1)
trainer1.assign_trainee(trainee1.username)

# Track progress
tracker = ProgressTracker()
tracker.add_progress(trainee1.username, "Lost 2 lbs this week")
tracker.add_progress(trainee1.username, "Improved bench press by 10 lbs")

# Output results
print("=== Trainee Goals ===")
print(trainee1.goals)

print("\n=== Trainer Schedule ===")
for s in trainer1.view_schedule():
    print(" -", s)

print("\n=== Progress Tracker ===")
for entry in tracker.get_progress(trainee1.username):
    print(" -", entry)

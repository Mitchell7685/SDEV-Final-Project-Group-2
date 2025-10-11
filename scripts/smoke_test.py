import sys
import os
# Ensure the project root is on sys.path so imports like `import vol_app` work
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from vol_app import vol_app, db, Client, Trainer, GymClass, Schedule, Booking
from datetime import datetime, timedelta

with vol_app.app_context():
    db.create_all()
    # Create sample trainer and class if missing
    if not Trainer.query.first():
        t = Trainer(name='Coach Mike', specialty='Strength')
        db.session.add(t)
        db.session.commit()
        g = GymClass(name='Strength 101', description='Intro', capacity=10, trainer_id=t.id)
        db.session.add(g)
        db.session.commit()
        s = Schedule(start_time=datetime.utcnow() + timedelta(days=1), end_time=datetime.utcnow() + timedelta(days=1, hours=1), class_id=g.id)
        db.session.add(s)
        db.session.commit()
    # Create sample client
    if not Client.query.first():
        c = Client(name='Zac', email='zac@example.com')
        db.session.add(c)
        db.session.commit()
    # Attempt booking
    client = Client.query.first()
    schedule = Schedule.query.first()
    existing = Booking.query.filter_by(client_id=client.id, schedule_id=schedule.id).first()
    if not existing:
        b = Booking(client_id=client.id, schedule_id=schedule.id)
        db.session.add(b)
        db.session.commit()
        print('Booking created', b)
    else:
        print('Booking already exists', existing)

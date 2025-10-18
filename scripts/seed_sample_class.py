import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from vol_app import vol_app, db, Client, Trainer, GymClass, Schedule, Booking
from datetime import datetime, timedelta

with vol_app.app_context():
    db.create_all()

    # Find test client and trainer
    client = Client.query.filter_by(email='client@test.com').first()
    trainer = Trainer.query.filter_by(name='Test Trainer').first()

    if not trainer:
        trainer = Trainer(name='Test Trainer', specialty='General')
        db.session.add(trainer)
        db.session.commit()

    # Create class
    gym_class = GymClass.query.filter_by(name='Sample Class').first()
    if not gym_class:
        gym_class = GymClass(name='Sample Class', description='Demo class', capacity=10, trainer_id=trainer.id)
        db.session.add(gym_class)
        db.session.commit()

    # Create schedule
    schedule = Schedule.query.filter_by(class_id=gym_class.id).first()
    if not schedule:
        start = datetime.utcnow() + timedelta(days=2)
        end = start + timedelta(hours=1)
        schedule = Schedule(start_time=start, end_time=end, class_id=gym_class.id)
        db.session.add(schedule)
        db.session.commit()

    # Enroll client in class
    if client and client not in gym_class.clients:
        gym_class.clients.append(client)
        db.session.commit()

    # Create booking if not exists
    if client:
        existing = Booking.query.filter_by(client_id=client.id, schedule_id=schedule.id).first()
        if not existing:
            b = Booking(client_id=client.id, schedule_id=schedule.id)
            db.session.add(b)
            db.session.commit()
            print('Created booking', b)
        else:
            print('Booking already exists')
    else:
        print('Client not found; please create test client first')

    print('Seed complete')

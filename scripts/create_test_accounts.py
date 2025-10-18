import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from vol_app import vol_app, db, User, Client, Trainer
from werkzeug.security import generate_password_hash

CLIENT_EMAIL = 'client@test.com'
TRAINER_EMAIL = 'trainer@test.com'
PASSWORD = 'volgym'

with vol_app.app_context():
    db.create_all()

    # Create User for client
    user_client = User.query.filter_by(email=CLIENT_EMAIL).first()
    if not user_client:
        user_client = User(email=CLIENT_EMAIL, username='client', password=generate_password_hash(PASSWORD), role='client')
        db.session.add(user_client)
        db.session.commit()
        print(f'Created User client id={user_client.id}')
    else:
        print(f'User client already exists id={user_client.id}')

    # Create Client row
    client_row = Client.query.filter_by(email=CLIENT_EMAIL).first()
    if not client_row:
        client_row = Client(name='Test Client', email=CLIENT_EMAIL)
        db.session.add(client_row)
        db.session.commit()
        print(f'Created Client id={client_row.id}')
    else:
        print(f'Client already exists id={client_row.id}')

    # Create User for trainer
    user_trainer = User.query.filter_by(email=TRAINER_EMAIL).first()
    if not user_trainer:
        user_trainer = User(email=TRAINER_EMAIL, username='trainer', password=generate_password_hash(PASSWORD), role='trainer')
        db.session.add(user_trainer)
        db.session.commit()
        print(f'Created User trainer id={user_trainer.id}')
    else:
        print(f'User trainer already exists id={user_trainer.id}')

    # Create Trainer row
    trainer_row = Trainer.query.filter_by(name='Test Trainer').first()
    if not trainer_row:
        trainer_row = Trainer(name='Test Trainer', specialty='General')
        db.session.add(trainer_row)
        db.session.commit()
        print(f'Created Trainer id={trainer_row.id}')
    else:
        print(f'Trainer already exists id={trainer_row.id}')

    print('Done')

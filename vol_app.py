# import modules
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os
from datetime import datetime

basedir = os.path.abspath(os.path.dirname(__file__))


# Create flask app instance
vol_app = Flask(__name__)
vol_app.config["SQLALCHEMY_DATABASE_URI"] = 'sqlite:///' + os.path.join(basedir, 'vol_app.db')

db = SQLAlchemy(vol_app)

# Association table
client_class = db.Table(
    'client_class',
    db.Column('client_id', db.Integer, db.ForeignKey('client.id'), primary_key=True),
    db.Column('class_id', db.Integer, db.ForeignKey('gym_class.id'), primary_key=True)
)


# Client Model
class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    # Many-to-many with GymClass
    classes = db.relationship(
        'GymClass',
        secondary=client_class,
        back_populates='clients'
    )

    def __repr__(self):
        return f'<Client {self.name}>'

# Trainer Model
class Trainer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    specialty = db.Column(db.String(120), nullable=True)

    # One-to-many with GymClass
    classes = db.relationship('GymClass', back_populates='trainer')

    def __repr__(self):
        return f'<Trainer {self.name}>'

# GymClass Model
class GymClass(db.Model):
    __tablename__ = "gym_class"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    capacity = db.Column(db.Integer, default=20)

    # Foreign key to Trainer
    trainer_id = db.Column(db.Integer, db.ForeignKey('trainer.id'), nullable=False)
    trainer = db.relationship('Trainer', back_populates='classes')

    # Many-to-many with Clients
    clients = db.relationship(
        'Client',
        secondary=client_class,
        back_populates='classes'
    )
    # One-to-many with Schedule
    schedules = db.relationship('Schedule', back_populates='gym_class', cascade="all, delete-orphan")

    def __repr__(self):
        return f'<GymClass {self.name}>'
    
# Schedule Model
class Schedule(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)

    # Foreign key to GymClass
    class_id = db.Column(db.Integer, db.ForeignKey('gym_class.id'), nullable=False)
    gym_class = db.relationship('GymClass', back_populates='schedules')

    def __repr__(self):
        return f'<Schedule {self.gym_class.name} {self.start_time}>'
    
# Database Routs
@vol_app.route("/")
def hello_world():
    return"<p>BDs can be found at >>/clients >>/trainers >>/classes</p>"

@vol_app.route("/clients")
def get_clients():
    clients = Client.query.all()
    output = []
    for client in clients:
        client_data = {
            'name': client.name,
            'email': client.email,
            'classes': [c.name for c in client.classes]  # shows enrolled classes
        }
        output.append(client_data)
    return {"clients": output}

@vol_app.route("/trainers")
def get_trainers():
    trainers = Trainer.query.all()
    output = []
    for trainer in trainers:
        trainer_data = {
            'name': trainer.name,
            'specialty': trainer.specialty,
            'classes': [c.name for c in trainer.classes] # shows classes training
        }
        output.append(trainer_data)
    return {"trainers": output}

@vol_app.route("/classes")
def get_classes():
    classes = GymClass.query.all()
    output = []
    for gym_class in classes:
        class_data = {
            'name': gym_class.name,
            'description': gym_class.description,
            'capacity': gym_class.capacity,
            'trainer': gym_class.trainer.name,
            'schedules': [
                {"start": s.start_time.isoformat(), "end": s.end_time.isoformat()}
                for s in gym_class.schedules
            ]
        }
        output.append(class_data)
    return {"classes": output}

# Run startup
if __name__ == "__main__":
    with vol_app.app_context():
        db.create_all()
    vol_app.run(debug=True)
# import modules
from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
import os
from datetime import datetime
from sqlalchemy.orm import joinedload
from werkzeug.security import check_password_hash, generate_password_hash

basedir = os.path.abspath(os.path.dirname(__file__))


# Create flask app instance
vol_app = Flask(__name__)
vol_app.config["SQLALCHEMY_DATABASE_URI"] = 'sqlite:///' + os.path.join(basedir, 'vol_app.db')
# Secret key for session management. In production, set a secure env var.
vol_app.config['SECRET_KEY'] = os.environ.get('VOLGYM_SECRET_KEY', 'dev-secret-key')
# also set the secret_key attribute (some Flask tooling reads this)
vol_app.secret_key = vol_app.config['SECRET_KEY']

db = SQLAlchemy(vol_app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    username = db.Column(db.String(150), unique=True)
    password = db.Column(db.String(150), nullable=False)
    role = db.Column(db.String(50))  # e.g., 'client' or 'trainer'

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


# Booking Model (links a client to a schedule)
class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'), nullable=False)
    schedule_id = db.Column(db.Integer, db.ForeignKey('schedule.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    client = db.relationship('Client', backref='bookings')
    schedule = db.relationship('Schedule', backref='bookings')

    def __repr__(self):
        return f'<Booking client={self.client_id} schedule={self.schedule_id}>'
    
# Database Routs
@vol_app.route("/")
def hello_world():
    # Render the main index page so logout redirects to the home UI
    return render_template('index.html')


class Progress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'), nullable=False)
    trainer_id = db.Column(db.Integer, db.ForeignKey('trainer.id'), nullable=True)
    entry = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    client = db.relationship('Client', backref='progress_entries')
    trainer = db.relationship('Trainer', backref='progress_entries')

    def __repr__(self):
        return f'<Progress client={self.client_id} trainer={self.trainer_id} at={self.created_at}>'


class WeeklyPlan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'), nullable=False)
    trainer_id = db.Column(db.Integer, db.ForeignKey('trainer.id'), nullable=True)
    monday = db.Column(db.Text)
    tuesday = db.Column(db.Text)
    wednesday = db.Column(db.Text)
    thursday = db.Column(db.Text)
    friday = db.Column(db.Text)
    saturday = db.Column(db.Text)
    sunday = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    client = db.relationship('Client', backref='weekly_plans')
    trainer = db.relationship('Trainer', backref='weekly_plans')

    def __repr__(self):
        return f'<WeeklyPlan client={self.client_id} trainer={self.trainer_id} at={self.created_at}>'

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


# Render trainee dashboard (uses templates/trainee.html)
@vol_app.route('/trainee/<int:client_id>')
def trainee_dashboard(client_id):
    client = Client.query.get_or_404(client_id)
    # eager load trainer and schedules for classes
    classes = GymClass.query.options(joinedload(GymClass.trainer), joinedload(GymClass.schedules)).all()
    trainers = Trainer.query.all()
    return render_template('client.html', user=client, trainers=trainers, classes=classes)


# Simple login route that authenticates a User and redirects based on role
@vol_app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')

    email = request.form.get('email')
    password = request.form.get('password')
    if not email or not password:
        return render_template('login.html', error='Email and password required')

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password, password):
        return render_template('login.html', error='Invalid credentials')

    # Redirect based on role
    if user.role == 'client':
        client = Client.query.filter_by(email=user.email).first()
        if client:
            return redirect(url_for('trainee_dashboard', client_id=client.id))
        else:
            return redirect(url_for('hello_world'))
    elif user.role == 'trainer':
        # Redirect trainers to a trainer dashboard; pass user_id so we can try to match a Trainer
        return redirect(url_for('trainer_dashboard') + f'?user_id={user.id}')
    else:
        return redirect(url_for('hello_world'))


@vol_app.route('/logout')
def logout():
    # Clear the session and redirect to home/index. Be defensive: if sessions
    # are unavailable (secret key unset or other env issues) we still redirect.
    try:
        session.clear()
    except RuntimeError:
        # sessions aren't available; ignore and continue to redirect
        pass
    return redirect(url_for('hello_world'))


@vol_app.route('/trainer_dashboard')
def trainer_dashboard():
    # Try to locate User via query param, then map to Trainer
    user_id = request.args.get('user_id', type=int)
    user = User.query.get(user_id) if user_id else None

    # Attempt to find a Trainer that matches user's username, otherwise fallback to first Trainer
    trainer = None
    if user:
        trainer = Trainer.query.filter(Trainer.name.ilike(f"%{user.username}%")).first()
    if not trainer:
        trainer = Trainer.query.first()

    # Load classes for that trainer
    classes = GymClass.query.filter_by(trainer_id=trainer.id).all() if trainer else []

    # Load clients for this trainer (clients enrolled in trainer's classes)
    clients = []
    if trainer:
        # collect unique clients across the trainer's classes
        client_set = set()
        for c in trainer.classes:
            for cl in c.clients:
                if cl.id not in client_set:
                    client_set.add(cl.id)
                    clients.append(cl)

    # Provide current_user-like object to template (user may be None)
    return render_template('trainer.html', current_user=user, classes=classes, clients=clients)


@vol_app.route('/add_class', methods=['POST'])
def add_class():
    # create a new GymClass and associate with a Trainer (try to map from User id)
    class_name = request.form.get('class_name')
    description = request.form.get('description')
    capacity = request.form.get('capacity', type=int) or 20
    trainer_user_id = request.form.get('trainer_user_id', type=int)

    trainer = None
    if trainer_user_id:
        user = User.query.get(trainer_user_id)
        if user:
            trainer = Trainer.query.filter(Trainer.name.ilike(f"%{user.username}%")).first()
    if not trainer:
        trainer = Trainer.query.first()

    if not class_name or not trainer:
        # nothing to do, redirect back to trainer dashboard
        return redirect(url_for('trainer_dashboard') + (f'?user_id={trainer_user_id}' if trainer_user_id else ''))

    gym_class = GymClass(name=class_name, description=description, capacity=capacity, trainer_id=trainer.id)
    db.session.add(gym_class)
    db.session.commit()

    return redirect(url_for('trainer_dashboard') + (f'?user_id={trainer_user_id}' if trainer_user_id else ''))



@vol_app.route('/add_progress', methods=['POST'])
def add_progress():
    client_id = request.form.get('client_id', type=int)
    trainer_id = request.form.get('trainer_id', type=int)
    entry = request.form.get('entry')
    # support a 'redirect' parameter so clients can submit progress from trainee page
    redirect_to = request.form.get('redirect')
    if not client_id or not entry:
        if redirect_to == 'trainee':
            return redirect(url_for('trainee_dashboard', client_id=client_id or 0))
        return redirect(url_for('trainer_dashboard'))

    prog = Progress(client_id=client_id, trainer_id=trainer_id, entry=entry)
    db.session.add(prog)
    db.session.commit()
    if redirect_to == 'trainee':
        return redirect(url_for('trainee_dashboard', client_id=client_id))
    return redirect(url_for('trainer_dashboard') + (f'?user_id={trainer_id}' if trainer_id else ''))


@vol_app.route('/add_weekly_plan', methods=['POST'])
def add_weekly_plan():
    client_id = request.form.get('client_id', type=int)
    trainer_id = request.form.get('trainer_id', type=int)
    if not client_id:
        return redirect(url_for('trainer_dashboard'))

    plan = WeeklyPlan(
        client_id=client_id,
        trainer_id=trainer_id,
        monday=request.form.get('monday'),
        tuesday=request.form.get('tuesday'),
        wednesday=request.form.get('wednesday'),
        thursday=request.form.get('thursday'),
        friday=request.form.get('friday'),
        saturday=request.form.get('saturday'),
        sunday=request.form.get('sunday'),
    )
    db.session.add(plan)
    db.session.commit()
    return redirect(url_for('trainer_dashboard') + (f'?user_id={trainer_id}' if trainer_id else ''))


# Booking endpoint: expects form POST with client_id and schedule_id
@vol_app.route('/book', methods=['POST'])
def book_session():
    try:
        client_id = int(request.form.get('client_id'))
        schedule_id = int(request.form.get('schedule_id'))
    except (TypeError, ValueError):
        return "Invalid booking data", 400

    # simple existence checks
    client = Client.query.get(client_id)
    schedule = Schedule.query.get(schedule_id)
    if not client or not schedule:
        return "Client or schedule not found", 404

    # Prevent duplicate booking for same client and schedule
    existing = Booking.query.filter_by(client_id=client_id, schedule_id=schedule_id).first()
    if existing:
        return redirect(url_for('trainee_dashboard', client_id=client_id))

    booking = Booking(client_id=client_id, schedule_id=schedule_id)
    db.session.add(booking)
    db.session.commit()

    return redirect(url_for('trainee_dashboard', client_id=client_id))


@vol_app.route('/cancel_booking', methods=['POST'])
def cancel_booking():
    booking_id = request.form.get('booking_id', type=int)
    client_id = request.form.get('client_id', type=int)
    if not booking_id or not client_id:
        return redirect(url_for('trainee_dashboard', client_id=client_id or 0))

    booking = Booking.query.get(booking_id)
    if booking and booking.client_id == client_id:
        db.session.delete(booking)
        db.session.commit()

    return redirect(url_for('trainee_dashboard', client_id=client_id))

@vol_app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')

    username = request.form.get('username')
    password = request.form.get('password')
    role = request.form.get('role')
    email = request.form.get('email') or f"{username}@example.com"

    if not username or not password or not role:
        return render_template('register.html', error='All fields required')

    if User.query.filter_by(email=email).first():
        return render_template('register.html', error='Email already exists')

    hashed = generate_password_hash(password)
    user = User(email=email, username=username, password=hashed, role=role)
    db.session.add(user)
    db.session.commit()

    # Create associated domain objects
    if role == 'client':
        client = Client(name=username, email=email)
        db.session.add(client)
    elif role == 'trainer':
        trainer = Trainer(name=username, specialty='')
        db.session.add(trainer)

    db.session.commit()
    return redirect(url_for('login'))


# Run startup
if __name__ == "__main__":
    with vol_app.app_context():
        db.create_all()
    vol_app.run(debug=True)
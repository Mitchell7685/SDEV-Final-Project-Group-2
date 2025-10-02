class Trainer:
    def __init__(self, name, specialty):
        self.name = name
        self.specialty = specialty
        self.schedule = []  # List of Session objects
        self.trainees = []  # List of Trainee usernames

    def add_session(self, session):
        self.schedule.append(session)

    def assign_trainee(self, trainee_username):
        if trainee_username not in self.trainees:
            self.trainees.append(trainee_username)

    def view_schedule(self):
        return self.schedule

class Trainee:
    def __init__(self, username, password, goals):
        self.username = username
        self.password = password
        self.goals = goals  # List of fitness goals
        self.sessions = []  # List of Session objects
        self.progress = []  # List of progress entries

    def book_session(self, session):
        self.sessions.append(session)

    def cancel_session(self, session):
        if session in self.sessions:
            self.sessions.remove(session)

    def add_progress(self, entry):
        self.progress.append(entry)

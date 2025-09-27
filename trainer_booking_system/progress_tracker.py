class ProgressTracker:
    def __init__(self):
        self.records = {}  # Dictionary: {trainee_username: [progress entries]}

    def add_progress(self, trainee_username, entry):
        if trainee_username not in self.records:
            self.records[trainee_username] = []
        self.records[trainee_username].append(entry)

    def get_progress(self, trainee_username):
        return self.records.get(trainee_username, [])

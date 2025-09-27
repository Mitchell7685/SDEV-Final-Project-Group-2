class Session:
    def __init__(self, trainer_name, trainee_username, date, time):
        self.trainer_name = trainer_name
        self.trainee_username = trainee_username
        self.date = date
        self.time = time

    def __str__(self):
        return f"Session with {self.trainer_name} for {self.trainee_username} on {self.date} at {self.time}"

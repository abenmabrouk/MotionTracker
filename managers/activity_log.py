class ActivityLog:

    def __init__(self):
        self.messages = []

    def add(self, text):
        self.messages.append(text)

    def clear(self):
        self.messages.clear()

    def get_messages(self):
        return self.messages
from datetime import datetime

class MessageLog:
    """
    Stores structured messages exchanged between AsLo agents.
    """

    def __init__(self):
        self.messages = []

    def send_message(
        self,
        sender,
        receiver,
        performative,
        content
    ):
        message = {
            "sender": sender,
            "receiver": receiver,
            "performative": performative,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }

        self.messages.append(message)

        return message

    def get_messages(self, receiver=None):
        if receiver is None:
            return self.messages

        return [
            message
            for message in self.messages
            if isinstance(message, dict)
            and message.get("receiver") == receiver
        ]

    def display_messages(self):
        for message in self.messages:
            if not isinstance(message, dict):
                continue
            print(f"From: {message.get('sender', 'Unknown')}")
            print(f"To: {message.get('receiver', 'Unknown')}")
            print(f"Performative: {message.get('performative', 'Unknown')}")
            print(f"Content: {message.get('content', 'Missing')}")
            print(f"Time: {message.get('timestamp', 'Unknown')}")

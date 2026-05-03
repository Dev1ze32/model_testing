# memory.py

class ConversationMemory:
    def __init__(self, system_prompt, max_pairs=4):
        """
        max_pairs dictates how many back-and-forth exchanges to remember. 
        4 pairs = 8 total messages (4 from user, 4 from AI).
        """
        self.system_prompt = {"role": "system", "content": system_prompt}
        self.max_pairs = max_pairs
        self.history = [] # Stores only user and assistant messages

    def add_message(self, role, content):
        self.history.append({"role": role, "content": content})
        self._prune_history()

    def _prune_history(self):
        # Calculate the maximum number of individual messages allowed
        max_messages = self.max_pairs * 2
        
        # If we exceed the limit, keep only the most recent 'max_messages'
        if len(self.history) > max_messages:
            self.history = self.history[-max_messages:]

    def get_context(self):
        """Returns the full message list formatted for the OpenAI API."""
        return [self.system_prompt] + self.history
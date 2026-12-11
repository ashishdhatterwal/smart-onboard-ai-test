import re
from . import onboarding_service as service
from .intent_extractor import parse

class Conversation:
    def __init__(self, db_path=None):
        self.db_path = db_path
        self.employee_id = None
        self.pending = None
        self.context = {
            "last_intent": None,
            "last_action": None,
            "clarification_count": 0,
            "conversation_history": [],
        }

    def respond(self, message):
        message = message.strip()
        if not message:
            return "Please enter a message."
        
        self.context["conversation_history"].append(message)
        
        if self.employee_id is None:
            return self._handle_login(message)
        
        available = [t['task'] for t in service.tasks(self.employee_id, self.db_path)]
        intent, matches = parse(message, available)
        
        if self.pending:
            if intent == "confirm":
                action, tasks = self.pending
                self.pending = None
                for task in tasks:
                    service.set_status(self.employee_id, task, action == "complete", self.db_path)
                self.context["last_action"] = f"Updated: {', '.join(tasks)}"
                return f"Updated: {', '.join(tasks)}.\n\n{self._list()}"
            
            if intent in ("reject", "cancel"):
                self.pending = None
                return "No changes were made."
            
            if intent == "help":
                return self._get_help()
            
            self.pending = None
        
        self.context["last_intent"] = intent
        
        if intent == "pending":
            remaining = [t['task'] for t in service.tasks(self.employee_id, self.db_path) if not t['completed']]
            return "Pending tasks:\n" + "\n".join(f"- {t}" for t in remaining) if remaining else "All onboarding tasks are complete!"
        
        if intent == "list":
            return self._list()
        
        if intent == "help":
            return self._get_help()
        
        if intent in ("complete", "reopen"):
            if not matches:
                return self._handle_ambiguous_request(intent, available)
            
            self.pending = (intent, matches)
            verb = "complete" if intent == "complete" else "pending"
            return f"Please confirm: mark {', '.join(matches)} as {verb}? Reply yes or no."
        
        if intent == "cancel":
            return "No changes were made."
        
        if intent == "unknown":
            if len(message.split()) < 3:
                return "I didn't quite understand. Could you rephrase that? Try: 'I completed [task name]' or 'show my checklist'."
            return "I can show your checklist, list pending tasks, or update a task. Try: 'I completed laptop setup'."
        
        return "I can show your checklist, list pending tasks, or update a task. Try: 'I completed laptop setup'."

    def _handle_login(self, message):
        match = re.search(r"\bEMP\d+\b", message, re.I)
        if not match:
            return "Welcome to Smart Onboard AI! Please enter your employee ID (for example, EMP101, EMP102, or EMP103)."
        
        employee_id = match.group().upper()
        person = service.profile(employee_id, self.db_path)
        if not person:
            return f"I couldn't find employee ID '{employee_id}'. Try EMP101, EMP102, or EMP103."
        
        self.employee_id = employee_id
        return f"Welcome, {person['name']}! Your role is {person['role']}.\n\n{self._list()}"

    def _handle_ambiguous_request(self, intent, available):
        verb = "complete" if intent == "complete" else "mark as pending"
        self.context["clarification_count"] += 1
        
        return f"Which task would you like to {verb}? Available tasks:\n" + "\n".join(f"- {t}" for t in available)

    def _list(self):
        items = service.tasks(self.employee_id, self.db_path)
        done = sum(t['completed'] for t in items)
        return f"Onboarding progress: {done}/{len(items)} tasks complete.\n" + "\n".join(
            f"- {'✅' if t['completed'] else '⬜'} {t['task']}" for t in items
        )

    def _get_help(self):
        return """I'm your onboarding assistant. Here's what I can do:
- **Show your tasks**: Say "show checklist" or "what's my progress?"
- **Mark tasks complete**: Say "I completed [task name]"
- **Mark tasks pending**: Say "[task name] isn't completed"
- **List pending tasks**: Say "what's pending?" or "what do I still need to do?"
- **Ask for help**: Say "help"

You can say things like:
- "I finished laptop setup and security training"
- "Actually, security training isn't done"
- "What tasks do I need to complete?"
"""

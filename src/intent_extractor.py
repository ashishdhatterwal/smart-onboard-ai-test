import re

SYNONYMS = {
    "Configure laptop": ["laptop setup", "laptop", "setup laptop", "configure machine", "setup my laptop"],
    "Complete security training": ["security training", "security course", "sec training"],
    "Set up development environment": ["development environment", "dev environment", "dev setup", "environment setup"],
    "Submit identity documents": ["identity documents", "documents", "id docs", "submit documents"],
    "Complete HR orientation": ["hr orientation", "orientation", "hr onboarding"],
    "Request analytics access": ["analytics access", "request access", "analytics"],
    "Review HR policies": ["hr policies", "policies", "policy review"],
}

AFFIRMATIONS = {
    "yes": r"\b(yes|yep|yeah|yup|sure|ok|okay|definitely|confirm|go ahead|proceed|absolutely)\b",
    "no": r"\b(no|nope|nah|not really|definitely not|reject|cancel|never mind|nevermind|undo)\b",
    "pending": r"\b(what.*pending|pending tasks|what.*left|incomplete|todo|undone)\b",
    "list": r"\b(progress|status|checklist|check my progress|all tasks|show tasks|what do i need|what tasks|see checklist)\b",
    "help": r"\b(help|what can you do|how does this work|guide|tutorial)\b",
}

COMPLETION_MARKERS = {
    "positive": r"\b(completed|finished|done|mark complete|checked off|wrapped up|finished up|accomplished|done with|i completed|i finished|i've done|i have done)\b",
    "negative": r"\b(not completed|not done|haven't done|have not done|isn't completed|wasn't completed|undo|reopen|mark pending|mark incomplete|haven't|have not)\b",
}

def parse(message, available_tasks):
    text = message.strip().lower()
    
    if re.search(r"\b(cancel|never mind|nevermind|abort)\b", text):
        return "cancel", []
    
    if re.search(AFFIRMATIONS["yes"], text) and len(text.split()) <= 5:
        return "confirm", []
    
    if re.search(AFFIRMATIONS["no"], text) and len(text.split()) <= 5:
        return "reject", []
    
    if re.search(AFFIRMATIONS["list"], text):
        return "list", []
    
    if re.search(AFFIRMATIONS["help"], text):
        return "help", []
    
    negative = bool(re.search(COMPLETION_MARKERS["negative"], text))
    positive = bool(re.search(COMPLETION_MARKERS["positive"], text))
    
    matches = [task for task in available_tasks if task.lower() in text]
    
    for task in available_tasks:
        if task not in matches and any(s in text for s in SYNONYMS.get(task, [])):
            matches.append(task)
    
    if negative and matches:
        return "reopen", matches
    
    if positive and matches:
        return "complete", matches
    
    if re.search(AFFIRMATIONS["pending"], text):
        return "pending", []
    
    return "unknown", matches

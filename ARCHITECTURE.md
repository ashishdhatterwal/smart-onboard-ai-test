# Smart Onboard AI - Architecture & Design Document

## Table of Contents

1. [System Overview](#system-overview)
2. [High-Level Architecture](#high-level-architecture)
3. [Component Details](#component-details)
4. [Data Flow](#data-flow)
5. [Design Patterns](#design-patterns)
6. [API Specifications](#api-specifications)
7. [Database Schema](#database-schema)
8. [Deployment](#deployment)

---

## System Overview

**Smart Onboard AI** is a task-oriented employee onboarding conversational assistant built with:
- **Framework**: Streamlit (UI)
- **Language**: Python 3.13
- **Database**: SQLite
- **Purpose**: Task-driven employee onboarding automation

### Key Characteristics
- Rule-based intent parsing (not ML-based)
- Multi-turn conversational state management
- Explicit confirmation before data writes
- Role-based task configuration
- Persistent storage with SQLite

---

## High-Level Architecture

```
┌────────────────────────────────────────────────────────────┐
│                    USER INTERFACE LAYER                    │
│                      (Streamlit App)                       │
│  - Chat interface (st.chat_input, st.chat_message)        │
│  - Sidebar controls (Reset, Demo IDs)                      │
│  - Session state management                               │
└────────────────────┬─────────────────────────────────────┘
                     │ User Messages
                     ▼
┌────────────────────────────────────────────────────────────┐
│                 CONVERSATION LAYER                         │
│            (Conversation Manager & Intent Parser)          │
│  - Multi-turn state (employee_id, pending, context)       │
│  - Intent classification                                   │
│  - Dialog flow management                                  │
│  - Confirmation prompts                                    │
└────────────────────┬─────────────────────────────────────┘
                     │
        ┌────────────┴────────────┬────────────────┐
        │                         │                │
        ▼                         ▼                ▼
┌──────────────────┐  ┌────────────────────┐  ┌──────────────┐
│  INTENT PARSING  │  │   BUSINESS LOGIC   │  │  DATABASE    │
│  (NLP Module)    │  │  (Onboarding Srv)  │  │   (SQLite)   │
│                  │  │                    │  │              │
│ - Synonyms      │  │ - Profile lookup   │  │ - Employees  │
│ - Patterns      │  │ - Task operations  │  │ - Tasks      │
│ - Classification│  │ - Status updates   │  │ - State      │
└──────────────────┘  └────────────────────┘  └──────────────┘
```

---

## Component Details

### 1. User Interface Layer (`app.py`)

**Responsibility**: Web interface and session management

```python
# Key Elements
st.set_page_config()          # App configuration
st.session_state              # Persistent session variables
st.chat_input()              # User message input
st.chat_message()            # Bot response display
st.sidebar                   # Demo employee IDs
st.button()                  # Reset conversation
```

**Data Structures**:
```python
st.session_state = {
    "bot": Conversation(),           # Stateful bot instance
    "messages": [                     # Conversation history
        ("assistant", "Welcome..."),
        ("user", "EMP101"),
        ...
    ]
}
```

---

### 2. Conversation Manager (`src/conversation_manager.py`)

**Responsibility**: Dialog state, turn-taking, intent routing

**Class**: `Conversation`

```python
class Conversation:
    def __init__(self, db_path: str = None):
        self.db_path: str              # Database connection path
        self.employee_id: str = None   # Current employee
        self.pending: tuple = None     # Pending action: (intent, tasks)
        self.context: dict = {
            "last_intent": str,
            "last_action": str,
            "clarification_count": int,
            "conversation_history": List[str]
        }
    
    def respond(self, message: str) -> str:
        """Process user message and return bot response"""
        # 1. Extract employee ID if not logged in
        # 2. Parse intent and task matches
        # 3. Handle pending confirmation
        # 4. Route to appropriate handler
        # 5. Return response
```

**Intent Routing**:
```python
Intent → Handler
├─ "confirm"      → Confirm pending action
├─ "reject"       → Reject pending action
├─ "cancel"       → Cancel operation
├─ "complete"     → Mark task complete (with confirmation)
├─ "reopen"       → Mark task pending (with confirmation)
├─ "pending"      → List incomplete tasks
├─ "list"         → Show all tasks
├─ "help"         → Show help message
└─ "unknown"      → Request clarification
```

---

### 3. Intent Extractor (`src/intent_extractor.py`)

**Responsibility**: Natural language understanding

**Algorithm**: Regex-based pattern matching

```python
# Data Structures
SYNONYMS = {
    "Configure laptop": [
        "laptop setup", "laptop", "setup laptop",
        "configure machine", "setup my laptop"
    ],
    "Complete security training": [
        "security training", "security course", "sec training"
    ],
    # ... more synonyms
}

COMPLETION_MARKERS = {
    "positive": r"\b(completed|finished|done|...)\b",
    "negative": r"\b(not done|isn't completed|haven't done|...)\b"
}

AFFIRMATIONS = {
    "yes": r"\b(yes|yep|yeah|sure|ok|definitely|...)\b",
    "no": r"\b(no|nope|reject|cancel|never mind|...)\b",
    "pending": r"\b(what.*pending|pending tasks|what.*left|...)\b",
    "list": r"\b(progress|status|checklist|show tasks|...)\b",
    "help": r"\b(help|how does this work|guide|...)\b"
}

def parse(message: str, available_tasks: List[str]) -> Tuple[str, List[str]]:
    """
    Parse message and extract intent and task matches.
    
    Returns:
        (intent: str, matched_tasks: List[str])
    """
    # 1. Check for cancel/confirm/reject (high priority)
    # 2. Check for list/help requests
    # 3. Check for completion markers (positive/negative)
    # 4. Match against available tasks
    # 5. Apply synonyms
    # 6. Determine intent (complete/reopen/unknown)
```

**Intent Recognition Priority**:
```
1. Structural intents (cancel, confirm, reject)
2. Meta intents (list, help)
3. Navigation/listing (pending)
4. Task operations (complete, reopen, unknown)
```

---

### 4. Onboarding Service (`src/onboarding_service.py`)

**Responsibility**: Business logic and data operations

```python
def profile(employee_id: str, path: str = None) -> Dict:
    """Get employee profile"""
    # Returns: {employee_id, name, role}

def tasks(employee_id: str, path: str = None) -> List[Dict]:
    """Get employee's tasks"""
    # Returns: [{task, completed}, ...]

def set_status(employee_id: str, task: str, completed: bool, 
               path: str = None) -> bool:
    """Update task completion status"""
    # Returns: success (bool)

def get_available_tasks_for_role(role: str) -> List[str]:
    """Get tasks available for a role"""
```

**Error Handling Strategy**:
- Input validation on all parameters
- Try-catch blocks around DB operations
- Logging for debugging
- Graceful degradation (return empty/None on error)

---

### 5. Database Layer (`src/database.py`)

**Responsibility**: Schema and data persistence

```python
# Configuration
DB_PATH = Path(__file__).resolve().parents[1] / "onboarding.db"

# Schema Definition
SCHEMA = """
CREATE TABLE IF NOT EXISTS employees (
    employee_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    role TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tasks (
    employee_id TEXT NOT NULL,
    task TEXT NOT NULL,
    completed INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (employee_id, task),
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
);
"""

# Demo Data
TASKS = {
    "Software Engineer": [
        "Submit identity documents",
        "Complete HR orientation",
        "Configure laptop",
        "Complete security training",
        "Set up development environment"
    ],
    "Data Analyst": [
        "Submit identity documents",
        "Complete HR orientation",
        "Configure laptop",
        "Complete security training",
        "Request analytics access"
    ],
    "HR Specialist": [
        "Submit identity documents",
        "Complete HR orientation",
        "Configure laptop",
        "Complete security training",
        "Review HR policies"
    ]
}

def connect(path: str = DB_PATH) -> sqlite3.Connection:
    """Get database connection with row factory"""

def initialize(path: str = DB_PATH):
    """Create tables and seed demo data"""
```

---

## Data Flow

### Conversation Flow Diagram

```
START
  │
  ├─ User enters message
  │
  ├─ Conversation.respond()
  │
  ├─ [NO employee_id?]
  │  └─ _handle_login()
  │     └─ Extract & validate EMP ID
  │        └─ Fetch profile
  │           └─ Show welcome + checklist
  │
  ├─ [YES] Parse intent
  │  └─ intent_extractor.parse()
  │     ├─ Check for cancel/confirm/reject
  │     ├─ Check for list/help
  │     ├─ Check task completion markers
  │     ├─ Match against available tasks
  │     └─ Return (intent, matches)
  │
  ├─ [pending action exists?]
  │  ├─ confirm → Apply update + show progress
  │  ├─ reject → Discard pending action
  │  └─ other → Override pending action
  │
  ├─ [Route by intent]
  │  ├─ "complete" → Ask for confirmation
  │  ├─ "reopen" → Ask for confirmation
  │  ├─ "list" → Show all tasks
  │  ├─ "pending" → Show incomplete tasks
  │  ├─ "help" → Show help text
  │  └─ "unknown" → Ask for clarification
  │
  └─ Return response to user
```

### State Transitions

```
Login State
  ├─ State: employee_id = None
  └─ Transition: Extract & validate ID → Authenticated State

Authenticated State
  ├─ State: employee_id = "EMPXXX"
  ├─ Substates:
  │  ├─ Idle (pending = None)
  │  │  └─ Transition: Detect intent with task → Confirmation State
  │  │
  │  └─ Confirmation (pending = (intent, tasks))
  │     ├─ Transition: confirm → Idle (action applied)
  │     ├─ Transition: reject → Idle (action discarded)
  │     └─ Transition: new intent → Confirmation (override)
  │
  └─ Logout: Reset or switch employee (pending action cancelled)
```

---

## Design Patterns

### 1. **Stateful Singleton Pattern**
- One `Conversation` instance per session
- Maintains state across multiple messages
- Context dictionary for multi-turn tracking

### 2. **Intent-Action Pattern**
- Intent determined by parsing
- Action selected by routing table
- Clear separation of parsing and execution

### 3. **Explicit Confirmation Pattern**
- Never silently update data
- Always request confirmation for state-changing operations
- Allows user to review and change their mind

### 4. **Fallback/Graceful Degradation**
- Try multiple parsing strategies
- Provide helpful error messages
- Never crash on invalid input

### 5. **Dependency Injection**
- Database path injected into services
- Allows testing with temporary databases
- No hardcoded file paths in business logic

---

## API Specifications

### Conversation.respond()

```python
def respond(self, message: str) -> str:
    """
    Process a user message and generate a bot response.
    
    Args:
        message (str): User input message
    
    Returns:
        str: Bot response message
    
    Raises:
        None (all errors handled gracefully)
    
    State Changes:
        - May update self.employee_id
        - May update self.pending
        - May update self.context
        - May trigger database writes via service layer
    
    Examples:
        >>> bot = Conversation()
        >>> bot.respond("EMP101")
        'Welcome, Alex! Your role is Software Engineer...'
        
        >>> bot.respond("I completed laptop setup")
        'Please confirm: mark Configure laptop as complete? Reply yes or no.'
        
        >>> bot.respond("yes")
        'Updated: Configure laptop. Progress: 1/5 tasks complete...'
    """
```

### intent_extractor.parse()

```python
def parse(message: str, available_tasks: List[str]) -> Tuple[str, List[str]]:
    """
    Extract intent and matched tasks from a message.
    
    Args:
        message (str): User input message
        available_tasks (List[str]): List of available task names
    
    Returns:
        Tuple[str, List[str]]: (intent, matched_tasks)
        
        Intent values:
            - "cancel": User wants to cancel an operation
            - "confirm": User confirms an action
            - "reject": User rejects an action
            - "complete": User wants to mark task(s) complete
            - "reopen": User wants to mark task(s) pending
            - "pending": User asks for incomplete tasks
            - "list": User asks for all tasks
            - "help": User asks for help
            - "unknown": Intent not recognized
        
        Matched tasks: Subset of available_tasks that matched message
    
    Examples:
        >>> available = ["Configure laptop", "Complete security training"]
        >>> parse("I completed laptop setup", available)
        ("complete", ["Configure laptop"])
        
        >>> parse("what's pending?", available)
        ("pending", [])
        
        >>> parse("show checklist", available)
        ("list", [])
    """
```

### onboarding_service API

```python
def profile(employee_id: str, path: str = None) -> Optional[Dict]:
    """Get employee profile by ID"""
    
def tasks(employee_id: str, path: str = None) -> List[Dict]:
    """Get tasks for an employee"""
    
def set_status(employee_id: str, task: str, completed: bool, 
               path: str = None) -> bool:
    """Update task completion status"""
    
def get_available_tasks_for_role(role: str) -> List[str]:
    """Get tasks available for a specific role"""
```

---

## Database Schema

### Employees Table
```sql
CREATE TABLE employees (
    employee_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    role TEXT NOT NULL
);

-- Demo Data
INSERT INTO employees VALUES
('EMP101', 'Alex', 'Software Engineer'),
('EMP102', 'Sam', 'Data Analyst'),
('EMP103', 'Taylor', 'HR Specialist');
```

### Tasks Table
```sql
CREATE TABLE tasks (
    employee_id TEXT NOT NULL,
    task TEXT NOT NULL,
    completed INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (employee_id, task),
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
);

-- Foreign key enforcement
PRAGMA foreign_keys = ON;
```

### Task Hierarchy by Role

**Software Engineer (EMP101)**
1. Submit identity documents
2. Complete HR orientation
3. Configure laptop
4. Complete security training
5. Set up development environment

**Data Analyst (EMP102)**
1. Submit identity documents
2. Complete HR orientation
3. Configure laptop
4. Complete security training
5. Request analytics access

**HR Specialist (EMP103)**
1. Submit identity documents
2. Complete HR orientation
3. Configure laptop
4. Complete security training
5. Review HR policies

---

## Deployment

### Local Development Setup

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# or
.venv\Scripts\Activate.ps1  # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Initialize database (automatic on first run)
python3 -c "from src.database import initialize; initialize()"

# 4. Run application
streamlit run app.py

# 5. Access at http://localhost:8501
```

### Requirements

```
streamlit>=1.30,<2
pytest>=7,<10
```

### Database Initialization

- Automatically runs on app startup via `src.database.initialize()`
- Creates tables if they don't exist
- Seeds demo employees and tasks
- Uses `INSERT OR IGNORE` to prevent duplicates

### Session State

Streamlit manages session state automatically:
- Each browser session has isolated state
- State persists across page reloads within same session
- Database persists across all sessions

### Configuration

```python
# app.py
st.set_page_config(
    page_title="Smart Onboard AI",
    page_icon="📋"
)

# database.py
DB_PATH = Path(__file__).resolve().parents[1] / "onboarding.db"
```

---

## Scaling Considerations

### Current Limitations
1. SQLite: Single-user, file-based
2. Rule-based NLP: Limited to predefined patterns
3. No authentication: Demo only
4. No audit trail: Changes not logged

### Production Enhancements
1. **Database**: PostgreSQL or MySQL for multi-user
2. **NLP**: Integrate LLM API (GPT-4, Claude)
3. **Auth**: LDAP/SAML integration with HR system
4. **Audit**: PostgreSQL audit tables or separate logging service
5. **Scaling**: Deploy with Streamlit Cloud or Docker + Kubernetes
6. **API**: REST API for integrations
7. **Analytics**: Track conversation success rates

---

## Security Considerations

### Current Status
- ⚠️ **Demo only**: Not production-secure
- Employee ID is demo identification, NOT authentication
- No encryption of database
- No access control

### Recommended Security Enhancements
1. OAuth 2.0 / SAML integration
2. Database encryption at rest
3. TLS for all communications
4. Rate limiting and abuse prevention
5. Audit logging of all changes
6. Data retention policies
7. PII masking in logs

---

**Document Version**: 1.0
**Last Updated**: December 2024
**Status**: Complete

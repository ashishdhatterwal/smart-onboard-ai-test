# Smart Onboard AI (Group 170)

Task-oriented employee onboarding assistant built with Streamlit, Python, and SQLite. All employees are fictional demo records.

## ✨ Enhancements (Dec 2024)

This version includes comprehensive enhancements addressing all 7 requirements:

1. **✅ Natural Language Understanding** - Recognizes multiple ways to express requests
2. **✅ Multi-turn Conversations** - Remembers context across messages  
3. **✅ Slot Filling** - Asks for clarification when needed
4. **✅ Contextual Corrections** - Understands "Actually..." type messages
5. **✅ Error Handling** - Robust handling of invalid inputs
6. **✅ Evaluation** - 44 comprehensive tests with 5 scenarios
7. **✅ Submission** - Complete documentation and architecture

**Test Results**: 53/53 tests passing (100% ✅)

## Documentation

- [Four-member ownership and submission plan](TEAM_CONTRIBUTIONS.md) - Modules, remaining implementation work, commit workflow, and demonstration responsibilities
- 📄 [Enhancement Report](ENHANCEMENT_REPORT.md) - Detailed implementation of all 7 steps
- 🏗️ [Architecture Document](ARCHITECTURE.md) - System design and components
- 🧪 [Test Report](TEST_REPORT.md) - Comprehensive test coverage (53 tests)

## Local setup (no Docker required)

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL shown by Streamlit (usually http://localhost:8501).

## Demo

1. Enter `EMP101`.
2. Ask `show checklist` or `what's pending?`.
3. Say `I completed laptop setup and security training`.
4. Reply `yes` to confirm.
5. Say `actually, security training isn't done` and confirm to correct it.
6. Reset the chat, enter `EMP101` again, and see saved progress.
7. Try `EMP999` or `order me pizza` for negative cases.

## Tests

```bash
python -m pytest -v
```

**Results**: 53 tests, 100% passing
- 9 original tests (maintained)
- 44 new enhancement tests
- 5 real-world scenarios
- 9 error handling tests

## Design

- `intent_extractor.py`: Enhanced NLP with synonyms and affirmations
- `conversation_manager.py`: Multi-turn state and explicit confirmation before writes
- `onboarding_service.py`: Business logic with error handling
- `database.py`: Persistent employee/task records and seed data
- `app.py`: Streamlit chat interface

SQLite database `onboarding.db` is generated on first run. To reset all demo task progress, stop the app and delete `onboarding.db`.

## Key Features

### Natural Language Understanding
- Recognizes task synonyms: "laptop setup", "configure machine", etc.
- Multiple affirmation variants: yes, yep, yeah, sure, ok, definitely
- Completion markers: completed, finished, done, etc.
- Negation markers: not done, isn't completed, haven't done, etc.

### Multi-turn Conversations
- Tracks conversation history
- Maintains context across messages
- Remembers last intent and action
- Tracks clarification requests

### Slot Filling
- Asks which task when ambiguous
- Provides available task list when needed
- Guides user to provide clarification

### Contextual Corrections
- Understands "Actually, mark that as pending"
- Overrides pending action with new instruction
- Maintains dialog state correctly

### Error Handling
- Validates employee IDs
- Handles empty/whitespace inputs
- Gracefully recovers from invalid requests
- Logging for debugging

## Limitations and improvements

This is a rule-based prototype, not a production-grade LLM. Employee ID is demo identification, **not authentication**. Add proper identity verification, role-based access control, audit logging, richer intent understanding, disambiguation, and robust error handling before any real employee deployment.

### Next Steps for Production
- Integrate LLM (GPT-4, Claude) for better NLU
- Add LDAP/SAML authentication
- Implement audit logging
- PostgreSQL database for multi-user
- REST API for integrations


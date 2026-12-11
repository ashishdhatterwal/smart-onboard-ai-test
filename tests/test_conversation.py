import pytest
from src.database import initialize
from src.conversation_manager import Conversation
from src.onboarding_service import tasks

@pytest.fixture
def bot(tmp_path):
    path=tmp_path/"test.db"
    initialize(path)
    return Conversation(path)

def test_login_and_checklist(bot):
    assert "Software Engineer" in bot.respond("EMP101")
    assert "0/5" in bot.respond("show checklist")

def test_invalid_id(bot):
    assert "couldn't find" in bot.respond("EMP999")

def test_completion_requires_confirmation(bot):
    bot.respond("EMP101")
    assert "confirm" in bot.respond("I completed laptop setup").lower()
    assert tasks("EMP101",bot.db_path)[2]["completed"]==0
    bot.respond("yes")
    assert tasks("EMP101",bot.db_path)[2]["completed"]==1

def test_reopen(bot):
    bot.respond("EMP101")
    bot.respond("I completed security training")
    bot.respond("yes")
    bot.respond("security training isn't completed")
    bot.respond("yes")
    assert not any(t["completed"] for t in tasks("EMP101",bot.db_path))

def test_pending(bot):
    bot.respond("EMP101")
    assert "Configure laptop" in bot.respond("what's pending?")

def test_reject(bot):
    bot.respond("EMP101")
    bot.respond("I completed laptop setup")
    bot.respond("no")
    assert not any(t["completed"] for t in tasks("EMP101",bot.db_path))

def test_persistence(tmp_path):
    path=tmp_path/"persist.db"
    initialize(path)
    a=Conversation(path); a.respond("EMP101"); a.respond("I completed laptop setup"); a.respond("yes")
    b=Conversation(path)
    assert "1/5" in b.respond("EMP101")

def test_unknown_request(bot):
    bot.respond("EMP101")
    assert "Try:" in bot.respond("order me pizza")

def test_multiple_tasks(bot):
    bot.respond("EMP101")
    bot.respond("I completed laptop setup and security training")
    bot.respond("yes")
    assert sum(t["completed"] for t in tasks("EMP101",bot.db_path))==2

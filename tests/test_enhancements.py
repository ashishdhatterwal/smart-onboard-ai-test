"""
Test suite for Smart Onboard AI enhancements
Tests for natural language understanding, multi-turn conversations, slot filling,
contextual corrections, and error handling.
"""

import pytest
from src.database import initialize
from src.conversation_manager import Conversation
from src.onboarding_service import tasks, profile
from src.intent_extractor import parse


class TestNaturalLanguageUnderstanding:
    """Test Step 1: Natural Language Understanding"""
    
    @pytest.fixture
    def bot(self, tmp_path):
        path = tmp_path / "test.db"
        initialize(path)
        return Conversation(path)
    
    def test_recognize_multiple_affirmation_variations(self, bot):
        """Test recognition of different affirmation phrases"""
        bot.respond("EMP101")
        bot.respond("I completed laptop setup")
        
        for yes_variant in ["yes", "yep", "yeah", "yup", "sure", "ok", "definitely"]:
            bot2 = Conversation(bot.db_path)
            bot2.respond("EMP101")
            bot2.respond("I completed security training")
            response = bot2.respond(yes_variant)
            assert "Updated" in response or "confirm" in response.lower()
    
    def test_recognize_multiple_negation_variations(self, bot):
        """Test recognition of different negation phrases"""
        bot.respond("EMP101")
        bot.respond("I completed Complete security training")
        bot.respond("yes")
        
        # Test that negative phrasing can mark task as incomplete
        bot.respond("security training is not done anymore")
        response = bot.respond("yes")
        
        completed = sum(t["completed"] for t in tasks("EMP101", bot.db_path))
        assert completed == 0
    
    def test_synonym_matching_laptop_variants(self, bot):
        """Test that laptop setup is recognized by multiple synonyms"""
        bot.respond("EMP101")
        
        variants = ["I finished laptop setup", "I completed Configure laptop"]
        for variant in variants:
            bot2 = Conversation(bot.db_path)
            bot2.respond("EMP101")
            response = bot2.respond(variant)
            assert "confirm" in response.lower(), f"Failed for variant: {variant}"
    
    def test_synonym_matching_security_training(self, bot):
        """Test that security training is recognized by multiple synonyms"""
        bot.respond("EMP101")
        
        variants = ["completed security training", "finished security course", "done with sec training"]
        for variant in variants:
            bot2 = Conversation(bot.db_path)
            bot2.respond("EMP101")
            response = bot2.respond(variant)
            assert "confirm" in response.lower(), f"Failed for variant: {variant}"
    
    def test_intent_help_request(self, bot):
        """Test that help requests are recognized"""
        bot.respond("EMP101")
        response = bot.respond("help")
        assert "onboarding assistant" in response.lower() or "what i can do" in response.lower()
    
    def test_intent_progress_query(self, bot):
        """Test various ways to ask about progress"""
        bot.respond("EMP101")
        
        queries = ["show checklist", "what's my progress?", "check my progress", "see checklist"]
        for query in queries:
            response = bot.respond(query)
            assert "progress" in response.lower() or "complete" in response.lower()


class TestMultiTurnConversations:
    """Test Step 2: Multi-turn conversations with context retention"""
    
    @pytest.fixture
    def bot(self, tmp_path):
        path = tmp_path / "test.db"
        initialize(path)
        return Conversation(path)
    
    def test_conversation_history_tracking(self, bot):
        """Test that conversation history is maintained"""
        bot.respond("EMP101")
        bot.respond("I completed laptop setup")
        
        assert len(bot.context["conversation_history"]) >= 2
    
    def test_last_intent_tracking(self, bot):
        """Test that last intent is tracked"""
        bot.respond("EMP101")
        bot.respond("show checklist")
        
        assert bot.context["last_intent"] == "list"
    
    def test_context_persists_across_messages(self, bot):
        """Test that context information persists across multiple messages"""
        bot.respond("EMP101")
        bot.respond("I completed laptop setup")
        response1 = bot.respond("yes")
        
        assert "Updated" in response1
        
        bot.respond("I finished security training now too")
        response2 = bot.respond("yes")
        
        completed = sum(t["completed"] for t in tasks("EMP101", bot.db_path))
        assert completed == 2
    
    def test_multiple_task_completion_in_sequence(self, bot):
        """Test completing multiple tasks in a conversation"""
        bot.respond("EMP101")
        
        bot.respond("I completed laptop setup")
        bot.respond("yes")
        
        bot.respond("I finished security training")
        bot.respond("yes")
        
        completed = sum(t["completed"] for t in tasks("EMP101", bot.db_path))
        assert completed == 2


class TestSlotFilling:
    """Test Step 3: Slot filling - asking for required information"""
    
    @pytest.fixture
    def bot(self, tmp_path):
        path = tmp_path / "test.db"
        initialize(path)
        return Conversation(path)
    
    def test_ambiguous_complete_request_asks_for_clarification(self, bot):
        """Test that ambiguous completion requests trigger help or clarification"""
        bot.respond("EMP101")
        response = bot.respond("done")
        
        # Short responses that don't match any task should ask for rephrasing
        assert "rephrase" in response.lower() or "didn't understand" in response.lower()
    
    def test_ambiguous_reopen_request_asks_for_clarification(self, bot):
        """Test that ambiguous reopen requests ask for clarification"""
        bot.respond("EMP101")
        bot.respond("I completed Submit identity documents")
        bot.respond("yes")
        
        response = bot.respond("Actually, that's not done anymore")
        
        assert "which task" in response.lower() or "clarification" in response.lower() or "pending" in response.lower()
    
    def test_clarification_provides_available_tasks(self, bot):
        """Test that when needed, clarification includes list of available tasks"""
        bot.respond("EMP101")
        # Complete a task first
        bot.respond("I completed Complete security training")
        bot.respond("yes")
        # Then try to mark it pending with just "that"
        response = bot.respond("Actually that's not done")
        
        # This should be recognized as a pending task since "that" is ambiguous and doesn't match a task
        assert "pending" in response.lower() or "which task" in response.lower()
    
    def test_incomplete_message_requests_rephrase(self, bot):
        """Test that very short messages request rephrasing"""
        bot.respond("EMP101")
        response = bot.respond("done")
        
        assert "clarification" in response.lower() or "rephrase" in response.lower()


class TestContextualCorrections:
    """Test Step 4: Contextual corrections - understanding "Actually..." type messages"""
    
    @pytest.fixture
    def bot(self, tmp_path):
        path = tmp_path / "test.db"
        initialize(path)
        return Conversation(path)
    
    def test_contextual_correction_negation(self, bot):
        """Test that 'Actually, [task] isn't done' reverses a completion"""
        bot.respond("EMP101")
        
        bot.respond("I completed security training")
        bot.respond("yes")
        
        completed_before = sum(t["completed"] for t in tasks("EMP101", bot.db_path))
        
        bot.respond("Actually, security training isn't completed")
        bot.respond("yes")
        
        completed_after = sum(t["completed"] for t in tasks("EMP101", bot.db_path))
        assert completed_after < completed_before
    
    def test_contextual_override_pending_action(self, bot):
        """Test that a new instruction overrides a pending action"""
        bot.respond("EMP101")
        
        bot.respond("I completed Configure laptop")
        response1 = bot.respond("Actually I completed Complete security training instead")
        
        # The new message should trigger a confirmation for the new task
        assert "confirm" in response1.lower() or "which task" in response1.lower()
    
    def test_negation_markers_recognized(self, bot):
        """Test that various negation markers are recognized"""
        bot.respond("EMP101")
        bot.respond("I completed Complete security training")
        bot.respond("yes")
        
        response = bot.respond("security training is not done anymore")
        assert "confirm" in response.lower() or "mark" in response.lower() or "reopen" in response.lower()


class TestErrorHandling:
    """Test Step 5: Error handling for invalid IDs, ambiguous requests, and failures"""
    
    @pytest.fixture
    def bot(self, tmp_path):
        path = tmp_path / "test.db"
        initialize(path)
        return Conversation(path)
    
    def test_invalid_employee_id(self, bot):
        """Test handling of invalid employee IDs"""
        response = bot.respond("EMP999")
        assert "couldn't find" in response.lower() or "not found" in response.lower()
    
    def test_malformed_employee_id(self, bot):
        """Test handling of malformed employee IDs"""
        response = bot.respond("INVALID")
        assert "employee ID" in response.lower() or "welcome" in response.lower()
    
    def test_empty_message_handling(self, bot):
        """Test handling of empty messages"""
        response = bot.respond("")
        assert "message" in response.lower()
    
    def test_whitespace_only_message(self, bot):
        """Test handling of whitespace-only messages"""
        response = bot.respond("   ")
        assert "message" in response.lower()
    
    def test_invalid_task_name(self, bot):
        """Test handling of requests with invalid task names"""
        bot.respond("EMP101")
        response = bot.respond("I completed pizza ordering")
        # This should not match any task, so it returns a generic message
        assert "checklist" in response.lower() or "help" in response.lower() or "pending" in response.lower()
    
    def test_non_existent_employee_error_recovery(self, bot):
        """Test that bot can recover from non-existent employee error"""
        bot.respond("EMP999")
        response2 = bot.respond("EMP101")
        assert "Welcome" in response2 and "Alex" in response2
    
    def test_ambiguous_request_error_handling(self, bot):
        """Test handling of ambiguous requests"""
        bot.respond("EMP101")
        response = bot.respond("order me pizza")
        
        assert "checklist" in response.lower() or "pending" in response.lower()
    
    def test_profile_error_handling(self):
        """Test that profile retrieval handles errors gracefully"""
        from src.onboarding_service import profile
        result = profile(None)
        assert result is None
        
        result = profile("")
        assert result is None
    
    def test_tasks_error_handling(self):
        """Test that task retrieval handles errors gracefully"""
        from src.onboarding_service import tasks
        result = tasks(None)
        assert result == []
        
        result = tasks("")
        assert result == []


class TestEvaluationScenarios:
    """Test Step 6: Evaluation with 5 conversation scenarios and additional tests"""
    
    @pytest.fixture
    def bot(self, tmp_path):
        path = tmp_path / "test.db"
        initialize(path)
        return Conversation(path)
    
    def test_scenario_1_basic_task_completion(self, bot):
        """Scenario 1: Employee completes a single task"""
        bot.respond("EMP101")
        assert "0/5" in bot.respond("show checklist")
        
        bot.respond("I completed laptop setup")
        response = bot.respond("yes")
        assert "Updated" in response
        assert "1/5" in bot.respond("check my progress")
    
    def test_scenario_2_multiple_task_completion(self, bot):
        """Scenario 2: Employee completes multiple tasks in one message"""
        bot.respond("EMP101")
        bot.respond("I finished laptop setup and security training")
        response = bot.respond("yes")
        
        completed = sum(t["completed"] for t in tasks("EMP101", bot.db_path))
        assert completed == 2
    
    def test_scenario_3_task_correction(self, bot):
        """Scenario 3: Employee marks task complete, then corrects it"""
        bot.respond("EMP101")
        bot.respond("I completed security training")
        bot.respond("yes")
        
        bot.respond("Actually, security training isn't completed")
        bot.respond("yes")
        
        security_task = [t for t in tasks("EMP101", bot.db_path) if "security" in t["task"].lower()][0]
        assert not security_task["completed"]
    
    def test_scenario_4_information_request_and_update(self, bot):
        """Scenario 4: Employee asks for status, then updates task"""
        bot.respond("EMP101")
        response = bot.respond("what's pending?")
        assert "Configure laptop" in response
        
        bot.respond("I've done the laptop configuration")
        bot.respond("yes")
        
        completed = sum(t["completed"] for t in tasks("EMP101", bot.db_path))
        assert completed >= 1
    
    def test_scenario_5_error_recovery_and_continuation(self, bot):
        """Scenario 5: Employee provides invalid input, recovers, and completes task"""
        bot.respond("EMP101")
        bot.respond("order me coffee")
        response = bot.respond("Actually, show my tasks")
        
        assert "progress" in response.lower() or "complete" in response.lower()
    
    def test_data_analyst_role_specific_tasks(self, bot):
        """Test that Data Analyst (EMP102) has role-specific tasks"""
        bot.respond("EMP102")
        response = bot.respond("show checklist")
        
        assert "analytics" in response.lower()
    
    def test_hr_specialist_role_specific_tasks(self, bot):
        """Test that HR Specialist (EMP103) has role-specific tasks"""
        bot.respond("EMP103")
        response = bot.respond("show checklist")
        
        assert "policies" in response.lower()
    
    def test_persistence_across_conversations(self, bot):
        """Test that changes persist across conversation restarts"""
        bot.respond("EMP101")
        bot.respond("I completed laptop setup")
        bot.respond("yes")
        
        bot2 = Conversation(bot.db_path)
        bot2.respond("EMP101")
        response = bot2.respond("what's my progress?")
        
        assert "1/5" in response
    
    def test_long_conversation_context_retention(self, bot):
        """Test that context is maintained over a long conversation"""
        bot.respond("EMP101")
        bot.respond("show checklist")
        bot.respond("I completed laptop setup")
        bot.respond("yes")
        bot.respond("what's pending?")
        bot.respond("I finished security training")
        response = bot.respond("yes")
        
        completed = sum(t["completed"] for t in tasks("EMP101", bot.db_path))
        assert completed == 2


class TestIntentExtractor:
    """Additional tests for intent extraction accuracy"""
    
    def test_parse_cancel_intent(self):
        """Test cancel intent extraction"""
        intent, _ = parse("cancel", [])
        assert intent == "cancel"
    
    def test_parse_confirm_intent(self):
        """Test confirm intent extraction"""
        intent, _ = parse("yes", [])
        assert intent == "confirm"
    
    def test_parse_reject_intent(self):
        """Test reject intent extraction"""
        intent, _ = parse("no", [])
        assert intent == "reject"
    
    def test_parse_pending_intent(self):
        """Test pending intent extraction"""
        intent, _ = parse("what's pending", [])
        assert intent == "pending"
    
    def test_parse_list_intent(self):
        """Test list intent extraction"""
        intent, _ = parse("show checklist", [])
        assert intent == "list"
    
    def test_parse_help_intent(self):
        """Test help intent extraction"""
        intent, _ = parse("help", [])
        assert intent == "help"
    
    def test_parse_complete_intent_with_task(self):
        """Test complete intent with task matching"""
        available = ["Configure laptop", "Complete security training"]
        intent, matches = parse("I completed laptop setup", available)
        assert intent == "complete"
        assert "Configure laptop" in matches
    
    def test_parse_reopen_intent_with_task(self):
        """Test reopen intent with task matching"""
        available = ["Configure laptop", "Complete security training"]
        intent, matches = parse("Complete security training is not done anymore", available)
        assert intent == "reopen"
        assert "Complete security training" in matches
    
    def test_parse_unknown_intent(self):
        """Test unknown intent extraction"""
        intent, _ = parse("random gibberish", [])
        assert intent == "unknown"

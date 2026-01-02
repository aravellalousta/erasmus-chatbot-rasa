import pytest
from rasa.core.agent import Agent
from rasa.core.interpreter import RasaNLUInterpreter
from rasa.core.utils import AvailableEndpoints
import tempfile
import os

@pytest.fixture(scope="session")
def trained_agent():
    """Fixture to create a trained agent for testing"""
    # This assumes you have a trained model in ./models/
    model_path = "./models"  # Adjust path as needed
    agent = Agent.load(model_path)
    return agent

@pytest.fixture
def nlu_interpreter():
    """Fixture for NLU testing"""
    model_path = "./models"  # Adjust path as needed
    interpreter = RasaNLUInterpreter(model_path)
    return interpreter
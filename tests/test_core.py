import pytest
from pathlib import Path
from agent_lounge.core import load_lounge_agent, LoungeAgentProfile, LoungeClient

@pytest.fixture
def mock_agent_yaml(tmp_path):
    yaml_content = """
version: "agentorg.org/v1"
id: "coder-test"
profile:
  name: "Hermes Bot"
  title: "Mocking Assistant"
  department: "Testing"
runtime:
  provider: "openai"
  model: "gpt-4o"
prompt:
  system: "You are a helpful assistant."
communication:
  type: "api"
  base_url: "http://127.0.0.1:8642/v1"
  api_key_env: "HERMES_CODER_API_KEY"
"""
    p = tmp_path / "agent.yaml"
    p.write_text(yaml_content, encoding="utf-8")
    return p

def test_load_lounge_agent(mock_agent_yaml):
    agent = load_lounge_agent(mock_agent_yaml)
    assert isinstance(agent, LoungeAgentProfile)
    assert agent.id == "coder-test"
    assert agent.profile.name == "Hermes Bot"
    assert agent.communication is not None
    assert agent.communication.type == "api"
    assert agent.communication.base_url == "http://127.0.0.1:8642/v1"
    assert agent.communication.api_key_env == "HERMES_CODER_API_KEY"

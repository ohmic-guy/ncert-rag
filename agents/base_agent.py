from agentscope.agents import AgentBase
from agentscope.message import Msg
from core.llm_provider import LLMProvider

class ModelAgnosticAgent(AgentBase):
    """
    Base agent that replaces Agentscope's native model call
    with our model-agnostic LLMProvider.
    """
    
    def __init__(self, name: str, provider: LLMProvider, sys_prompt: str = ""):
        super().__init__(name=name, sys_prompt=sys_prompt)
        self.provider = provider
        self.sys_prompt = sys_prompt
    
    def reply(self, x: Msg = None) -> Msg:
        messages = []
        if self.sys_prompt:
            messages.append({"role": "system", "content": self.sys_prompt})
        if x:
            messages.append({"role": "user", "content": x.content})
        
        text = self.provider.generate(messages, temperature=0.3)
        return Msg(name=self.name, role="assistant", content=text)
    
    def generate(self, messages: list, temperature: float = 0.3) -> str:
        """Direct generation bypassing Msg wrapper."""
        return self.provider.generate(messages, temperature=temperature)
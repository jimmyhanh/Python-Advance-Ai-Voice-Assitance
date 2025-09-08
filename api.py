from livekit.agents import llm

class AssistantFnc(llm.FunctionCOntext):
    def __init__(self):
        super().__init__()
        self.name = "assistant_function"
        self.description = "A function to assist users with their queries using multimodal capabilities."
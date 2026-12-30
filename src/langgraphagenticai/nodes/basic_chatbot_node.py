from src.langgraphagenticai.state.state import State

class BasicChatbotNode:
    """ Basic chatbot Login implimentation"""

    def __init__(self,model):
        self.llm=model

    def process(self,state:State)->dict:
        """Process input state and generates a  chatbot response"""

        return {"messages":self.llm.invoke(state['messages'])}

        
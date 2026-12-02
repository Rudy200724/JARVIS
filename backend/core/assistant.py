from core.brain import Brain
from speech.tts import TTS
from speech.stt import STT
from tools.system import execute_command
from config import openrouter_key, MODELS, messages, MAX_TOKENS
from llm.openai_compatible import OpenAICompatibleProvider

class Assistant:

    def __init__(self):

        providers = [
        OpenAICompatibleProvider(
            model=model,
            base_url="https://openrouter.ai/api/v1",
            api_key=openrouter_key or "sk-dummy-key",
            include_usage=True,
        )
            for model in MODELS
        ]

        self.brain = Brain(
            providers=providers,
            initial_messages=messages,
            max_tokens=MAX_TOKENS,
        )

        self.stt = None
        self.tts = None
    
    def generate_response(self,user_input:str)->str:

        full_reply=[]

        for chunk in self.brain.get_response(user_input):

            full_reply.append(chunk)

        return "".join(full_reply)
    
    def shutdown(self):
        try:
            if self.stt:
                self.stt.shutdown()

        except Exception as e:
            print(f"Shutdown Error: {e}")
    
    def run_text_mode(self):

        while True:

            user_input=input("You: ")
            
            if user_input.lower() in ["exit","shutdown","quit"]:
                break

            reply = self.chat(user_input)

            print(f"JARVIS: {reply}")
    
    def run_audio_mode(self):

        self.stt=STT()
        self.tts=TTS()

        while True:
            
            print("Listening....")

            user_input=self.stt.listen()

            if not user_input:
                continue
            
            if user_input.lower() in ["exit.","shut down.","quit."]:
                break

            print(f"You: {user_input}")

            reply=self.chat(user_input)

            print(f"JARVIS: {reply}")
            
            self.tts.speak(reply)

    def chat(self,user_input:str)->str:

        tool_response = execute_command(user_input)

        if tool_response:
            return tool_response

        return self.generate_response(user_input)

    def stream_response(self, user_input: str):

        tool_response = execute_command(user_input)

        if tool_response:
            yield tool_response
            return

        yield from self.brain.get_response(user_input)
import os 
from dotenv import load_dotenv
from google import genai
import asyncio
from fishaudio import FishAudio
from fishaudio import AsyncFishAudio
from google.genai import types
from fishaudio.types import TTSConfig
import sounddevice as sd

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
fish_audio_key = os.getenv("FISH_AUDIO_KEY")

#fish audio
config= TTSConfig(
    format="pcm",
    sample_rate=44100,
    latency="balanced"
)
client = genai.Client(api_key=api_key)
client_fish= AsyncFishAudio(api_key=fish_audio_key)
chat = client.aio.chats.create(
    model="gemini-3.1-flash-lite",
    config = types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_level="low"),
        system_instruction= "You are my assistant"
    ),
)

exit = False
exit_words= ["exit", "stop", "quit"]
async def ai(user_question):
    stream = sd.RawOutputStream(samplerate=44100, dtype='int16', channels=1)
    stream.start()
    async def chunks():
        async for chunk in await chat.send_message_stream(user_question):
            if chunk.text:
                yield chunk.text
                print(chunk.text)
    try:
        async for chunk in client_fish.tts.stream_websocket(chunks(), reference_id="d7c2ee8d1cd946a3835eca659e901e2a", latency="balanced", config=config,):
            stream.write(chunk)
        stream.stop()
        stream.close()
        return True
    except Exception as e:
        print("ERROR OCCURED ", e)
        return False
    finally:
        stream.stop()
        stream.close()
async def main():
    global exit
    while not exit:
        user_question = input("Enter your question: ")
        if user_question.lower() in exit_words:
            exit=True
            break
        response = await ai(user_question)
        if not response:
            print("error")
        
        


asyncio.run(main())

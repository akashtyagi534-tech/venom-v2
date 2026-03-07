from dotenv import load_dotenv
from livekit import agents, rtc
from livekit.agents import AgentServer, AgentSession, Agent, room_io
from livekit.plugins import noise_cancellation, silero, google
from livekit.plugins.turn_detector.multilingual import MultilingualModel

load_dotenv(".env.local")


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""You are a helpful voice AI assistant.
            Respond concisely and clearly, without using emojis or complex formatting.
            Be friendly and helpful.""",
        )


server = AgentServer()


@server.rtc_session(agent_name="gemini-agent")
async def my_agent(ctx: agents.JobContext):
    session = AgentSession(
        # Gemini as LLM (gemini-2.0-flash)
        llm=google.LLM(model="gemini-2.0-flash"),
        # Google STT
        stt=google.STT(),
        # Google TTS
        tts=google.TTS(),
        vad=silero.VAD.load(),
        turn_detection=MultilingualModel(),
    )

    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=noise_cancellation.BVC(),
            ),
        ),
    )

    await session.generate_reply(
        instructions="Greet the user warmly and ask how you can help."
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
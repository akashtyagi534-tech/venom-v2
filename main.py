import os
from pathlib import Path
from dotenv import load_dotenv
from livekit import agents, rtc
from livekit.agents import AgentServer, AgentSession, Agent, room_io
from livekit.plugins import noise_cancellation, silero, google
from livekit.plugins.turn_detector.multilingual import MultilingualModel
from livekit.plugins import cartesia
from prompts import sytem_instruction, reply_instruction
from tools import ALL_TOOLS

ENV_PATH = Path(__file__).parent / ".env"
load_dotenv(ENV_PATH)


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=sytem_instruction,
            tools=ALL_TOOLS,
        )


server = AgentServer()


@server.rtc_session(agent_name="gemini-agent")
async def my_agent(ctx: agents.JobContext):
    session = AgentSession(
        llm=google.LLM(
            model="gemini-2.5-flash-lite",
            temperature=0.95
            ),  # free model
        stt="deepgram/nova-3:multi",
        tts=cartesia.TTS(
        model="sonic-3",
        voice="7e8cb11d-37af-476b-ab8f-25da99b18644",
        language="hi"
   ),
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
        instructions=reply_instruction
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
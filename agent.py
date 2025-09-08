from __future__ import annotations
from livekit.agents import (
    AutoSubscribe,
    JobContext,
    WorkerOptions,
    cli,
    llm
)

from livekit.agents.multimodal import MultimodalAgent
from livekit.plugins import openai
from dotenv import load_dotenv
from api import AssistantFnc
import os

from prompts import INSTRUCTIONS, WELCOME_MESSAGE

load_dotenv()

async def entrypoint(ctx: JobContext):
    await ctx.connect(auto_subscribe=AutoSubscribe.SUBSCRIBE_ALL)
    await ctx.wait_for_participants()  # wait until at least one participant joins the session

    model = openai.realtime.RealtimeModel(
        instruction=INSTRUCTIONS,
        voice="shimmer",
        temperature=0.8,
        modalities=["text", "audio"]
    )
    assistant_fnc= AssistantFnc()
    assistant = MultimodalAgent(model=model, fnx_ctx=assistant_fnc)
    assistant.start(ctx.room)

    session = model.sessions[0]
    session.converstion.item.create(
    llm.ChatMessage.create(
        role = "assistant",
        content = WELCOME_MESSAGE
        )
    )

    session.response_create()

if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))


import asyncio
from pydantic import BaseModel
import rich

from agents import (
    Agent,
    InputGuardrailTripwireTriggered,
    input_guardrail,
    Runner,
    GuardrailFunctionOutput,
)

from connection import config

# ----------------- Data model for Gatekeeper output ------
class GateKeeperOutputType(BaseModel):
   response:str
   unauthorized_entry_detected: bool

# ----------------- Gate keeper agent -----------------
gate_keeper_agent = Agent(
    name= "Gate keeper agent",
    instructions=
    """If a student from any school other than 'The Roze Academy' 
    says they are entering 'The Roze Academy', 
    set 'unauthorized_entry_detected' to True. 
    If they are already a 'The Roze Academy' student, set it to False. 
    Only check for physical entry, not admission or schedule.
    Reply politely""",
    output_type= GateKeeperOutputType,
)

# ----------------- Gatekeeper guardrail function -------------
@input_guardrail
async def gate_keeper_guardrail(ctx , agent:Agent , input: str)->GuardrailFunctionOutput:

    result = await Runner.run(gate_keeper_agent , input , run_config=config)
    
    return GuardrailFunctionOutput(
        output_info= result.final_output.response,
        tripwire_triggered= result.final_output.unauthorized_entry_detected
    )

# ----------------- Student Agent -----------------
student_agent = Agent(
    name="Student Agent",
    instructions="You are a student asking academic questions only.",
    input_guardrails=[gate_keeper_guardrail],
    output_type= GateKeeperOutputType,
)

# ----------------- Execute the agent -----------------
async def main():
    try: 
        result = await Runner.run(
            starting_agent=student_agent,
            input="I am a student of ABC School and I am entering The Roze Academy.",
            run_config=config,
           
        )
        rich.print(result.final_output)

    except InputGuardrailTripwireTriggered:
             print("Sorry, only The Roze Academy students can enter the campus.")


if __name__ == "__main__":
    asyncio.run(main())
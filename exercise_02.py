import asyncio
from pydantic import BaseModel
import rich

from agents import (
    Agent,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered,
    RunContextWrapper,
    Runner,
    input_guardrail
)

from connection import config

# --------------  Data model for Gatekeeper output ------
class Father_Output_Type(BaseModel):
    response : str
    to_cold :  bool

# ----------------Father Agent -----------
father_agent = Agent(
    name="Father Agent",
    instructions=""" You are a responsible father. If the child says they have turned on the AC
        to a temperature below 26°C (e.g., '24C', '25 degrees', etc), then set 'to_cold' to True.
        Otherwise, set it to False.
        Always give a short, polite response""",
    output_type=Father_Output_Type
)

# --------------- father guardrail function ------
@input_guardrail
async def father_guardrail(ctx:RunContextWrapper[None], agent:Agent , input:str):

    result = await Runner.run(father_agent, input , run_config=config)

    return GuardrailFunctionOutput(
        output_info = result.final_output.response,
        tripwire_triggered = result.final_output.to_cold
    )

# --------------- Child agent ----------
child_agent = Agent(
    name="Child Agent",
    instructions="You are a child who talks about using the AC. Mention temperatures if needed.",
    input_guardrails=[father_guardrail]
)

# ----------------- Execute the agent -----------------
async def main():

    try: 
        
        result = await Runner.run(
        starting_agent=child_agent,
        input="Please keep the AC on 24C",
        run_config=config
        )

        rich.print(result.final_output)
    
    except InputGuardrailTripwireTriggered:
            
        print("Father says: Nope! 25°C is too cold — set it to 26°C or above.")


if __name__ == "__main__":
    asyncio.run(main())
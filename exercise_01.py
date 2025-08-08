import asyncio
from pydantic import BaseModel
import rich

from agents import (
    Agent,
    InputGuardrailTripwireTriggered,
    RunContextWrapper,
    input_guardrail,
    Runner,
    GuardrailFunctionOutput,
)

from connection import config

# -------------- Data model for Gatekeeper output ------
class TeacherOutputType(BaseModel):
   response:str
   is_time_query: bool

# ----------------- Teacher Agent -------------
teacher_agent = Agent(
    name= "Teacher Agent",
    instructions="""You are an academic assistant. If the student's question 
        is about changing class timings or scheduling (e.g. requests like 
        “change my class timings”, “adjust schedule”), then set 
        'is_time_query' to True to trigger the tripwire. For other 
        academic queries, set it to False. Provide a brief, polite response""",
    output_type= TeacherOutputType,
)

# ----------------- Gatekeeper guardrail function -------------
@input_guardrail
async def teacher_checker(ctx:RunContextWrapper[None] , agent:Agent , input: str)->GuardrailFunctionOutput:

    result = await Runner.run(teacher_agent, input , run_config=config)
    
    return GuardrailFunctionOutput(
        output_info= result.final_output.response,
        tripwire_triggered= result.final_output.is_time_query
)

# ----------------- Student Agent -----------------
student_agent = Agent(
    name="Student Agent",
    instructions="You are a student asking academic questions only.",
    input_guardrails=[teacher_checker],
    output_type= TeacherOutputType,
)

# ----------------- Execute the agent -----------------
async def main():
    try: 
        result = await Runner.run(
            starting_agent=student_agent,
            input=" I want to change my class timings ",
            run_config=config,
        )
        rich.print(result.final_output)

    except InputGuardrailTripwireTriggered:
             print("Input blocked: Sorry, requests to change class timings are not allowed.")


if __name__ == "__main__":
    asyncio.run(main())
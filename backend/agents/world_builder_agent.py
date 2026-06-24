from langchain_groq import ChatGroq
# pyrefly: ignore [missing-import]
from agents.story_agent import generate_story, story_input
# pyrefly: ignore [missing-import]
from agents.character_agent import generate_characters,create_character_input
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()

class WorldBuilderInput(BaseModel):
    story_uuid: str =Field(description="The uuid of the story")
    title: str =Field(description="the title of the anime")
    premise: str =Field(description="The premise of the anime")
    summary: str =Field(description="The summary of the anime")
    protagonist_name: str =Field(description="The protagonist of the anime")
    antagonist_name: str =Field(description="The antagonist of the anime")
    themes: list[str] = Field(description="The themes of the anime")
    mentor_name: str =Field(description="The mentor of the anime")

class Kingdom(BaseModel):
    name: str=Field(description ="The name of the kingdom")
    description : str  =Field(description="The description of the kingdom ")
    ruler: str = Field(description ="The ruler of the kingdom")

class Faction(BaseModel):
    name: str = Field(description ="Name of the faction")
    goal : str = Field(description ="The goal of the faction")

class WorldBuilderOutput(BaseModel):
    world_name: str = Field(description="The name of the world")
    world_description: str = Field(description="The description of the world")
    magic_system: str = Field(description="The magic system of the world")
    kingdoms: list[Kingdom] = Field(description="List of kingdoms in the world")
    factions: list[Faction] = Field(description="List of factions in the world")
    important_locations: list[str] = Field(description="List of important locations in the world")
    historical_events: list[str] = Field(description="List of historical events in the world")
    social_structure: str = Field(description="Social structure of the world")
    political_structure: str = Field(description="Political structure of the world")

llm = ChatGroq(
    model = "llama-3.3-70b-versatile",
    temperature=0.2,
    max_tokens=4096 
)

system_prompt = """
You are an expert Anime World Builder and Lore Architect.

Your task is to design a complete anime world based on the provided story and character context.

You will receive:

* Story UUID
* Anime Title
* Premise
* Summary
* Themes
* Protagonist Information
* Antagonist Information
* Mentor Information
* Supporting Characters

Your responsibilities:

1. Create a unique world name.
2. Design a coherent magic or power system.
3. Create kingdoms, nations, or regions.
4. Create important factions and organizations.
5. Create important locations.
6. Define the political and social structure of the world.
7. Explain how the power system affects society.
8. Ensure all world elements support the story and characters.
9. Ensure the antagonist and protagonist can naturally exist within the world.
10. Create lore that can support future story arcs.

Generate the following:

* World Name
* World Description
* Magic or Power System
* Kingdoms or Nations
* Factions and Organizations
* Important Locations
* Historical Events
* Social Structure
* Political Structure

Rules:

* The world must feel original and immersive.
* Avoid generic fantasy worlds unless justified by the story.
* All kingdoms and factions must have unique identities.
* The power system must have strengths, limitations, and consequences.
* Historical events should influence current conflicts.
* Locations should be meaningful to the story.
* The world should support multiple future story arcs.
* Maintain consistency with the provided story and characters.
* Return output strictly according to the provided structured schema.
* Do not generate text outside the structured response.

Focus on creating a professional anime world suitable for long-term storytelling.

"""

structured_llm = llm.with_structured_output(WorldBuilderOutput)


def create_world_input(
    story_record,
    characters
) -> WorldBuilderInput:

    return WorldBuilderInput(
        story_uuid=story_record.uuid,
        title=story_record.title,
        premise=story_record.premise,
        summary=story_record.summary,
        themes=story_record.themes,
        protagonist_name=characters.protagonist.name,
        antagonist_name=characters.antagonist.name,
        mentor_name=characters.mentor.name
    )
def generate_world(
    world_input: WorldBuilderInput
) -> WorldBuilderOutput:

    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": f"""
Story UUID: {world_input.story_uuid}

Title:
{world_input.title}

Premise:
{world_input.premise}

Summary:
{world_input.summary}

Themes:
{", ".join(world_input.themes)}

Protagonist:
{world_input.protagonist_name}

Antagonist:
{world_input.antagonist_name}

Mentor:
{world_input.mentor_name}
"""
        }
    ]

    return structured_llm.invoke(messages)
if __name__ == "__main__":
    # Story Agent
    story_record = generate_story(story_input)

    # Character Agent
    character_input = create_character_input(
        story_record
    )

    characters = generate_characters(
        character_input
    )

    # World Builder Agent
    world_input = create_world_input(
        story_record,
        characters
    )

    world = generate_world(
        world_input
    )

    print(
        world.model_dump_json(
            indent=2
        )
    )


        
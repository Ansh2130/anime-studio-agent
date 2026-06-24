
from langchain_groq import ChatGroq
from langchain_core.utils.uuid import uuid7
# pyrefly: ignore [missing-import]
from agents.story_agent import generate_story, story_input
from pydantic import BaseModel, Field
from dotenv import load_dotenv
load_dotenv()


class CharacterAgentInput(BaseModel):
    story_uuid: str = Field(description="The UUID of the story")
    title: str = Field(description="The title of the anime")
    summary: str = Field(description="The summary of the anime")
    premise: str = Field(description="The premise of the anime")
    protagonist_description: str = Field(description="The protagonist description of the anime")
    world_description: str = Field(description="The world description of the anime")
    themes: list[str] = Field(description="The themes of the anime")


class Character(BaseModel):
    name: str = Field(description="Name of the character")
    role: str = Field(description="Role of the character in the story")
    age: str = Field(description="Age of the character")
    appearance: str = Field(description="Physical description of the character")
    personality: str = Field(description="Personality traits of the character")
    goal: str = Field(description="Goal of the character")
    backstory: str = Field(description="Backstory of the character")
    abilities: list[str] = Field(description="Abilities of the character")
    weaknesses: list[str] = Field(description="Weaknesses of the character")


class CharacterAgentOutput(BaseModel):
    protagonist: Character
    antagonist: Character
    mentor: Character
    supporting_characters: list[Character]


llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.4,
    max_tokens=4096 
)

system_prompt = """
You are an expert Anime Character Designer.

Your task is to create a complete cast of characters for an anime based on the provided story context.

You will receive:

* Story UUID
* Title
* Premise
* Summary
* Protagonist Description
* Themes

Your responsibilities:

1. Create one Protagonist.
2. Create one Antagonist.
3. Create one Mentor.
4. Create multiple Supporting Characters.

For every character generate:

* Name
* Role
* Age
* Appearance
* Personality
* Goal
* Backstory
* Abilities
* Weaknesses

Rules:

* All characters must fit naturally into the story world.
* The antagonist must directly oppose the protagonist's goals.
* The mentor should guide the protagonist's growth.
* Supporting characters must contribute meaningfully to the story.
* Character motivations must be logical and believable.
* Characters must have both strengths and flaws.
* Abilities should be consistent with the world and story themes.
* Avoid generic and repetitive anime characters.
* Ensure consistency between all generated characters.
* Create memorable and emotionally engaging characters.
* Return output strictly according to the provided structured schema.
* Do not generate any text outside the structured response.

Focus on creating characters that could appear in a professionally produced anime series.
"""


structured_llm = llm.with_structured_output(CharacterAgentOutput)


def create_character_input(story_record) -> CharacterAgentInput:
    return CharacterAgentInput(
        story_uuid=story_record.uuid,
        title=story_record.title,
        summary=story_record.summary,
        premise=story_record.premise,
        protagonist_description=story_record.protagonist_description,
        world_description=story_record.world_description,
        themes=story_record.themes
    )


def generate_characters(
    character_input: CharacterAgentInput
) -> CharacterAgentOutput:

    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": f"""
Story UUID: {character_input.story_uuid}

Title:
{character_input.title}

Premise:
{character_input.premise}

Summary:
{character_input.summary}

Protagonist Description:
{character_input.protagonist_description}

World Description:
{character_input.world_description}

Themes:
{", ".join(character_input.themes)}
"""
        }
    ]

    return structured_llm.invoke(messages)


if __name__ == "__main__":

    story_record = generate_story(story_input)

    character_input = create_character_input(
        story_record
    )

    characters = generate_characters(
        character_input
    )

    print(
        characters.model_dump_json(
            indent=2
        )
    )

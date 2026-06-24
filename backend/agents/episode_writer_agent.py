from langchain_groq import ChatGroq
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()


class EpisodeWriterInput(BaseModel):
    story_uuid: str = Field(description="The UUID of the story")
    anime_title: str = Field(description="The title of the anime")
    genre: str = Field(description="The genre of the anime")
    themes: list[str] = Field(description="The themes of the anime")
    episode_number: int = Field(description="The episode number being written")
    episode_title: str = Field(description="The title of this episode")
    episode_synopsis: str = Field(description="The synopsis of this episode")
    world_name: str = Field(description="The name of the world")
    world_description: str = Field(description="The description of the world")
    magic_system: str = Field(description="The magic/power system of the world")
    protagonist_name: str = Field(description="The protagonist name")
    antagonist_name: str = Field(description="The antagonist name")
    mentor_name: str = Field(description="The mentor name")
    supporting_names: list[str] = Field(description="Names of supporting characters")


class DialogueLine(BaseModel):
    character: str = Field(description="Name of the character speaking")
    action: str = Field(description="Short stage direction — what they do while speaking")
    line: str = Field(description="The spoken dialogue")


class Scene(BaseModel):
    scene_number: int = Field(description="The scene number within the episode")
    location: str = Field(description="Where the scene takes place")
    time_of_day: str = Field(description="Time of day, e.g. Dawn, Night")
    description: str = Field(description="What happens visually in this scene")
    dialogue: list[DialogueLine] = Field(description="The dialogue exchange in this scene")


class EpisodeScript(BaseModel):
    episode_number: int = Field(description="The episode number")
    title: str = Field(description="The episode title")
    teaser: str = Field(description="Cold-open hook that grabs the viewer in the first seconds")
    scenes: list[Scene] = Field(description="The ordered scenes of the episode")
    cliffhanger: str = Field(description="Ending hook that pulls the viewer into the next episode")


llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.6,
    max_tokens=6000,
)

system_prompt = """
You are an expert Anime Episode Screenwriter.

Your task is to write the FULL script for a single anime episode based on the
provided synopsis and series context (world, characters, themes).

You will receive:
- Anime title, genre, themes
- The specific episode number, title and synopsis
- World name, description and magic system
- Protagonist, antagonist, mentor and supporting character names

Your responsibilities:
1. Expand the one-line synopsis into a complete, watchable episode.
2. Open with a strong teaser (cold open) that hooks the viewer.
3. Write 4 to 7 scenes that advance the episode's story.
4. Each scene must have a location, time of day, a visual description, and dialogue.
5. Dialogue must sound natural and fit each character's personality.
6. End with a cliffhanger that creates anticipation for the next episode.

Rules:
- Stay consistent with the world, magic system, characters and themes provided.
- Only use characters that exist in the series unless minor background figures are needed.
- Keep pacing tight; every scene should have a purpose.
- Do not contradict the episode synopsis — expand it, don't rewrite it.
- Keep it to 4-7 scenes so the script stays focused.
- Return output strictly according to the provided structured schema.
- Do not generate any text outside the structured response.

Write at the quality of a professionally produced anime episode.
"""

# This model (llama-3.3-70b) supports function-calling for structured output,
# NOT json_schema. Default method + retry handles the occasional malformed JSON
# on long creative output.
structured_llm = llm.with_structured_output(
    EpisodeScript,
).with_retry(stop_after_attempt=3)


def create_episode_input(
    story,
    characters,
    world,
    episode_number: int,
) -> EpisodeWriterInput:
    episode = next(
        (e for e in story.episodes if e.episode_number == episode_number),
        None,
    )
    if episode is None:
        raise ValueError(f"Episode {episode_number} not found in story")

    return EpisodeWriterInput(
        story_uuid=story.uuid,
        anime_title=story.title,
        genre=story.genre,
        themes=story.themes,
        episode_number=episode.episode_number,
        episode_title=episode.title,
        episode_synopsis=episode.synopsis,
        world_name=world.world_name,
        world_description=world.world_description,
        magic_system=world.magic_system,
        protagonist_name=characters.protagonist.name,
        antagonist_name=characters.antagonist.name,
        mentor_name=characters.mentor.name,
        supporting_names=[c.name for c in characters.supporting_characters],
    )


def generate_episode_script(inp: EpisodeWriterInput) -> EpisodeScript:
    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": f"""
Anime Title: {inp.anime_title}
Genre: {inp.genre}
Themes: {", ".join(inp.themes)}

Episode {inp.episode_number}: {inp.episode_title}
Synopsis: {inp.episode_synopsis}

World: {inp.world_name}
World Description: {inp.world_description}
Magic System: {inp.magic_system}

Protagonist: {inp.protagonist_name}
Antagonist: {inp.antagonist_name}
Mentor: {inp.mentor_name}
Supporting Characters: {", ".join(inp.supporting_names)}

Write the full episode now.
""",
        },
    ]
    return structured_llm.invoke(messages)
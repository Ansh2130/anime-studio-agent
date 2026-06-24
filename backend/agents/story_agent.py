from langchain_groq import ChatGroq
from langchain_core.utils.uuid import uuid7
from pydantic import BaseModel ,Field
from dotenv import load_dotenv

load_dotenv()

class StoryAgentInput(BaseModel):
    story_idea: str = Field(description="The story idea to be expanded into a full story for anime creation")
    genre:str = Field(description="The genre of the anime")
    num_episodes:int = Field(description="The number of episodes for the anime")

class Episode(BaseModel):
    episode_number: int =Field(description="Then number of episode")
    title: str = Field(description ="The title of the episode")
    synopsis: str = Field(description = "The synopsis of the episode")

class StoryAgentOutput(BaseModel):
    title: str = Field(description = "The title of the anime")
    genre:str = Field(description="The genre of the anime")
    premise:str = Field(description="The premise of the anime")
    summary:str = Field(description="The summary of the anime")
    protagonist_description:str = Field(description="The protagonist description of the anime")
    world_description: str = Field(description="The world description of the anime")
    themes: list[str] = Field(description="The themes of the anime")
    episodes: list[Episode] = Field(description="The list of episodes for the anime")

class StoryRecord(StoryAgentOutput):
    uuid: str = Field(description="The unique identifier of the story")

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.4,
    max_tokens=4096
)

system_prompt = """
You are an expert Anime Story Architect.

Your task is to create a complete anime season blueprint based on the user's idea.

Rules:
1. Create an original anime story.
2. Strictly follow the provided genre.
3. Generate exactly the requested number of episodes.
4. Create a compelling and memorable anime title.
5. Write a clear premise that explains the central conflict.
6. Write a detailed season summary.
7. Describe the protagonist in sufficient detail for a character design team.
8. Describe the world in sufficient detail for a world-building team.
9. Identify the major themes of the story.
10. Create an episode plan where each episode advances the story meaningfully.
11. Ensure consistency between the premise, world, protagonist, and episode plan.
12. Avoid plot holes and contradictions.
13. Return output according to the provided structured schema.
14. Every episode must have a unique title.
15. Every episode synopsis must be at least 30 words.
16. The protagonist must have a clear goal.
17. The world must contain unique locations and factions.
18. Do not generate generic anime clichés unless they support the story.
Focus on creating an anime that feels suitable for a professional anime production studio.
"""

structured_llm = llm.with_structured_output(StoryAgentOutput)

story_input = StoryAgentInput(
    story_idea="A weak student is reincarnated into a world ruled by dragons",
    genre="Isekai",
    num_episodes=12
)


def generate_story(story_input: StoryAgentInput) -> StoryRecord:
    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": f"""
            Story Idea: {story_input.story_idea}

            Genre: {story_input.genre}

            Number of Episodes: {story_input.num_episodes}
            """
        }
    ]

    story = structured_llm.invoke(messages)

    return StoryRecord(
        uuid=str(uuid7()),
        **story.model_dump()
    )
if __name__ == "__main__":
    story_record = generate_story(story_input)
    print(story_record)
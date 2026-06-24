from pydantic import BaseModel
from agents.story_agent import StoryRecord
from agents.character_agent import CharacterAgentOutput
from agents.world_builder_agent import WorldBuilderOutput
from agents.critic_agent import CriticAgentOutput


class AnimeResponse(BaseModel):
    story: StoryRecord
    characters: CharacterAgentOutput
    world: WorldBuilderOutput
    review: CriticAgentOutput
from pydantic import BaseModel


class GenerateStoryRequest(BaseModel):
    story_idea: str
    genre: str
    num_episodes: int


class StageRequest(BaseModel):
    """Used by characters / world / critic generate endpoints —
    they pull the prior stages out of Neo4j using this uuid."""
    story_uuid: str


# kept for the optional one-shot /generate-anime endpoint
class GenerateAnimeRequest(BaseModel):
    story_idea: str
    genre: str
    num_episodes: int
    
class EpisodeRequest(BaseModel):
    story_uuid: str
    episode_number: int
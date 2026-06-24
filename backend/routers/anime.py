from fastapi import APIRouter, HTTPException

from schemas.request import GenerateStoryRequest, StageRequest, GenerateAnimeRequest

from agents.story_agent import (
    StoryRecord,
    StoryAgentInput,
    StoryAgentOutput,
    generate_story,
)
from agents.character_agent import (
    CharacterAgentOutput,
    generate_characters,
    create_character_input,
)
from agents.world_builder_agent import (
    WorldBuilderOutput,
    generate_world,
    create_world_input,
)
from agents.critic_agent import (
    CriticAgentOutput,
    generate_critic_review,
    create_critic_input,
)
from agents.episode_writer_agent import (
    EpisodeScript,
    generate_episode_script,
    create_episode_input,
)

from services import neo4j_service as db
from services.anime_pipeline import generate_complete_anime
from schemas.response import AnimeResponse
from schemas.request import EpisodeRequest


router = APIRouter()


# ============================================================
# STORY
# ============================================================
@router.post("/story/generate", response_model=StoryRecord)
def story_generate(req: GenerateStoryRequest):
    story = generate_story(StoryAgentInput(**req.model_dump()))
    db.save_story(story)
    return story


@router.get("/story/{uuid}", response_model=StoryRecord)
def story_get(uuid: str):
    story = db.get_story(uuid)
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")
    return story


@router.put("/story/{uuid}", response_model=StoryRecord)
def story_update(uuid: str, body: StoryAgentOutput):
    return db.update_story(uuid, body)


# ============================================================
# CHARACTERS
# ============================================================
@router.post("/characters/generate", response_model=CharacterAgentOutput)
def characters_generate(req: StageRequest):
    story = db.get_story(req.story_uuid)
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")

    characters = generate_characters(create_character_input(story))
    db.save_characters(req.story_uuid, characters)
    return characters


@router.get("/characters/{story_uuid}", response_model=CharacterAgentOutput)
def characters_get(story_uuid: str):
    characters = db.get_characters(story_uuid)
    if not characters:
        raise HTTPException(status_code=404, detail="Characters not found")
    return characters


@router.put("/characters/{story_uuid}", response_model=CharacterAgentOutput)
def characters_update(story_uuid: str, body: CharacterAgentOutput):
    return db.save_characters(story_uuid, body)


# ============================================================
# WORLD
# ============================================================
@router.post("/world/generate", response_model=WorldBuilderOutput)
def world_generate(req: StageRequest):
    story = db.get_story(req.story_uuid)
    characters = db.get_characters(req.story_uuid)
    if not story or not characters:
        raise HTTPException(status_code=404, detail="Story or characters not found")

    world = generate_world(create_world_input(story, characters))
    db.save_world(req.story_uuid, world)
    return world


@router.get("/world/{story_uuid}", response_model=WorldBuilderOutput)
def world_get(story_uuid: str):
    world = db.get_world(story_uuid)
    if not world:
        raise HTTPException(status_code=404, detail="World not found")
    return world


@router.put("/world/{story_uuid}", response_model=WorldBuilderOutput)
def world_update(story_uuid: str, body: WorldBuilderOutput):
    return db.save_world(story_uuid, body)


# ============================================================
# CRITIC
# ============================================================
@router.post("/critic/generate", response_model=CriticAgentOutput)
def critic_generate(req: StageRequest):
    story = db.get_story(req.story_uuid)
    characters = db.get_characters(req.story_uuid)
    world = db.get_world(req.story_uuid)
    if not (story and characters and world):
        raise HTTPException(status_code=404, detail="Story, characters or world missing")

    review = generate_critic_review(create_critic_input(story, characters, world))
    db.save_review(req.story_uuid, review)
    return review


@router.get("/critic/{story_uuid}", response_model=CriticAgentOutput)
def critic_get(story_uuid: str):
    review = db.get_review(story_uuid)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return review


# ============================================================
# OPTIONAL: one-shot full pipeline (kept for quick testing)
# ============================================================
@router.post("/generate-anime", response_model=AnimeResponse)
def generate_anime(request: GenerateAnimeRequest):
    return generate_complete_anime(request)

@router.post("/episode/generate", response_model=EpisodeScript)
def episode_generate(req: EpisodeRequest):
    story = db.get_story(req.story_uuid)
    characters = db.get_characters(req.story_uuid)
    world = db.get_world(req.story_uuid)
    if not (story and characters and world):
        raise HTTPException(status_code=404, detail="Story, characters or world missing")
 
    script = generate_episode_script(
        create_episode_input(story, characters, world, req.episode_number)
    )
    db.save_episode_script(req.story_uuid, script)
    return script
 
 
@router.get("/episode/{story_uuid}/{episode_number}", response_model=EpisodeScript)
def episode_get(story_uuid: str, episode_number: int):
    script = db.get_episode_script(story_uuid, episode_number)
    if not script:
        raise HTTPException(status_code=404, detail="Episode script not found")
    return script
 
 
@router.get("/episodes/{story_uuid}", response_model=list[EpisodeScript])
def episodes_list(story_uuid: str):
    return db.get_episode_scripts(story_uuid)
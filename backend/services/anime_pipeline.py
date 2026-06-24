import time
from services.neo4j_service import save_story,save_characters,save_world,save_review
from agents.story_agent import generate_story
from agents.character_agent import generate_characters,create_character_input
from agents.world_builder_agent import  generate_world,create_world_input
from agents.critic_agent import generate_critic_review,create_critic_input
from schemas.response import AnimeResponse

def generate_complete_anime(story_input):
    
    # Generate Story
    story_record = generate_story(story_input)
    save_story(story_record)

    # Generate Characters
    character_input = create_character_input(
        story_record
    )

    characters = generate_characters(
        character_input
    )

    save_characters(
    story_record.uuid,
    characters
)
    

    # Generate World
    world_input = create_world_input(
        story_record,
        characters
    )

    world = generate_world(
        world_input
    )
    time.sleep(2)
    save_world(
    story_record.uuid,
    world
)

    # Generate Critic Review
    critic_input = create_critic_input(
        story_record,
        characters,
        world
    )   

    review = generate_critic_review(
        critic_input
    )
    save_review(
    story_record.uuid,
    review
)

    return AnimeResponse(
    story=story_record,
    characters=characters,
    world=world,
    review=review
)
import json
from db.neo4j_client import neo4j_client

from agents.story_agent import StoryRecord, StoryAgentOutput, Episode
from agents.character_agent import CharacterAgentOutput, Character
from agents.world_builder_agent import WorldBuilderOutput, Kingdom, Faction
from agents.critic_agent import CriticAgentOutput
from agents.episode_writer_agent import EpisodeScript, Scene, DialogueLine


def _session():
    return neo4j_client.driver.session()


# ============================================================
# STORY
# ============================================================
def save_story(story: StoryRecord) -> StoryRecord:
    """Insert or update the full story (MERGE on uuid). Lists stored
    natively, episodes serialized as JSON since they are list[object]."""
    query = """
    MERGE (s:Story {uuid:$uuid})
    SET s.title=$title,
        s.genre=$genre,
        s.premise=$premise,
        s.summary=$summary,
        s.protagonist_description=$protagonist_description,
        s.world_description=$world_description,
        s.themes=$themes,
        s.episodes=$episodes
    """
    with _session() as session:
        session.run(
            query,
            uuid=story.uuid,
            title=story.title,
            genre=story.genre,
            premise=story.premise,
            summary=story.summary,
            protagonist_description=story.protagonist_description,
            world_description=story.world_description,
            themes=story.themes,
            episodes=json.dumps([e.model_dump() for e in story.episodes]),
        )
    return story


def get_story(uuid: str) -> StoryRecord | None:
    query = "MATCH (s:Story {uuid:$uuid}) RETURN s"
    with _session() as session:
        rec = session.run(query, uuid=uuid).single()

    if not rec:
        return None

    s = rec["s"]
    return StoryRecord(
        uuid=s["uuid"],
        title=s["title"],
        genre=s["genre"],
        premise=s["premise"],
        summary=s["summary"],
        protagonist_description=s["protagonist_description"],
        world_description=s["world_description"],
        themes=s["themes"],
        episodes=[Episode(**e) for e in json.loads(s["episodes"])],
    )


def update_story(uuid: str, data: StoryAgentOutput) -> StoryRecord:
    """data = edited story fields (no uuid). Re-attach uuid and save."""
    record = StoryRecord(uuid=uuid, **data.model_dump())
    return save_story(record)


# ============================================================
# CHARACTERS
# ============================================================
def _char_props(kind: str, c: Character) -> dict:
    return dict(
        kind=kind,
        name=c.name,
        role=c.role,
        age=c.age,
        appearance=c.appearance,
        personality=c.personality,
        goal=c.goal,
        backstory=c.backstory,
        abilities=c.abilities,
        weaknesses=c.weaknesses,
    )


def save_characters(story_uuid: str, characters: CharacterAgentOutput) -> CharacterAgentOutput:
    """Replace all characters for this story (clear + recreate),
    so the same function works for both generate and edit-save."""
    clear = """
    MATCH (s:Story {uuid:$story_uuid})-[:HAS_CHARACTER]->(c:Character)
    DETACH DELETE c
    """
    create = """
    MATCH (s:Story {uuid:$story_uuid})
    CREATE (c:Character {
        kind:$kind, name:$name, role:$role, age:$age,
        appearance:$appearance, personality:$personality,
        goal:$goal, backstory:$backstory,
        abilities:$abilities, weaknesses:$weaknesses
    })
    CREATE (s)-[:HAS_CHARACTER]->(c)
    """

    rows = [
        ("protagonist", characters.protagonist),
        ("antagonist", characters.antagonist),
        ("mentor", characters.mentor),
    ] + [("supporting", c) for c in characters.supporting_characters]

    with _session() as session:
        session.run(clear, story_uuid=story_uuid)
        for kind, c in rows:
            session.run(create, story_uuid=story_uuid, **_char_props(kind, c))

    return characters


def get_characters(story_uuid: str) -> CharacterAgentOutput | None:
    query = """
    MATCH (s:Story {uuid:$story_uuid})-[:HAS_CHARACTER]->(c:Character)
    RETURN c
    """
    with _session() as session:
        recs = session.run(query, story_uuid=story_uuid).data()

    if not recs:
        return None

    fixed = {"protagonist": None, "antagonist": None, "mentor": None}
    supporting: list[Character] = []

    for r in recs:
        c = r["c"]
        char = Character(
            name=c["name"],
            role=c["role"],
            age=c["age"],
            appearance=c["appearance"],
            personality=c["personality"],
            goal=c["goal"],
            backstory=c["backstory"],
            abilities=c["abilities"],
            weaknesses=c["weaknesses"],
        )
        if c["kind"] in fixed:
            fixed[c["kind"]] = char
        else:
            supporting.append(char)

    return CharacterAgentOutput(
        protagonist=fixed["protagonist"],
        antagonist=fixed["antagonist"],
        mentor=fixed["mentor"],
        supporting_characters=supporting,
    )


# ============================================================
# WORLD
# ============================================================
def save_world(story_uuid: str, world: WorldBuilderOutput) -> WorldBuilderOutput:
    clear = """
    MATCH (s:Story {uuid:$story_uuid})-[:HAS_WORLD]->(w:World)
    DETACH DELETE w
    """
    create = """
    MATCH (s:Story {uuid:$story_uuid})
    CREATE (w:World {
        world_name:$world_name,
        world_description:$world_description,
        magic_system:$magic_system,
        kingdoms:$kingdoms,
        factions:$factions,
        important_locations:$important_locations,
        historical_events:$historical_events,
        social_structure:$social_structure,
        political_structure:$political_structure
    })
    CREATE (s)-[:HAS_WORLD]->(w)
    """
    with _session() as session:
        session.run(clear, story_uuid=story_uuid)
        session.run(
            create,
            story_uuid=story_uuid,
            world_name=world.world_name,
            world_description=world.world_description,
            magic_system=world.magic_system,
            kingdoms=json.dumps([k.model_dump() for k in world.kingdoms]),
            factions=json.dumps([f.model_dump() for f in world.factions]),
            important_locations=world.important_locations,
            historical_events=world.historical_events,
            social_structure=world.social_structure,
            political_structure=world.political_structure,
        )
    return world


def get_world(story_uuid: str) -> WorldBuilderOutput | None:
    query = "MATCH (s:Story {uuid:$story_uuid})-[:HAS_WORLD]->(w:World) RETURN w"
    with _session() as session:
        rec = session.run(query, story_uuid=story_uuid).single()

    if not rec:
        return None

    w = rec["w"]
    return WorldBuilderOutput(
        world_name=w["world_name"],
        world_description=w["world_description"],
        magic_system=w["magic_system"],
        kingdoms=[Kingdom(**k) for k in json.loads(w["kingdoms"])],
        factions=[Faction(**f) for f in json.loads(w["factions"])],
        important_locations=w["important_locations"],
        historical_events=w["historical_events"],
        social_structure=w["social_structure"],
        political_structure=w["political_structure"],
    )


# ============================================================
# REVIEW
# ============================================================
def save_review(story_uuid: str, review: CriticAgentOutput) -> CriticAgentOutput:
    clear = """
    MATCH (s:Story {uuid:$story_uuid})-[:HAS_REVIEW]->(r:Review)
    DETACH DELETE r
    """
    create = """
    MATCH (s:Story {uuid:$story_uuid})
    CREATE (r:Review {
        overall_score:$overall_score,
        story_strengths:$story_strengths,
        plot_holes:$plot_holes,
        character_issues:$character_issues,
        world_building_issues:$world_building_issues,
        power_scaling_issues:$power_scaling_issues,
        improvement_suggestions:$improvement_suggestions,
        final_verdict:$final_verdict
    })
    CREATE (s)-[:HAS_REVIEW]->(r)
    """
    with _session() as session:
        session.run(clear, story_uuid=story_uuid)
        session.run(
            create,
            story_uuid=story_uuid,
            overall_score=review.overall_score,
            story_strengths=review.story_strengths,
            plot_holes=review.plot_holes,
            character_issues=review.character_issues,
            world_building_issues=review.world_building_issues,
            power_scaling_issues=review.power_scaling_issues,
            improvement_suggestions=review.improvement_suggestions,
            final_verdict=review.final_verdict,
        )
    return review


def get_review(story_uuid: str) -> CriticAgentOutput | None:
    query = "MATCH (s:Story {uuid:$story_uuid})-[:HAS_REVIEW]->(r:Review) RETURN r"
    with _session() as session:
        rec = session.run(query, story_uuid=story_uuid).single()

    if not rec:
        return None

    r = rec["r"]
    return CriticAgentOutput(
        overall_score=r["overall_score"],
        story_strengths=r["story_strengths"],
        plot_holes=r["plot_holes"],
        character_issues=r["character_issues"],
        world_building_issues=r["world_building_issues"],
        power_scaling_issues=r["power_scaling_issues"],
        improvement_suggestions=r["improvement_suggestions"],
        final_verdict=r["final_verdict"],
    )
    
def save_episode_script(story_uuid: str, script: EpisodeScript) -> EpisodeScript:
    """One script per (story, episode_number). MERGE so re-write replaces."""
    query = """
    MATCH (s:Story {uuid:$story_uuid})
    MERGE (s)-[:HAS_EPISODE_SCRIPT]->(e:EpisodeScript {episode_number:$episode_number})
    SET e.title=$title,
        e.teaser=$teaser,
        e.cliffhanger=$cliffhanger,
        e.scenes=$scenes
    """
    with _session() as session:
        session.run(
            query,
            story_uuid=story_uuid,
            episode_number=script.episode_number,
            title=script.title,
            teaser=script.teaser,
            cliffhanger=script.cliffhanger,
            scenes=json.dumps([sc.model_dump() for sc in script.scenes]),
        )
    return script
 
 
def _build_script(e) -> EpisodeScript:
    scenes = [
        Scene(
            scene_number=sc["scene_number"],
            location=sc["location"],
            time_of_day=sc["time_of_day"],
            description=sc["description"],
            dialogue=[DialogueLine(**d) for d in sc["dialogue"]],
        )
        for sc in json.loads(e["scenes"])
    ]
    return EpisodeScript(
        episode_number=e["episode_number"],
        title=e["title"],
        teaser=e["teaser"],
        scenes=scenes,
        cliffhanger=e["cliffhanger"],
    )
 
 
def get_episode_script(story_uuid: str, episode_number: int) -> EpisodeScript | None:
    query = """
    MATCH (s:Story {uuid:$story_uuid})-[:HAS_EPISODE_SCRIPT]->(e:EpisodeScript {episode_number:$episode_number})
    RETURN e
    """
    with _session() as session:
        rec = session.run(query, story_uuid=story_uuid, episode_number=episode_number).single()
    if not rec:
        return None
    return _build_script(rec["e"])
 
 
def get_episode_scripts(story_uuid: str) -> list[EpisodeScript]:
    """All written episodes for a story (for listing which are done)."""
    query = """
    MATCH (s:Story {uuid:$story_uuid})-[:HAS_EPISODE_SCRIPT]->(e:EpisodeScript)
    RETURN e ORDER BY e.episode_number
    """
    with _session() as session:
        recs = session.run(query, story_uuid=story_uuid).data()
    return [_build_script(r["e"]) for r in recs]
 
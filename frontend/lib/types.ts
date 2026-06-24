// Mirrors the backend Pydantic models exactly.

export interface Episode {
  episode_number: number;
  title: string;
  synopsis: string;
}

export interface Story {
  uuid: string;
  title: string;
  genre: string;
  premise: string;
  summary: string;
  protagonist_description: string;
  world_description: string;
  themes: string[];
  episodes: Episode[];
}

// PUT /story/{uuid} body = StoryAgentOutput (everything except uuid)
export type StoryUpdate = Omit<Story, "uuid">;

export interface Character {
  name: string;
  role: string;
  age: string;
  appearance: string;
  personality: string;
  goal: string;
  backstory: string;
  abilities: string[];
  weaknesses: string[];
}

export interface Characters {
  protagonist: Character;
  antagonist: Character;
  mentor: Character;
  supporting_characters: Character[];
}

export interface Kingdom {
  name: string;
  description: string;
  ruler: string;
}

export interface Faction {
  name: string;
  goal: string;
}

export interface World {
  world_name: string;
  world_description: string;
  magic_system: string;
  kingdoms: Kingdom[];
  factions: Faction[];
  important_locations: string[];
  historical_events: string[];
  social_structure: string;
  political_structure: string;
}

export interface Review {
  overall_score: number;
  story_strengths: string[];
  plot_holes: string[];
  character_issues: string[];
  world_building_issues: string[];
  power_scaling_issues: string[];
  improvement_suggestions: string[];
  final_verdict: string;
}

export interface DialogueLine {
  character: string;
  action: string;
  line: string;
}

export interface Scene {
  scene_number: number;
  location: string;
  time_of_day: string;
  description: string;
  dialogue: DialogueLine[];
}

export interface EpisodeScript {
  episode_number: number;
  title: string;
  teaser: string;
  scenes: Scene[];
  cliffhanger: string;
}
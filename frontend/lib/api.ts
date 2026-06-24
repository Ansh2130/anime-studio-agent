import axios from "axios";
import type {
  Story,
  StoryUpdate,
  Characters,
  World,
  Review,
  EpisodeScript,
} from "./types";

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000",
  headers: { "Content-Type": "application/json" },
});

// ---------- STORY ----------
export const generateStory = (p: {
  story_idea: string;
  genre: string;
  num_episodes: number;
}) => api.post<Story>("/story/generate", p).then((r) => r.data);

export const getStory = (uuid: string) =>
  api.get<Story>(`/story/${uuid}`).then((r) => r.data);

export const updateStory = (uuid: string, body: StoryUpdate) =>
  api.put<Story>(`/story/${uuid}`, body).then((r) => r.data);

// ---------- CHARACTERS ----------
export const generateCharacters = (story_uuid: string) =>
  api.post<Characters>("/characters/generate", { story_uuid }).then((r) => r.data);

export const getCharacters = (story_uuid: string) =>
  api.get<Characters>(`/characters/${story_uuid}`).then((r) => r.data);

export const updateCharacters = (story_uuid: string, body: Characters) =>
  api.put<Characters>(`/characters/${story_uuid}`, body).then((r) => r.data);

// ---------- WORLD ----------
export const generateWorld = (story_uuid: string) =>
  api.post<World>("/world/generate", { story_uuid }).then((r) => r.data);

export const getWorld = (story_uuid: string) =>
  api.get<World>(`/world/${story_uuid}`).then((r) => r.data);

export const updateWorld = (story_uuid: string, body: World) =>
  api.put<World>(`/world/${story_uuid}`, body).then((r) => r.data);

// ---------- CRITIC ----------
export const generateCritic = (story_uuid: string) =>
  api.post<Review>("/critic/generate", { story_uuid }).then((r) => r.data);

export const getCritic = (story_uuid: string) =>
  api.get<Review>(`/critic/${story_uuid}`).then((r) => r.data);

// ---------- EPISODE SCRIPTS ----------
export const generateEpisode = (story_uuid: string, episode_number: number) =>
  api
    .post<EpisodeScript>("/episode/generate", { story_uuid, episode_number })
    .then((r) => r.data);

export const getEpisode = (story_uuid: string, episode_number: number) =>
  api
    .get<EpisodeScript>(`/episode/${story_uuid}/${episode_number}`)
    .then((r) => r.data);

export const getEpisodes = (story_uuid: string) =>
  api.get<EpisodeScript[]>(`/episodes/${story_uuid}`).then((r) => r.data);

export default api;
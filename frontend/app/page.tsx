"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { AnimatedBackground } from "@/components/animated-background";
import { Field, ListEditor, Panel, clean } from "@/components/form-bits";
import { EpisodesStep } from "@/components/episodes-step";
import * as api from "@/lib/api";
import type {
  Story,
  Characters,
  Character,
  World,
  Review,
} from "@/lib/types";

const STEPS = ["Story", "Cast", "World", "Episodes", "Critic"];
const ACCENT = "#FF3D68";

export default function Page() {
  const [step, setStep] = useState(0);
  const [story, setStory] = useState<Story | null>(null);
  const [characters, setCharacters] = useState<Characters | null>(null);
  const [world, setWorld] = useState<World | null>(null);
  const [review, setReview] = useState<Review | null>(null);

  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  async function run<T>(fn: () => Promise<T>, after: (v: T) => void) {
    setBusy(true);
    setErr(null);
    try {
      after(await fn());
    } catch (e: any) {
      setErr(
        e?.response?.data?.detail ||
          e?.message ||
          "Something broke. Check the API is running and NEXT_PUBLIC_API_URL is set."
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <AnimatedBackground />

      <main className="min-h-screen text-white">
        <div className="mx-auto max-w-3xl px-5 py-10">
          {/* header */}
          <div className="flex items-center gap-3 mb-8">
            <span
              className="font-mono text-[12px] tracking-[0.3em] uppercase px-2.5 py-1 rounded-md border"
              style={{ color: ACCENT, borderColor: ACCENT }}
            >
              アニメ / STUDIO
            </span>
            <span className="text-white/40 text-xs tracking-widest uppercase">
              Idea to anime, in five steps
            </span>
          </div>

          {/* hero — only on the opening screen */}
          {step === 0 && !story && (
            <div className="mb-10">
              <div className="font-mono text-[11px] tracking-[0.22em] uppercase text-[#54E6E6] mb-4">
                Story · Cast · World · Episodes · Critic
              </div>
              <h1 className="text-4xl sm:text-5xl font-extrabold leading-[1.05] tracking-tight">
                One idea in.
                <br />
                <span style={{ color: ACCENT }}>A whole anime</span> out.
              </h1>
              <p className="text-white/60 mt-4 max-w-xl text-[15px]">
                Pitch a premise, pick a genre. AI agents write the season, cast
                the characters, build the world, script every episode, and hand
                it to a ruthless critic — and you can edit every step.
              </p>
            </div>
          )}

          {/* stepper */}
          <div className="flex items-center gap-2 mb-10">
            {STEPS.map((s, i) => (
              <div key={s} className="flex items-center gap-2 flex-1">
                <button
                  onClick={() => i <= maxReached(story, characters, world) && setStep(i)}
                  className="flex items-center gap-2"
                >
                  <span
                    className="grid place-items-center w-7 h-7 rounded-full text-xs font-bold border transition"
                    style={
                      i === step
                        ? { background: ACCENT, borderColor: ACCENT, color: "#fff" }
                        : { borderColor: "rgba(255,255,255,.2)", color: "rgba(255,255,255,.6)" }
                    }
                  >
                    {i + 1}
                  </span>
                  <span
                    className={`text-sm ${i === step ? "text-white" : "text-white/45"}`}
                  >
                    {s}
                  </span>
                </button>
                {i < STEPS.length - 1 && (
                  <div className="flex-1 h-px bg-white/10" />
                )}
              </div>
            ))}
          </div>

          {err && (
            <div
              className="mb-6 rounded-lg border px-4 py-3 text-sm"
              style={{ borderColor: ACCENT, background: "rgba(255,61,104,.12)" }}
            >
              {err}
            </div>
          )}

          {step === 0 && (
            <StoryStep
              story={story}
              setStory={setStory}
              busy={busy}
              run={run}
              onNext={() => setStep(1)}
            />
          )}
          {step === 1 && story && (
            <CharactersStep
              storyUuid={story.uuid}
              characters={characters}
              setCharacters={setCharacters}
              busy={busy}
              run={run}
              onNext={() => setStep(2)}
            />
          )}
          {step === 2 && story && (
            <WorldStep
              storyUuid={story.uuid}
              world={world}
              setWorld={setWorld}
              busy={busy}
              run={run}
              onNext={() => setStep(3)}
            />
          )}
          {step === 3 && story && (
            <EpisodesStep
              story={story}
              busy={busy}
              run={run}
              onNext={() => setStep(4)}
            />
          )}
          {step === 4 && story && (
            <CriticStep
              storyUuid={story.uuid}
              review={review}
              setReview={setReview}
              busy={busy}
              run={run}
            />
          )}
        </div>
      </main>
    </>
  );
}

function maxReached(s: Story | null, c: Characters | null, w: World | null) {
  if (w) return 4;
  if (c) return 2;
  if (s) return 1;
  return 0;
}

/* ============================================================ STORY */
function StoryStep({
  story,
  setStory,
  busy,
  run,
  onNext,
}: {
  story: Story | null;
  setStory: (s: Story) => void;
  busy: boolean;
  run: <T>(fn: () => Promise<T>, after: (v: T) => void) => void;
  onNext: () => void;
}) {
  const [idea, setIdea] = useState(
    "A weak student is reincarnated into a world ruled by dragons"
  );
  const [genre, setGenre] = useState("Isekai");
  const [eps, setEps] = useState(12);

  if (!story) {
    return (
      <Panel>
        <Field label="Story idea" value={idea} onChange={setIdea} textarea />
        <div className="grid grid-cols-2 gap-4">
          <Field label="Genre" value={genre} onChange={setGenre} />
          <label className="block mb-4">
            <span className="block text-[11px] font-mono uppercase tracking-[0.16em] text-white/40 mb-1.5">
              Episodes
            </span>
            <input
              type="number"
              value={eps}
              min={1}
              max={26}
              onChange={(e) => setEps(parseInt(e.target.value) || 12)}
              className="w-full rounded-md bg-black/40 border border-white/15 px-3 py-2 text-white"
            />
          </label>
        </div>
        <Button
          disabled={busy}
          onClick={() =>
            run(
              () =>
                api.generateStory({
                  story_idea: idea,
                  genre,
                  num_episodes: eps,
                }),
              setStory
            )
          }
          className="w-full"
          style={{ background: ACCENT }}
        >
          {busy ? "Drafting the season…" : "Generate my season →"}
        </Button>
      </Panel>
    );
  }

  const upd = (patch: Partial<Story>) => setStory({ ...story, ...patch });

  const save = () =>
    run(
      () =>
        api.updateStory(story.uuid, {
          title: story.title,
          genre: story.genre,
          premise: story.premise,
          summary: story.summary,
          protagonist_description: story.protagonist_description,
          world_description: story.world_description,
          themes: clean(story.themes),
          episodes: story.episodes,
        }),
      (s) => {
        setStory(s);
        onNext();
      }
    );

  return (
    <Panel>
      <p className="text-sm text-white/55 mb-5">
        Here&apos;s your season. Edit anything that feels off, then lock it in.
      </p>
      <Field label="Title" value={story.title} onChange={(v) => upd({ title: v })} />
      <Field label="Genre" value={story.genre} onChange={(v) => upd({ genre: v })} />
      <Field label="Premise" value={story.premise} onChange={(v) => upd({ premise: v })} textarea />
      <Field label="Summary" value={story.summary} onChange={(v) => upd({ summary: v })} textarea rows={4} />
      <Field
        label="Protagonist description"
        value={story.protagonist_description}
        onChange={(v) => upd({ protagonist_description: v })}
        textarea
      />
      <Field
        label="World description"
        value={story.world_description}
        onChange={(v) => upd({ world_description: v })}
        textarea
      />
      <ListEditor label="Themes" items={story.themes} onChange={(v) => upd({ themes: v })} />

      <div className="text-[11px] font-mono uppercase tracking-[0.16em] text-white/40 mb-2 mt-2">
        Episodes
      </div>
      {story.episodes.map((ep, i) => (
        <div key={i} className="mb-3 rounded-lg border border-white/10 p-3">
          <div className="flex gap-3 items-center mb-2">
            <span className="font-mono text-xs" style={{ color: ACCENT }}>
              EP {ep.episode_number}
            </span>
            <input
              value={ep.title}
              onChange={(e) => {
                const episodes = [...story.episodes];
                episodes[i] = { ...ep, title: e.target.value };
                upd({ episodes });
              }}
              className="flex-1 bg-transparent border-b border-white/15 text-sm py-1 focus:outline-none"
            />
          </div>
          <textarea
            value={ep.synopsis}
            rows={2}
            onChange={(e) => {
              const episodes = [...story.episodes];
              episodes[i] = { ...ep, synopsis: e.target.value };
              upd({ episodes });
            }}
            className="w-full bg-black/30 border border-white/10 rounded p-2 text-sm text-white/80"
          />
        </div>
      ))}

      <div className="flex gap-3 mt-4">
        <Button
          variant="outline"
          disabled={busy}
          onClick={() =>
            run(() => api.updateStory(story.uuid, { ...story } as any), setStory)
          }
          className="border-white/20 bg-transparent"
        >
          Save changes
        </Button>
        <Button disabled={busy} onClick={save} className="flex-1" style={{ background: ACCENT }}>
          {busy ? "Saving…" : "Save & cast the characters →"}
        </Button>
      </div>
    </Panel>
  );
}

/* ============================================================ CHARACTERS */
function CharactersStep({
  storyUuid,
  characters,
  setCharacters,
  busy,
  run,
  onNext,
}: {
  storyUuid: string;
  characters: Characters | null;
  setCharacters: (c: Characters) => void;
  busy: boolean;
  run: <T>(fn: () => Promise<T>, after: (v: T) => void) => void;
  onNext: () => void;
}) {
  if (!characters) {
    return (
      <Panel className="text-center py-10">
        <p className="text-white/60 mb-5 text-sm">
          Time to meet the cast — the hero, the villain, the mentor, and the
          supporting crew, all drawn from your story.
        </p>
        <Button
          disabled={busy}
          onClick={() => run(() => api.generateCharacters(storyUuid), setCharacters)}
          style={{ background: ACCENT }}
        >
          {busy ? "Casting the characters…" : "Generate the cast →"}
        </Button>
      </Panel>
    );
  }

  const setOne = (key: keyof Characters, c: Character) =>
    setCharacters({ ...characters, [key]: c });

  const save = () =>
    run(
      () => api.updateCharacters(storyUuid, characters),
      (c) => {
        setCharacters(c);
        onNext();
      }
    );

  return (
    <div className="space-y-4">
      <CharacterEditor label="Protagonist" lead c={characters.protagonist} onChange={(c) => setOne("protagonist", c)} />
      <CharacterEditor label="Antagonist" lead c={characters.antagonist} onChange={(c) => setOne("antagonist", c)} />
      <CharacterEditor label="Mentor" c={characters.mentor} onChange={(c) => setOne("mentor", c)} />
      {characters.supporting_characters.map((c, i) => (
        <CharacterEditor
          key={i}
          label={`Supporting ${i + 1}`}
          c={c}
          onChange={(nc) => {
            const arr = [...characters.supporting_characters];
            arr[i] = nc;
            setCharacters({ ...characters, supporting_characters: arr });
          }}
        />
      ))}
      <Button disabled={busy} onClick={save} className="w-full" style={{ background: ACCENT }}>
        {busy ? "Saving…" : "Save the cast & build the world →"}
      </Button>
    </div>
  );
}

function CharacterEditor({
  label,
  c,
  onChange,
  lead,
}: {
  label: string;
  c: Character;
  onChange: (c: Character) => void;
  lead?: boolean;
}) {
  const upd = (patch: Partial<Character>) => onChange({ ...c, ...patch });
  return (
    <Panel className={lead ? "border-[#FF3D68]/40" : ""}>
      <div className="flex items-center gap-2 mb-3">
        <Badge style={{ background: lead ? ACCENT : "rgba(255,255,255,.1)" }}>{label}</Badge>
      </div>
      <div className="grid grid-cols-2 gap-3">
        <Field label="Name" value={c.name} onChange={(v) => upd({ name: v })} />
        <Field label="Age" value={c.age} onChange={(v) => upd({ age: v })} />
      </div>
      <Field label="Role" value={c.role} onChange={(v) => upd({ role: v })} />
      <Field label="Appearance" value={c.appearance} onChange={(v) => upd({ appearance: v })} textarea rows={2} />
      <Field label="Personality" value={c.personality} onChange={(v) => upd({ personality: v })} textarea rows={2} />
      <Field label="Goal" value={c.goal} onChange={(v) => upd({ goal: v })} textarea rows={2} />
      <Field label="Backstory" value={c.backstory} onChange={(v) => upd({ backstory: v })} textarea rows={3} />
      <ListEditor label="Abilities" items={c.abilities} onChange={(v) => upd({ abilities: v })} />
      <ListEditor label="Weaknesses" items={c.weaknesses} onChange={(v) => upd({ weaknesses: v })} />
    </Panel>
  );
}

/* ============================================================ WORLD */
function WorldStep({
  storyUuid,
  world,
  setWorld,
  busy,
  run,
  onNext,
}: {
  storyUuid: string;
  world: World | null;
  setWorld: (w: World) => void;
  busy: boolean;
  run: <T>(fn: () => Promise<T>, after: (v: T) => void) => void;
  onNext: () => void;
}) {
  if (!world) {
    return (
      <Panel className="text-center py-10">
        <p className="text-white/60 mb-5 text-sm">
          Now the stage — a world with its own magic, kingdoms, and factions,
          built to fit your story and cast.
        </p>
        <Button
          disabled={busy}
          onClick={() => run(() => api.generateWorld(storyUuid), setWorld)}
          style={{ background: ACCENT }}
        >
          {busy ? "Building the world…" : "Generate the world →"}
        </Button>
      </Panel>
    );
  }

  const upd = (patch: Partial<World>) => setWorld({ ...world, ...patch });

  const save = () =>
    run(
      () =>
        api.updateWorld(storyUuid, {
          ...world,
          important_locations: clean(world.important_locations),
          historical_events: clean(world.historical_events),
        }),
      (w) => {
        setWorld(w);
        onNext();
      }
    );

  return (
    <Panel>
      <Field label="World name" value={world.world_name} onChange={(v) => upd({ world_name: v })} />
      <Field label="World description" value={world.world_description} onChange={(v) => upd({ world_description: v })} textarea rows={4} />
      <Field label="Magic system" value={world.magic_system} onChange={(v) => upd({ magic_system: v })} textarea rows={3} />

      <div className="text-[11px] font-mono uppercase tracking-[0.16em] text-white/40 mb-2 mt-2">Kingdoms</div>
      {world.kingdoms.map((k, i) => (
        <div key={i} className="mb-3 rounded-lg border border-white/10 p-3 space-y-2">
          <input value={k.name} placeholder="Name" onChange={(e) => { const a=[...world.kingdoms]; a[i]={...k,name:e.target.value}; upd({kingdoms:a}); }} className="w-full bg-transparent border-b border-white/15 text-sm py-1 focus:outline-none" />
          <textarea value={k.description} rows={2} placeholder="Description" onChange={(e) => { const a=[...world.kingdoms]; a[i]={...k,description:e.target.value}; upd({kingdoms:a}); }} className="w-full bg-black/30 border border-white/10 rounded p-2 text-sm" />
          <input value={k.ruler} placeholder="Ruler" onChange={(e) => { const a=[...world.kingdoms]; a[i]={...k,ruler:e.target.value}; upd({kingdoms:a}); }} className="w-full bg-transparent border-b border-white/15 text-sm py-1 focus:outline-none" />
        </div>
      ))}

      <div className="text-[11px] font-mono uppercase tracking-[0.16em] text-white/40 mb-2 mt-2">Factions</div>
      {world.factions.map((f, i) => (
        <div key={i} className="mb-3 rounded-lg border border-white/10 p-3 space-y-2">
          <input value={f.name} placeholder="Name" onChange={(e) => { const a=[...world.factions]; a[i]={...f,name:e.target.value}; upd({factions:a}); }} className="w-full bg-transparent border-b border-white/15 text-sm py-1 focus:outline-none" />
          <textarea value={f.goal} rows={2} placeholder="Goal" onChange={(e) => { const a=[...world.factions]; a[i]={...f,goal:e.target.value}; upd({factions:a}); }} className="w-full bg-black/30 border border-white/10 rounded p-2 text-sm" />
        </div>
      ))}

      <ListEditor label="Important locations" items={world.important_locations} onChange={(v) => upd({ important_locations: v })} />
      <ListEditor label="Historical events" items={world.historical_events} onChange={(v) => upd({ historical_events: v })} />
      <Field label="Social structure" value={world.social_structure} onChange={(v) => upd({ social_structure: v })} textarea rows={2} />
      <Field label="Political structure" value={world.political_structure} onChange={(v) => upd({ political_structure: v })} textarea rows={2} />

      <Button disabled={busy} onClick={save} className="w-full mt-2" style={{ background: ACCENT }}>
        {busy ? "Saving…" : "Save the world & write the episodes →"}
      </Button>
    </Panel>
  );
}

/* ============================================================ CRITIC */
function CriticStep({
  storyUuid,
  review,
  setReview,
  busy,
  run,
}: {
  storyUuid: string;
  review: Review | null;
  setReview: (r: Review) => void;
  busy: boolean;
  run: <T>(fn: () => Promise<T>, after: (v: T) => void) => void;
}) {
  if (!review) {
    return (
      <Panel className="text-center py-10">
        <p className="text-white/60 mb-5 text-sm">
          The final verdict. Our critic reviews the whole project — story, cast,
          and world — and scores it out of 10. Brace yourself.
        </p>
        <Button
          disabled={busy}
          onClick={() => run(() => api.generateCritic(storyUuid), setReview)}
          style={{ background: ACCENT }}
        >
          {busy ? "Calling the critic…" : "Get the review →"}
        </Button>
      </Panel>
    );
  }

  const score = Math.max(0, Math.min(10, review.overall_score));

  const Block = ({ title, items, color }: { title: string; items: string[]; color: string }) =>
    items.length ? (
      <Panel className="mb-3">
        <div className="font-mono text-xs uppercase tracking-wider mb-2" style={{ color }}>
          {title}
        </div>
        <ul className="space-y-1.5">
          {items.map((x, i) => (
            <li key={i} className="text-sm text-white/70 pl-4 relative">
              <span className="absolute left-0 text-white/40">›</span>
              {x}
            </li>
          ))}
        </ul>
      </Panel>
    ) : null;

  return (
    <div>
      <Panel className="flex items-center gap-6 mb-4">
        <div className="text-center">
          <div className="text-5xl font-extrabold" style={{ color: ACCENT }}>
            {score}
          </div>
          <div className="font-mono text-[10px] tracking-widest text-white/40 uppercase">
            / 10
          </div>
        </div>
        <p className="text-sm text-white/75">{review.final_verdict}</p>
      </Panel>

      <Block title="Strengths" items={review.story_strengths} color="#54E6E6" />
      <Block title="Plot holes" items={review.plot_holes} color={ACCENT} />
      <Block title="Character issues" items={review.character_issues} color={ACCENT} />
      <Block title="World-building issues" items={review.world_building_issues} color={ACCENT} />
      <Block title="Power-scaling issues" items={review.power_scaling_issues} color={ACCENT} />
      <Block title="Suggestions" items={review.improvement_suggestions} color="#FFC857" />
    </div>
  );
}
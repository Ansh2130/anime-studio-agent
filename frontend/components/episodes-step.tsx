"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Panel } from "@/components/form-bits";
import * as api from "@/lib/api";
import type { Story, EpisodeScript } from "@/lib/types";

const ACCENT = "#FF3D68";

export function EpisodesStep({
  story,
  busy,
  run,
  onNext,
}: {
  story: Story;
  busy: boolean;
  run: <T>(fn: () => Promise<T>, after: (v: T) => void) => void;
  onNext: () => void;
}) {
  // episode_number -> script
  const [scripts, setScripts] = useState<Record<number, EpisodeScript>>({});
  const [open, setOpen] = useState<number | null>(null);
  const [writingNum, setWritingNum] = useState<number | null>(null);

  const write = (epNum: number) => {
    setWritingNum(epNum);
    run(
      () => api.generateEpisode(story.uuid, epNum),
      (script) => {
        setScripts((s) => ({ ...s, [epNum]: script }));
        setOpen(epNum);
        setWritingNum(null);
      }
    );
  };

  return (
    <div className="space-y-3">
      <p className="text-sm text-white/55 mb-2">
        This is where planning turns into a script. Pick any episode and write
        it out in full — scenes, stage directions, and dialogue.
      </p>

      {story.episodes.map((ep) => {
        const script = scripts[ep.episode_number];
        const isOpen = open === ep.episode_number;
        const isWriting = writingNum === ep.episode_number;
        return (
          <Panel key={ep.episode_number} className="p-4">
            <div className="flex items-start gap-3">
              <span className="font-mono text-xs mt-1" style={{ color: ACCENT }}>
                EP {ep.episode_number}
              </span>
              <div className="flex-1">
                <div className="font-semibold">{ep.title}</div>
                <p className="text-sm text-white/50 mt-0.5">{ep.synopsis}</p>
              </div>
              <Button
                size="sm"
                disabled={busy}
                onClick={() =>
                  script ? setOpen(isOpen ? null : ep.episode_number) : write(ep.episode_number)
                }
                style={script ? undefined : { background: ACCENT }}
                variant={script ? "outline" : "default"}
                className={script ? "border-white/20 bg-transparent" : ""}
              >
                {isWriting
                  ? "Writing…"
                  : script
                  ? isOpen
                    ? "Hide"
                    : "View script"
                  : "Write this episode"}
              </Button>
            </div>

            {script && isOpen && <ScriptView script={script} onRewrite={() => write(ep.episode_number)} busy={busy} />}
          </Panel>
        );
      })}

      <Button onClick={onNext} className="w-full mt-2" style={{ background: ACCENT }}>
        Continue to the critic →
      </Button>
    </div>
  );
}

function ScriptView({
  script,
  onRewrite,
  busy,
}: {
  script: EpisodeScript;
  onRewrite: () => void;
  busy: boolean;
}) {
  return (
    <div className="mt-4 pt-4 border-t border-white/10 space-y-4">
      <div>
        <div className="font-mono text-[10px] uppercase tracking-widest text-[#54E6E6] mb-1">
          Cold open
        </div>
        <p className="text-sm text-white/80 italic">{script.teaser}</p>
      </div>

      {script.scenes.map((sc) => (
        <div key={sc.scene_number} className="rounded-lg bg-black/30 border border-white/10 p-3">
          <div className="font-mono text-[11px] uppercase tracking-wider text-white/45 mb-1">
            Scene {sc.scene_number} · {sc.location} · {sc.time_of_day}
          </div>
          <p className="text-sm text-white/65 mb-2">{sc.description}</p>
          <div className="space-y-1.5">
            {sc.dialogue.map((d, i) => (
              <div key={i} className="text-sm">
                <span className="font-semibold" style={{ color: ACCENT }}>
                  {d.character}
                </span>
                {d.action && <span className="text-white/40 italic"> ({d.action})</span>}
                <span className="text-white/85">: {d.line}</span>
              </div>
            ))}
          </div>
        </div>
      ))}

      <div>
        <div className="font-mono text-[10px] uppercase tracking-widest text-[#FFC857] mb-1">
          Cliffhanger
        </div>
        <p className="text-sm text-white/80 italic">{script.cliffhanger}</p>
      </div>

      <Button
        size="sm"
        variant="outline"
        disabled={busy}
        onClick={onRewrite}
        className="border-white/20 bg-transparent"
      >
        Re-write this episode
      </Button>
    </div>
  );
}
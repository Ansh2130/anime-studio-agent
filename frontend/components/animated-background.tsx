"use client";

/**
 * Apna moving video background.
 * Apni video file `public/bg.mp4` pe rakh de (ya src prop change kar de).
 * Optional poster image (first-frame fallback) `public/bg-poster.jpg`.
 *
 * Notes:
 * - autoPlay tabhi chalega jab `muted` ho (browser rule).
 * - object-cover poora screen bhar deta hai bina stretch kiye.
 * - upar overlay diya hai taaki text readable rahe.
 */
export function AnimatedBackground({
  src = "/bg.mp4",
  poster = "/bg-poster.jpg",
}: {
  src?: string;
  poster?: string;
}) {
  return (
    <div className="fixed inset-0 -z-10 overflow-hidden bg-black">
      <video
        className="h-full w-full object-cover"
        autoPlay
        muted
        loop
        playsInline
        preload="auto"
        poster={poster}
      >
        <source src={src} type="video/mp4" />
      </video>

      {/* readability overlays */}
      <div className="absolute inset-0 bg-black/60" />
      <div className="absolute inset-0 bg-gradient-to-b from-black/30 via-transparent to-black/85" />
      <div className="absolute inset-0 bg-[radial-gradient(700px_360px_at_80%_-5%,rgba(255,61,104,0.18),transparent_60%)]" />
    </div>
  );
}
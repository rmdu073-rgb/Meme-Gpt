import { useState, useEffect, type CSSProperties } from "react";
import { Icon } from "./Icon";

export interface MemeMediaProps {
  meme: Record<string, any>;
  selectedFormat?: "gif" | "image" | "video" | "webp";
  alt?: string;
  className?: string;
  style?: CSSProperties;
  fallbackHeight?: string | number;
}

export function collectMediaCandidates(
  meme: Record<string, any>,
  selectedFormat: "gif" | "image" | "video" | "webp" = "image"
): string[] {
  const candidates = [
    meme?.formats?.[selectedFormat],
    selectedFormat === "video" ? meme?.videoRef || meme?.mp4_url : undefined,
    selectedFormat === "gif" ? meme?.gifRef || meme?.gif_url : undefined,
    meme?.formats?.image,
    meme?.formats?.gif,
    meme?.preview_url,
    meme?.imageRef,
    meme?.image_url,
    meme?.gifRef,
    meme?.gif_url,
    meme?.videoRef,
    meme?.mp4_url,
    meme?.thumb_url,
    meme?.thumbUrl,
    meme?.webp_url,
  ].filter((u): u is string => typeof u === "string" && u.trim().length > 0);

  return Array.from(new Set(candidates));
}

export function MemeMedia({
  meme,
  selectedFormat = "image",
  alt,
  className,
  style,
  fallbackHeight = "180px",
}: MemeMediaProps) {
  const [mediaIndex, setMediaIndex] = useState(0);
  const candidates = collectMediaCandidates(meme, selectedFormat);

  useEffect(() => {
    setMediaIndex(0);
  }, [meme?.id, selectedFormat]);

  const mediaUrl = mediaIndex < candidates.length ? candidates[mediaIndex] : undefined;
  const isVideoMedia =
    Boolean(mediaUrl) &&
    (/\.(mp4|webm|mov)(\?.*)?$/i.test(mediaUrl!) ||
      (selectedFormat === "video" && mediaUrl === (meme?.formats?.video || meme?.videoRef || meme?.mp4_url)));

  const label = alt || meme?.alt_text || meme?.name || "Meme preview";

  if (!mediaUrl) {
    return (
      <div
        role="img"
        aria-label={label}
        style={{
          width: "100%",
          minHeight: fallbackHeight,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: "8px",
          padding: "20px",
          textAlign: "center",
          backgroundColor: "var(--bg-input)",
          borderRadius: "var(--radius-sm)",
          border: "1px dashed var(--border)",
          color: "var(--text-secondary)",
        }}
      >
        <Icon name="image" size={24} color="var(--brand-gold)" />
        <span style={{ fontWeight: 700, fontSize: "0.9rem", color: "var(--text-primary)" }}>
          {meme?.name || "Meme Template"}
        </span>
        {meme?.dialogue && (
          <span style={{ fontSize: "0.78rem", color: "var(--text-muted)", maxWidth: "260px" }}>
            "{meme.dialogue}"
          </span>
        )}
      </div>
    );
  }

  if (isVideoMedia) {
    return (
      <video
        src={mediaUrl}
        controls
        muted
        loop
        playsInline
        autoPlay
        aria-label={label}
        className={className}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "contain",
          borderRadius: "var(--radius-sm)",
          ...style,
        }}
        onError={() => setMediaIndex((prev) => prev + 1)}
      />
    );
  }

  return (
    <img
      src={mediaUrl}
      alt={label}
      loading="lazy"
      decoding="async"
      className={className}
      style={style}
      onError={() => setMediaIndex((prev) => prev + 1)}
    />
  );
}

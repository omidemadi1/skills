#!/usr/bin/env bash
set -euo pipefail

# Video Preprocessor for video-script-analyzer
# Optimized for short-form creator breakdowns (e.g., 60-90s vertical Reels/Shorts)
# that rapidly switch between talking-head segments, split-screen view-count
# comparisons, text overlays/diagrams, and step-by-step visual case studies.
#
# Usage:
#   ./preprocess_video.sh <path-to-video> [output-dir] [fps|scene]
# Examples:
#   ./preprocess_video.sh video_1.mp4                   # Default: 0.5 fps (1 frame every 2s)
#   ./preprocess_video.sh video_1.mp4 ./out 0.5         # Custom output dir, 0.5 fps
#   ./preprocess_video.sh video_1.mp4 ./out scene       # Scene-change detection mode

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <path-to-video> [output-dir] [fps|scene]"
  exit 1
fi

VIDEO_PATH="$1"
if [[ ! -f "$VIDEO_PATH" ]]; then
  echo "Error: File not found: $VIDEO_PATH" >&2
  exit 1
fi

BASENAME="$(basename "$VIDEO_PATH")"
STEM="${BASENAME%.*}"
OUT_DIR="${2:-./${STEM}_extracted}"
MODE="${3:-0.5}"  # Default: 0.5 fps (1 frame every 2 seconds) to catch rapid case-study cuts

mkdir -p "$OUT_DIR/frames"

echo "[1/3] Extracting 16kHz mono audio for transcription..."
ffmpeg -y -i "$VIDEO_PATH" \
  -vn -acodec pcm_s16le -ar 16000 -ac 1 \
  "$OUT_DIR/audio.wav" \
  -loglevel error

if [[ "$MODE" == "scene" ]]; then
  echo "[2/3] Extracting frames on scene changes (threshold=0.25, max width 640px)..."
  ffmpeg -y -i "$VIDEO_PATH" \
    -vf "select='gt(scene,0.25)',scale='min(640,iw)':-2" \
    -vsync vfr \
    -q:v 6 \
    "$OUT_DIR/frames/frame_%03d.jpg" \
    -loglevel error
else
  echo "[2/3] Extracting key frames (${MODE} fps, max width 640px, JPEG)..."
  ffmpeg -y -i "$VIDEO_PATH" \
    -vf "fps=${MODE},scale='min(640,iw)':-2" \
    -q:v 6 \
    "$OUT_DIR/frames/frame_%03d.jpg" \
    -loglevel error
fi

echo "[3/3] Checking for Whisper CLI to generate transcript..."
if command -v whisper >/dev/null 2>&1; then
  echo "Running Whisper (base model)..."
  whisper "$OUT_DIR/audio.wav" \
    --model base \
    --output_format txt \
    --output_dir "$OUT_DIR" \
    >/dev/null 2>&1 || echo "Warning: Whisper failed; audio.wav is still saved."
elif command -v faster-whisper >/dev/null 2>&1; then
  echo "faster-whisper detected; run it manually on $OUT_DIR/audio.wav if needed."
else
  echo "Note: 'whisper' not found in PATH. Audio saved to $OUT_DIR/audio.wav."
  echo "Tip: Install openai-whisper or transcribe audio.wav locally to get transcript.txt."
fi

FRAME_COUNT="$(find "$OUT_DIR/frames" -name '*.jpg' | wc -l | tr -d ' ')"
echo ""
echo "Done! Lightweight assets saved in: $OUT_DIR"
echo "  - Audio:  $OUT_DIR/audio.wav"
echo "  - Frames: $OUT_DIR/frames/ (${FRAME_COUNT} images)"
if [[ -f "$OUT_DIR/audio.txt" ]]; then
  echo "  - Transcript: $OUT_DIR/audio.txt"
fi

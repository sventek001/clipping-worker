import os
import subprocess
import sys


def run_command(cmd):
    print(f"Executing: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)


def main():
    if len(sys.argv) < 5:
        print(
            "Usage: python3 clip.py <video_url> <start_time> <duration_sec>"
            " <output_filename>"
        )
        sys.exit(1)

    video_url = sys.argv[1]
    start_time = sys.argv[2]  # Format: HH:MM:SS or seconds
    duration = sys.argv[3]  # Format: seconds (e.g., "45")
    output_file = sys.argv[4]
    source_file = "raw_source.mp4"

    # 1. Download highest quality MP4 stream (avoids re-muxing WebM/AV1 issues)
    if not os.path.exists(source_file):
        yt_cmd = [
            "yt-dlp",
            "-f",
            "bestvideo[ext=mp4][height<=1080]+bestaudio[ext=m4a]/best[ext=mp4]/best",
            "--merge-output-format",
            "mp4",
            "-o",
            source_file,
            video_url,
        ]
        run_command(yt_cmd)

    # 2. Cut segment and crop to 9:16 vertical (1080x1920)
    # Placing -ss before -i performs fast keyframe seeking
    ffmpeg_cmd = [
        "ffmpeg",
        "-y",
        "-ss",
        str(start_time),
        "-i",
        source_file,
        "-t",
        str(duration),
        "-vf",
        "crop=ih*(9/16):ih,scale=1080:1920:flags=lanczos",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "22",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-movflags",
        "+faststart",
        output_file,
    ]
    run_command(ffmpeg_cmd)
    print(f"Successfully generated: {output_file}")


if __name__ == "__main__":
    main()

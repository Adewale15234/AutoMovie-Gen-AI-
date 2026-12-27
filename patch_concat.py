from pathlib import Path

p = Path("main.py")
src = p.read_text(encoding="utf-8")

start_marker = "                # Concatenate pre-synced CFR scenes using MoviePy compose mode"
end_marker = "                final_dur = get_media_duration(output_filename) or 0.0"

start_idx = src.find(start_marker)
end_idx = src.find(end_marker)
assert start_idx != -1 and end_idx != -1, "Could not locate concat block in main.py"

replacement = '''                app_state["status_text"] = "Concatenating synced scenes via FFmpeg..."
                concat_list = os.path.join(temp_dir, "concat.txt")
                with open(concat_list, "w", encoding="utf-8") as cf:
                    for sp in synced_scene_paths:
                        abs_p = os.path.abspath(sp).replace("\\\\", "/")
                        cf.write(f"file '{abs_p}'\\n")

                ffmpeg_exe = get_ffmpeg_exe()
                cmd_concat = [
                    ffmpeg_exe, "-y",
                    "-f", "concat", "-safe", "0", "-i", concat_list,
                    "-map", "0:v:0", "-map", "0:a:0",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "192k",
                    "-movflags", "+faststart",
                    output_filename
                ]
                proc_c = subprocess.run(cmd_concat, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                if proc_c.returncode != 0 or not os.path.exists(output_filename):
                    raise RuntimeError(f"FFmpeg concat failed: {proc_c.stderr[-500:]}")

'''

src = src[:start_idx] + replacement + src[end_idx:]
p.write_text(src, encoding="utf-8")
print("Patched FFmpeg concat cleanly.")

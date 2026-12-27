from pathlib import Path
import re

p = Path("main.py")
src = p.read_text(encoding="utf-8")

helper_block = '''
def fit_video_to_audio(video_clip, target_duration):
    """MoviePy v2-compatible duration fitting without speedx/subclip."""
    if target_duration <= 0:
        return video_clip
    if video_clip.duration < target_duration:
        loops = int(target_duration // max(video_clip.duration, 0.1)) + 2
        if hasattr(video_clip, "looped"):
            video_clip = video_clip.looped(loops)
        elif hasattr(video_clip, "fx"):
            from moviepy.video.fx import Loop
            video_clip = video_clip.with_effects([Loop(n=loops)])
    if hasattr(video_clip, "subclipped"):
        return video_clip.subclipped(0, min(target_duration, video_clip.duration))
    return video_clip.subclip(0, min(target_duration, video_clip.duration))

def attach_audio_clip(video_clip, audio_clip):
    if hasattr(video_clip, "with_audio"):
        return video_clip.with_audio(audio_clip)
    return video_clip.set_audio(audio_clip)

def generate_audio_with_retry(text, voice_id, filename, retries=3):
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(generate_audio_async(text, voice_id, filename))
            finally:
                loop.close()
            if os.path.exists(filename) and os.path.getsize(filename) > 0:
                return
        except Exception as e:
            last_err = e
            logger.warning(f"TTS attempt {attempt}/{retries} failed for {filename}: {e}")
            threading.Event().wait(2 * attempt)
    raise last_err
'''

if "def fit_video_to_audio" not in src:
    anchor = "def run_video_generation_pipeline("
    if anchor in src:
        src = src.replace(anchor, helper_block + "\n" + anchor, 1)

# Replace per-scene TTS call in video pipeline
old_tts = '''                audio_path = f"{temp_dir}/audio_{idx}.mp3"
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(generate_audio_async(paragraph_text, v_id, audio_path))'''
new_tts = '''                audio_path = f"{temp_dir}/audio_{idx}.mp3"
                generate_audio_with_retry(paragraph_text, v_id, audio_path, retries=3)'''
if old_tts in src:
    src = src.replace(old_tts, new_tts, 1)

# Replace speedx/subclip/set_audio merge block
old_merge = '''                    if video_clip.duration < audio_clip.duration:
                        video_clip = video_clip.speedx(audio_clip.duration / video_clip.duration)
                    else:
                        video_clip = video_clip.subclip(0, min(audio_clip.duration, video_clip.duration))

                    video_clip = video_clip.set_audio(audio_clip)'''
new_merge = '''                    video_clip = fit_video_to_audio(video_clip, audio_clip.duration)
                    video_clip = attach_audio_clip(video_clip, audio_clip)'''
src = re.sub(
    r"if video_clip\.duration < audio_clip\.duration:.*?video_clip = video_clip\.set_audio\(audio_clip\)",
    new_merge,
    src,
    flags=re.DOTALL,
)

# Also guard write_videofile against MoviePy v2 rejecting verbose/logger kwargs
src = src.replace(
    '                    verbose=False,\n                    logger=None',
    ''
)

p.write_text(src, encoding="utf-8")
print("Applied MoviePy v2 + TTS retry fixes.")
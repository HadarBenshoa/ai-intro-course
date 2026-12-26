import os, sys, json, time, wave
here = os.path.dirname(os.path.abspath(__file__))
key = open(os.path.join(here, "gemini_key.txt"), encoding="utf-8").read().strip().split()[0]
for pre in ("AQ.", "AIza"):
    if key.startswith(pre) and key.count(pre) > 1:
        key = pre + key.split(pre)[1]
from google import genai
from google.genai import types
import google.genai
print("genai version", google.genai.__version__, flush=True)
client = genai.Client(api_key=key, http_options=types.HttpOptions(api_version="v1beta"))
MODELS = ["gemini-3.1-flash-tts-preview", "gemini-2.5-pro-preview-tts", "gemini-2.5-flash-preview-tts"]
def save(path, pcm):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
def tts(text, voice, style, temp=None):
    prompt = f"{style}\nRead the following Hebrew text aloud in fluent, natural, native Israeli Hebrew. Read exactly this text:\n{text}"
    last = None
    for m in MODELS:
        for attempt in range(4):
            try:
                r = client.models.generate_content(model=m, contents=prompt, config=types.GenerateContentConfig(
                    response_modalities=["AUDIO"], temperature=temp,
                    speech_config=types.SpeechConfig(voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice)))))
                return m, r.candidates[0].content.parts[0].inline_data.data
            except Exception as e:
                last = e; msg = str(e)
                print("  error", m, msg[:200], flush=True)
                if "429" in msg or "RESOURCE_EXHAUSTED" in msg or "503" in msg or "UNAVAILABLE" in msg:
                    time.sleep(25); continue
                break
    raise last
job = json.load(open(os.path.join(here, sys.argv[1]), encoding="utf-8"))
for item in job:
    out = os.path.join(here, item["out"])
    if os.path.exists(out): print("skip", item["out"]); continue
    m, pcm = tts(item["text"], item["voice"], item["style"], item.get("temperature"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    save(out, pcm); print("ok", item["out"], m, flush=True)
    time.sleep(21)
print("ALL DONE")

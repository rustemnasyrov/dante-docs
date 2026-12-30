import json, mlx_whisper
from paths import PANEL, TRANSCRIPTS
model = "mlx-community/whisper-large-v3-turbo"
TRANSCRIPTS.mkdir(exist_ok=True)
for wav in sorted((PANEL / "audio").glob("*.wav")):
    name = wav.stem
    print("==>", name, flush=True)
    r = mlx_whisper.transcribe(str(wav), path_or_hf_repo=model, language="ru", verbose=False)
    with open(TRANSCRIPTS / f"{name}.json", "w") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
    with open(TRANSCRIPTS / f"{name}.txt", "w") as f:
        for s in r["segments"]:
            f.write(f"[{s['start']:7.1f} - {s['end']:7.1f}] {s['text'].strip()}\n")
    print("done", name, flush=True)

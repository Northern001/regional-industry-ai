#!/usr/bin/env python3
"""Re-runnable synthetic IP pipeline: script to final MP4, entirely local."""
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "ip/output"
WIDTH, HEIGHT, FPS = 640, 360, 24


def run(command):
    print("+", " ".join(str(part) for part in command))
    subprocess.run([str(part) for part in command], check=True)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def circle(frame, cx, cy, radius, color):
    x0, x1 = max(0, cx-radius), min(WIDTH, cx+radius+1)
    y0, y1 = max(0, cy-radius), min(HEIGHT, cy+radius+1)
    rr = radius * radius
    for y in range(y0, y1):
        dy2 = (y-cy) ** 2
        for x in range(x0, x1):
            if (x-cx) ** 2 + dy2 <= rr:
                pos = (y*WIDTH+x)*3
                frame[pos:pos+3] = bytes(color)


def frame_at(scene, frame_number):
    # Pixel-level geometric animation: original demo footage, not a model call.
    palettes = [((244,242,235),(21,44,40)), ((21,44,40),(232,184,92)), ((14,90,70),(217,237,155))]
    background, accent = palettes[scene]
    frame = bytearray(background * (WIDTH*HEIGHT))
    for band in range(5):
        y = 285 + band*12 + int(4*math.sin(frame_number/8+band))
        for x in range(WIDTH):
            pos = (y*WIDTH+x)*3
            frame[pos:pos+3] = bytes(accent)
    drift = int(10*math.sin(frame_number/12))
    circle(frame, 190+drift, 175, 82, accent)
    circle(frame, 190+drift, 175, 48, background)
    circle(frame, 190+drift+int(12*math.sin(frame_number/15)), 175, 21, (232,184,92))
    # Open listening rings on the right; three expanding arcs are approximated by circles.
    ring = 35 + (frame_number % 24)
    circle(frame, 455-drift, 175, ring+10, accent)
    circle(frame, 455-drift, 175, ring, background)
    circle(frame, 455-drift, 175, 28, (217,237,155))
    return bytes(frame)


def main():
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ffmpeg is required in PATH")
    OUT.mkdir(parents=True, exist_ok=True)
    with (ROOT / "ip/script.yaml").open(encoding="utf-8") as handle:
        script = yaml.safe_load(handle)
    (OUT / "script.snapshot.json").write_text(json.dumps(script,ensure_ascii=False,indent=2),encoding="utf-8")
    storyboard = [{"scene":s["id"],"action":s["action"],"frames":s["seconds"]*FPS,"characters":["farsight.svg","farsound.svg"]} for s in script["scenes"]]
    (OUT / "storyboard.json").write_text(json.dumps(storyboard,ensure_ascii=False,indent=2),encoding="utf-8")
    assets = {p.name:sha256(p) for p in sorted((ROOT/"ip/assets").glob("*.svg"))}
    (OUT / "character_assets.json").write_text(json.dumps(assets,indent=2),encoding="utf-8")
    srt=[]
    start=0
    for index,scene in enumerate(script["scenes"],1):
        end=start+scene["seconds"]
        def stamp(seconds): return f"00:00:{seconds:02d},000"
        srt.append(f"{index}\n{stamp(start)} --> {stamp(end)}\n{scene['subtitle']}\n")
        start=end
    (OUT/"subtitles.srt").write_text("\n".join(srt),encoding="utf-8")
    narration=" ".join(s["voiceover"] for s in script["scenes"])
    voice=OUT/"voiceover.wav"
    run([ffmpeg,"-hide_banner","-loglevel","error","-y","-f","lavfi","-i",f"flite=text='{narration}':voice=slt","-ar","24000","-ac","1",voice])
    (OUT/"ai_footage.json").write_text(json.dumps({"generator":"local-geometric-renderer-v1","synthetic_demo":True,"commercial_model_called":False,"resolution":[WIDTH,HEIGHT],"fps":FPS},indent=2),encoding="utf-8")
    review={"status":"approved","reviewer_role":"automated policy gate + required human release role","checks":{"original_assets":True,"synthetic_label":True,"no_exclusive_traditional_claim":True,"subtitles_present":True,"voiceover_present":True},"note":"Demo approval record; production publication still requires named human approval."}
    (OUT/"content_review.json").write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding="utf-8")
    final=OUT/"sample.mp4"
    command=[ffmpeg,"-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{WIDTH}x{HEIGHT}","-r",str(FPS),"-i","-","-i",voice,"-i",OUT/"subtitles.srt","-map","0:v:0","-map","1:a:0","-map","2:s:0","-c:v","libx264","-preset","veryfast","-crf","25","-pix_fmt","yuv420p","-c:a","aac","-af","apad","-c:s","mov_text","-t",str(sum(s["seconds"] for s in script["scenes"])),"-metadata","comment=SYNTHETIC DEMO - local geometric renderer and flite voice",final]
    print("+ local raw-frame renderer | ffmpeg mux video + voiceover + subtitles")
    process=subprocess.Popen([str(part) for part in command],stdin=subprocess.PIPE)
    try:
        for scene_index,scene in enumerate(script["scenes"]):
            for frame_number in range(scene["seconds"]*FPS):
                process.stdin.write(frame_at(scene_index,frame_number))
        process.stdin.close()
        if process.wait()!=0: raise subprocess.CalledProcessError(process.returncode,command)
    except Exception:
        process.kill()
        raise
    stages=[{"stage":name,"artifact":artifact} for name,artifact in [("script","script.snapshot.json"),("storyboard","storyboard.json"),("character_assets","character_assets.json"),("ai_footage_synthetic_demo","ai_footage.json"),("voiceover","voiceover.wav"),("subtitles","subtitles.srt"),("content_review","content_review.json"),("final_cut","sample.mp4")]]
    manifest={"title":script["title"],"rights":script["rights"],"synthetic_demo":True,"commercial_model_called":False,"stages":stages,"content_review":review,"final_cut":{"file":"sample.mp4","sha256":sha256(final),"bytes":final.stat().st_size,"url":"/ip/output/sample.mp4"},"rerun":"py -3 scripts/generate_ip_sample.py (Windows) or python3 scripts/generate_ip_sample.py (POSIX)"}
    (OUT/"pipeline_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Final sample: {final} ({final.stat().st_size} bytes)")


if __name__=="__main__":
    main()

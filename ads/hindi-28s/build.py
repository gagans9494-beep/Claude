import subprocess, os, json
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from PIL import Image, ImageDraw, ImageFont

B = "/root/ielts_build"
REPO = "/home/user/Claude/ads/ielts-499-reel"
FONTS = f"{REPO}/engine/fonts"
W, H = 1080, 1920
INK = (21, 23, 28); TEAL = (15, 118, 110); MINT = (94, 234, 212); ORANGE = (226, 84, 10); PAPER = (246, 247, 249); WHITE = (255, 255, 255)

# (hindi narration, on-screen card lines, card style)
SCENES = [
    ("IELTS की तैयारी, अब सिर्फ़ पाँच सौ से भी कम में!", ["IELTS", "Rs 499"], "hook"),
    ("महंगी कोचिंग से डरते हैं? अब नहीं।", ["Expensive coaching?", "Not anymore."], "problem"),
    ("इस एक कोर्स में मिलते हैं चारों मॉड्यूल: लिसनिंग, रीडिंग, राइटिंग और स्पीकिंग।", ["Listening", "Reading", "Writing", "Speaking"], "modules"),
    ("स्ट्रक्चर्ड लेसन, प्रैक्टिस मटेरियल और मॉक टेस्ट, सब शामिल है।", ["Structured lessons", "Practice material", "Mock tests"], "includes"),
    ("अपनी रफ़्तार से पढ़ें, कहीं से भी।", ["Learn at your own pace"], "pace"),
    ("आज ही जॉइन करें। पूरा IELTS कोर्स, सिर्फ़ ₹499 में।", ["IELTSWITHSACH", "Enroll now · Rs 499"], "cta"),
]

def font(path, size):
    return ImageFont.truetype(path, size)

def fit(text, path, size, maxw=900):
    while size > 40:
        f = font(path, size)
        if f.getlength(text) <= maxw: return f
        size -= 4
    return font(path, 40)

def card(lines, style, path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    disp = f"{FONTS}/display.ttf"; body = f"{FONTS}/body.ttf"
    if style == "hook":
        img = Image.new("RGB", (W, H), TEAL); d = ImageDraw.Draw(img)
        d.text((W/2, 700), lines[0], font=font(disp, 150), fill=WHITE, anchor="mm")
        d.text((W/2, 900), lines[1], font=fit(lines[1], disp, 320, 920), fill=MINT, anchor="mm")
    elif style == "cta":
        img = Image.new("RGB", (W, H), INK); d = ImageDraw.Draw(img)
        d.text((W/2, 780), lines[0], font=fit(lines[0], disp, 110), fill=WHITE, anchor="mm")
        d.text((W/2, 960), lines[1], font=fit(lines[1], disp, 84), fill=ORANGE, anchor="mm")
    elif style == "modules":
        d.text((W/2, 380), "Four modules", font=font(disp, 110), fill=INK, anchor="mm")
        y = 620
        for i, t in enumerate(lines):
            col = TEAL if i % 2 == 0 else INK
            d.rounded_rectangle([120, y, W-120, y+190], radius=36, fill=WHITE, outline=(225,228,234), width=3)
            d.rectangle([120, y+40, 150, y+150], fill=col)
            d.text((200, y+95), t, font=font(disp, 88), fill=INK, anchor="lm")
            y += 240
    elif style == "includes":
        d.text((W/2, 620), "Included", font=font(disp, 120), fill=TEAL, anchor="mm")
        y = 820
        for t in lines:
            d.rounded_rectangle([120, y, W-120, y+170], radius=36, fill=WHITE, outline=(225,228,234), width=3)
            d.ellipse([170, y+60, 230, y+120], fill=TEAL)
            d.text((270, y+85), t, font=font(body, 60), fill=INK, anchor="lm")
            y += 210
    else:  # problem, pace
        txt = lines
        d.text((W/2, 860), txt[0], font=fit(txt[0], disp, 120), fill=INK, anchor="mm")
        if len(txt) > 1:
            d.text((W/2, 1020), txt[1], font=fit(txt[1], disp, 120), fill=TEAL, anchor="mm")
    img.save(path)

def wav_len(p):
    info = sf.info(p); return info.duration

def main():
    k = Kokoro("/root/kokoro/kokoro-v1.0.onnx", "/root/kokoro/voices-v1.0.bin")
    segs = []
    for i, (narr, lines, style) in enumerate(SCENES):
        s, sr = k.create(narr, voice="hf_alpha", speed=0.95, lang="hi")
        p = f"{B}/vo_{i}.wav"; sf.write(p, s, sr)
        card(lines, style, f"{B}/card_{i}.png")
        dur = len(s)/sr
        segs.append({"i": i, "vo": p, "vo_dur": dur, "sr": sr})
        print(i, round(dur, 2))
    json.dump(segs, open(f"{B}/segs.json", "w"))

if __name__ == "__main__":
    main()

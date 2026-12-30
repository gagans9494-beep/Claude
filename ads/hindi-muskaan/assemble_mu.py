import json, subprocess
B="/root/ielts_build"; REPO="/home/user/Claude/ads/ielts-499-reel"
segs=json.load(open(f"{B}/segs_mu.json"))
PAD=0.35; LEAD=0.15
durs=[s["vo_dur"]+LEAD+PAD for s in segs]
durs[-1]+=0.3
starts=[sum(durs[:i]) for i in range(len(durs))]
total=sum(durs)
print("total", round(total,2), [round(d,2) for d in durs])
# video: one looped still per scene, cross-fade-free hard cuts with 0.25 s fade-in
ins=[]; fc=[]
for i,(s,d) in enumerate(zip(segs,durs)):
    ins += ["-loop","1","-t",f"{d:.3f}","-i",f"{B}/card_{i}.png"]
vf=[]
for i,d in enumerate(durs):
    vf.append(f"[{i}:v]scale=1080:1920,format=yuv420p,setsar=1,fade=t=in:st=0:d=0.25,fade=t=out:st={d-0.2:.3f}:d=0.2,fps=30[v{i}]")
vf.append("".join(f"[v{i}]" for i in range(len(durs)))+f"concat=n={len(durs)}:v=1:a=0[vout]")
# audio: narration delayed to each scene start, plus music bed
ains=[]; af=[]
for i,(s,st) in enumerate(zip(segs,starts)):
    ains += ["-i", s["vo"]]
    ms=int((st+LEAD)*1000)
    af.append(f"[{i+len(durs)}:a]adelay={ms}|{ms},volume=1.6[a{i}]")
n=len(durs)
af.append("".join(f"[a{i}]" for i in range(n))+f"amix=inputs={n}:normalize=0:dropout_transition=0[vo]")
mus_idx=n+n
af.append(f"[{mus_idx}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume=0.22[mus]")
af.append("[vo][mus]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
cmd=["ffmpeg","-y","-nostdin"]+ins+ains+["-i",f"{REPO}/music/arranged.m4a"]
cmd+=["-filter_complex",";".join(vf+af),"-map","[vout]","-map","[aout]",
      "-t",f"{total:.3f}","-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p",
      "-c:a","aac","-b:a","192k","-movflags","+faststart",f"{B}/IELTSWITHSACH-499-hindi-muskaan-9x16.mp4"]
r=subprocess.run(cmd,capture_output=True,text=True)
print(r.returncode); print(r.stderr[-800:])

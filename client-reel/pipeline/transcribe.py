import json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("large-v3",device="cpu",compute_type="int8",cpu_threads=4)
def au(n): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"prox/{n}.mov","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
out={}
def go(n,**k):
    segs,_=m.transcribe(au(n),word_timestamps=True,beam_size=5,condition_on_previous_text=False,**k)
    return [(x.word.strip(),round(float(x.start),2),round(float(x.end),2),round(float(x.probability),2)) for s in segs for x in s.words]
print("4727hi",go("4727",language="hi"),flush=True)
print("4727mix",go("4727",language="en",initial_prompt="Hinglish: Clients ko matlab hi nahi hai ki tum logo se kaise alag ho aur woh tumhe kyun choose karein."),flush=True)
print("4727tr",go("4727",language="hi",task="translate"),flush=True)
for n in "4723 4724 4726 4729 4731 4734 4737 4738".split():
    out[n]=go(n,language="en"); print(n," ".join(f"{a}[{b}-{c}]" for a,b,c,_ in out[n]),flush=True)
    json.dump(out,open("an/words_large.json","w"))

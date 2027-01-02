# word timings of a voice file: python words.py in.mp3 out.json
import sys, json
from faster_whisper import WhisperModel
m=WhisperModel('small.en',device='cpu',compute_type='int8'); o=[]
for s in m.transcribe(sys.argv[1],word_timestamps=True,beam_size=5)[0]:
    for w in s.words: o.append([w.word.strip(),round(w.start,3),round(w.end,3)])
json.dump(o,open(sys.argv[2],'w')); print(len(o),' '.join(f'{i}:{w[0]}@{w[1]:.2f}' for i,w in enumerate(o)))

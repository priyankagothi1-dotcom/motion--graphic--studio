"""Turn a timed transcript into the editable subtitle file.
   python3 tools/subtitles.py transcript.srt  src/chapters/chapter-01.subtitles.json
   python3 tools/subtitles.py words.json      src/chapters/chapter-01.subtitles.json     (any list of {text|word,start,end})
SRT cues are split into words by length; word-level JSON keeps exact timing. Then set "style" on the words that matter:
plain | key | serif | huge | accent"""
import sys, re, json
src, dst = sys.argv[1:3]; raw = open(src, encoding='utf-8').read(); lines = []
if src.endswith('.srt'):
    ts = lambda s: sum(float(x) * k for x, k in zip(s.replace(',', '.').split(':'), (3600, 60, 1)))
    for m in re.finditer(r'(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)[^\n]*\n(.+?)(?:\n\s*\n|\Z)', raw.replace('\r', ''), re.S):
        a, b, w = ts(m[1]), ts(m[2]), m[3].split(); tot = sum(len(x) + 1 for x in w); t = a; L = []
        for x in w: d = (b - a) * (len(x) + 1) / tot; L.append({'text': x, 'start': round(t, 3), 'end': round(t + d, 3), 'style': 'plain'}); t += d
        lines.append(L)
else:
    d = json.loads(raw); d = d if isinstance(d, list) else d.get('words') or [w for s in d['segments'] for w in s['words']]; L = []
    for w in d:
        w = {'text': (w.get('text') or w.get('word')).strip(), 'start': w['start'], 'end': w['end'], 'style': 'plain'}
        if not w['text']: continue
        if L and (len(L) >= 5 or w['start'] - L[-1]['end'] > .45 or L[-1]['text'][-1:] in '.?!'): lines.append(L); L = []
        L.append(w)
    if L: lines.append(L)
json.dump({'lines': lines}, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(len(lines), 'lines ->', dst)

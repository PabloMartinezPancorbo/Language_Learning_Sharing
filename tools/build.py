"""Builds jlpt/data.js from the open word and kanji lists plus the notes in jlpt/source.
Usage: python3 tools/build.py <open-anki-jlpt-decks folder> <kanji-data folder>"""
import csv, json, re, sys, pathlib
anki, kd = map(pathlib.Path, sys.argv[1:3]); root = pathlib.Path(__file__).resolve().parent.parent
FIX = {('～人', 'じん'): None, ('～人', 'にん'): (['にん', 'じん'], 'counter for people; person from (a country)'), ('～中', 'じゅう'): None, ('～中', 'ちゅう'): (['ちゅう', 'じゅう'], 'during; in the middle of; throughout'), ('～時', 'とき'): None, ('いただく', '頂く'): (['いただく'], 'receive; eat; drink (humble)'), ('～回', 'かい'): (['かい'], 'counter for times something happens')}
SKIP = {'お～', '御～', '回る、回す', 'いくら～ても'}
hooks = dict(l.rstrip('\n').split(' ', 1) for l in open(root / 'jlpt/source/hooks.txt', encoding='utf-8') if l.strip())
han = re.compile(r'[一-龯々]'); MEAN = dict(x.split(' ', 1) for x in '''名 name; famous|力 power; strength|工 craft; work|夕 evening|文 sentence; writing|正 correct|元 origin; former|公 public|切 cut|方 direction; way|止 stop|兄 older brother|台 stand; counter for machines|用 use; business|代 substitute; generation|字 letter; character|町 town|不 not; un-|同 same|考 think; consider|自 oneself|体 body|作 make|図 drawing; plan|弟 younger brother|近 near|青 blue; green|有 have; exist|京 capital city|妹 younger sister|姉 older sister|画 picture; stroke|知 know|室 room|通 pass through; commute|教 teach|理 reason; logic|楽 music; fun|服 clothes|物 thing|度 degree; occurrence|発 departure; emit|転 roll; turn|親 parent; close|別 separate; different|注 pour; pay attention|洋 ocean; Western|勉 effort|悪 bad|野 field; plain|料 fee; ingredients|映 reflect; project|私 I; private|帰 return home|春 spring|計 measure; plan|英 England; brilliant|曜 day of the week|品 goods; quality|堂 hall|試 try; test|験 test; effect|質 quality; substance|着 wear; arrive|風 wind; style|動 move|地 ground|答 answer|家 house; home|建 build|飯 meal; cooked rice'''.split('|'))
LEVELS = ('n5', 'n4')
out = {'words': {}, 'kanji': {}, 'grammar': {}, 'hooks': hooks}; seen = set()
for lv in LEVELS:
    rows = []
    for r in csv.DictReader(open(anki / f'src/{lv}.csv', encoding='utf-8')):
        e, k, m = r['expression'].strip(), r['reading'].strip(), r['meaning'].strip()
        if e in SKIP or not m: continue
        e = re.split(r'[;、]', e)[0].strip(); e = re.sub(r'\s*\((?:かん|する|マーケット|タイム)\)', '', e)
        if '(' in e or (e.startswith('～') and not han.search(e)): continue  # endings are taught as grammar
        ks = [re.sub(r'\(.*?\)|[～\s]', '', x) for x in re.split(r'[;、]', k)]; ks = [x for x in ks if x]
        fix = FIX.get((e, ks[0] if ks else k), 0)
        if fix is None: continue
        if fix: ks, m = fix
        if not e.endswith('する'): ks = [x[:-2] if x.endswith('する') and len(x) > 3 else x for x in ks]
        m = re.sub(r'\s*\((?:n|v|adj)\)', '', re.sub(r'^[- ]+', '', m)).replace('~ ', '').replace(' ~', '').replace('~', '').strip(' ,;')
        m = '; '.join(x.strip() for x in re.split(r'[;,](?![^(]*\))', m)[:3] if x.strip())
        if not ks or not m or re.search(r'[^ぁ-んァ-ヶー]', ''.join(ks)) or e in seen: continue
        seen.add(e); rows.append([e, '・'.join(ks) if han.search(e) else '', m])
    out['words'][lv] = rows
allk = json.load(open(kd / 'kanji.json', encoding='utf-8'))
used = [(e, k.split('・')) for lv in LEVELS for e, k, _ in out['words'][lv]]
for lv in LEVELS:
    n = int(lv[1])
    rows = []
    for c, v in allk.items():
        if v.get('jlpt_new') != n: continue
        kun = list(dict.fromkeys(re.sub(r'[.\-]', '', x) for x in v['readings_kun'] if not x.startswith('-')))[:3]
        mine = [k for e, ks in used if c in e for k in ks]; seen_in = lambda r: any(r in k or r[:-1] and len(r) > 2 and k.startswith(r[:-1]) for k in mine)
        read = [r for r in dict.fromkeys(v['readings_on'][:2] + kun) if seen_in(r)] or [*v['readings_on'][:1], *kun[:1]]  # only readings these words really use
        rows.append([c, '・'.join(read), MEAN.get(c) or '; '.join(x.lower() for x in v['meanings'][:2]), v['strokes']])
    out['kanji'][lv] = rows
for lv in LEVELS:
    rows = []
    for l in open(root / f'jlpt/source/grammar-{lv}.txt', encoding='utf-8'):
        p = l.rstrip('\n').split('|'); assert len(p) == 8, l
        assert len(re.findall(r'\[(.+?)\]', p[2])) == 1, l
        rows.append(p)
    out['grammar'][lv] = rows
out['sentences'] = [l.rstrip('\n').split('|') for lv in LEVELS for l in open(root / f'jlpt/source/sentences-{lv}.txt', encoding='utf-8') if l.strip()]
bad = [x for x in out['sentences'] if len(x) not in (3, 4) or han.search(x[1])]; assert not bad, bad
out['wordHooks'] = dict(l.rstrip('\n').split(' ', 1) for l in open(root / 'jlpt/source/hooks-words.txt', encoding='utf-8') if l.strip())
out['scenes'] = json.load(open(root / 'jlpt/source/scenes.json', encoding='utf-8'))
(root / 'jlpt/data.js').write_text('// Built by tools/build.py. Word levels: Jonathan Waller (CC BY). Kanji readings and meanings: KANJIDIC, EDRDG (CC BY-SA 4.0). See CREDITS.md.\n(function (g) { const d = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + '; if (typeof module === "object") module.exports = d; else g.JLPT = d })(this);\n', encoding='utf-8')
print({k: len(v) for k, v in out.items()})

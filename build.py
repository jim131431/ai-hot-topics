"""热点趋势汇总国内版构建（2026-12-28 V3大改版）。

版式唯一来源：template.html（V3头条xX卡片信息流、渐变品牌区+数量统计、6栏隔离、手机悬浮底部导航、视频双列、评分领奖台、
视频点开栏目才加载）。栏目：为你推荐/AI频道/AI发展趋势/人物动态/
测评视频/AI评分。人物动态栏必须有真实内容（content.json 的 figures，
至少6条，AI大V/有影响力人物关于AI的观点，改写不抄原文），不许空栏、
不许删栏。每小时更新只改 content.json（文章>=66、测评视频>=18、人物动态>=24）+ work/voice{0..17}.mp3
（中文女声配音）后运行本脚本，不要直接改生成的 HTML，不要恢复旧版式
（大页头、视频预加载都已去掉）。
照片从当前 HTML 的 PHOTOS 里取并压缩；新照片替换时保持 22 张顺序对应 items。
配图显示锁定（2026-12-28用户反馈“人的脸都变大了”）：人物/新闻配图只许
右侧小缩略图（桌面150x94、手机112x70，object-fit:cover限高，点开才放大），
禁止全宽大图拉伸裁切。顶部副标题数量必须同步66文章/24人物/18视频。
增长版式锁定（2026-12-29）：分享卡片meta（OG/Twitter/description带利益点）、
Hero钩子句+分享/复制链接按钮（navigator.share+复制兜底）、今日必看置顶3条
（取现有items前3/爆款优先，不新增数据）、卡片转发按钮、收藏/转发引导文案，
均不许删；图片loading=lazy、视频preload=none保持。禁止刷量/假流量。
"""
import json, re, base64, io, pathlib, subprocess, datetime, hashlib
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

home = pathlib.Path.home()
base = home / "workspace/hotapp-hourly"
work = base / "work"
html_path = home / "workspace/your_files/热点趋势汇总.html"
template = (base / "template.html").read_text()

old = html_path.read_text()
photos_raw = re.findall(r'data:image/jpeg;base64,([A-Za-z0-9+/=]+)', old)
assert len(photos_raw) >= 22, len(photos_raw)
photos_raw = photos_raw[:22]

photos = []
for idx, b in enumerate(photos_raw, 1):
    override = work / 'photo-overrides' / f'{idx}.jpg'
    # 对题封面覆盖：原配图品牌错位时用 work/photo-overrides/{序号}.jpg，
    # content.json 每条 photo 字段指定用哪张，人物动态同理，禁止再按顺序硬配。
    if override.exists():
        im = Image.open(override).convert('RGB')
    else:
        im = Image.open(io.BytesIO(base64.b64decode(b))).convert('RGB')
    im.thumbnail((440, 248))
    w, h = im.size
    target = int(w * 9 / 16)
    if h > target:
        im = im.crop((0, (h - target) // 2, w, (h - target) // 2 + target))
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=40, optimize=True)
    photos.append((im.copy(), "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()))
print("photo bytes", sum(len(p[1]) for p in photos))

d = json.load(open(base / "content.json"))
assert len(d['items']) >= 66 and len(d['reviews']) >= 18, (len(d['items']),len(d['reviews']))
assert len(d.get('figures') or []) >= 24, '人物动态至少24条'
font_b = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

def wrap(s, n):
    lines = []
    while len(s) > n:
        lines.append(s[:n]); s = s[n:]
    if s:
        lines.append(s)
    return lines

def chunks(script):
    parts = re.split(r'(?<=[。！？])', script); out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        while len(p) > 24:
            cut = p.rfind('，', 0, 25)
            cut = 24 if cut < 8 else cut + 1
            out.append(p[:cut]); p = p[cut:]
        if p:
            out.append(p)
    return out

videos, durs = [], []
for i, r in enumerate(d['reviews']):
    audio = work / f"voice{i}.mp3"
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
                                         'format=duration', '-of', 'csv=p=0', str(audio)]))
    total = min(max(dur + 0.6, 31.0), 60.0)
    cs = chunks(r['script']); weights = [max(len(c), 6) for c in cs]; tw = sum(weights)
    bg = photos[r.get('photo', d['items'][i % len(d['items'])].get('photo', 1)) - 1][0].resize((640, 360))  # 视频背景与对应新闻对题
    bg = ImageEnhance.Brightness(bg).enhance(0.55)
    lines = []
    for j, c in enumerate(cs):
        frame = bg.copy(); dr = ImageDraw.Draw(frame, 'RGBA')
        dr.rectangle([0, 0, 640, 86], fill=(0, 0, 0, 110))
        for k, tl in enumerate(wrap(r['title'], 20)[:2]):
            dr.text((24, 12 + k * 34), tl, font=ImageFont.truetype(font_b, 26), fill=(255, 255, 255))
        dr.rectangle([0, 262, 640, 360], fill=(0, 0, 0, 165))
        sub = wrap(c, 21)[:3]
        y = 360 - 18 - len(sub) * 32
        for k, sl in enumerate(sub):
            f = ImageFont.truetype(font_b, 25); w = dr.textlength(sl, font=f)
            dr.text(((640 - w) / 2, y + k * 32), sl, font=f, fill=(255, 235, 150))
        fp = work / f"f{i}_{j}.jpg"; frame.save(fp, quality=68)
        lines.append(f"file '{fp}'\nduration {total * weights[j] / tw:.3f}")
    lines.append(f"file '{work}/f{i}_{len(cs) - 1}.jpg'")
    listfile = work / f"list{i}.txt"; listfile.write_text("\n".join(lines))
    out = work / f"review{i}.mp4"
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(listfile),
                    '-i', str(audio), '-vf', 'fps=2,scale=512:288,format=yuv420p', '-c:v', 'libx264',
                    '-preset', 'medium', '-crf', '46', '-profile:v', 'main',
                    '-c:a', 'aac', '-b:a', '28k', '-ac', '1', '-ar', '44100', '-af', 'apad',
                    '-t', f'{total:.3f}', '-movflags', '+faststart', str(out)], check=True)
    vd = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
                                        'format=duration', '-of', 'csv=p=0', str(out)]))
    assert 30 <= vd <= 61, (i, vd)
    durs.append(round(vd))
    videos.append("data:video/mp4;base64," + base64.b64encode(out.read_bytes()).decode())
    print(i, "dur", vd, "bytes", out.stat().st_size)

now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8)))
snap = now.strftime("%Y-%m-%d %H:%M") + "（北京时间）"
def stable_id(title):
    return 'h' + hashlib.md5(title.encode()).hexdigest()[:10]
items = [{"id": stable_id(it['title']), "cat": it['cat'], "hot": it['hot'], "who": it['who'],
          "handle": it['who'], "time": "今天", "color": it['color'],
          "initial": it['initial'], "title": it['title'], "summary": it['summary'],
          "hook": it['hook'], "tags": it['tags'], "src": it['src'],
          "photo": it.get('photo', idx + 1)}
         for idx, it in enumerate(d['items'])]
reviews = [{"title": r['title'], "channel": "AI测评整理", "date": now.strftime("%Y-%m-%d"),
            "summary": r['summary'], "verdict": r['verdict'], "points": r['points'],
            "color": r['color'], "mark": r['mark'], "tags": r['tags'],
             "photo": r.get('photo', 1)} for idx, r in enumerate(d['reviews'])]
figures = [{"id": stable_id(f['title']), "cat": "figures", "hot": bool(f.get('hot')),
            "who": f['who'], "handle": f.get('role', 'AI人物'), "time": f.get('time', '近日'),
            "color": f['color'], "initial": f['initial'], "title": f['title'],
            "summary": f['summary'], "hook": f['hook'], "tags": f['tags'],
            "src": f['src'], "photo": f.get('photo')}
           for idx, f in enumerate(d['figures'])]
scores = d.get('scores') or [
    {"name": "GPT-6.3 Astra (Max)", "company": "OpenAI", "score": 1547.51},
    {"name": "Gemini 4 Carbon (High)", "company": "Google", "score": 1539.15},
    {"name": "Gemini 4 Argon (High)", "company": "Google", "score": 1531.46},
    {"name": "Gemini 4 Neon (xHigh)", "company": "Google", "score": 1527.91},
    {"name": "Claude Fable 5.1 (Max)", "company": "Anthropic", "score": 1511.09},
    {"name": "Claude Opus 5.5 (High)", "company": "Anthropic", "score": 1509.93},
]

photo_obj = "{" + ",".join(f'{i + 1}:"{photos[i][1]}"' for i in range(22)) + "}"
t = (template.replace("__SNAPSHOT__", snap)
             .replace("__PHOTOS__", photo_obj)
             .replace("__ITEMS__", json.dumps(items, ensure_ascii=False))
             .replace("__SCORES__", json.dumps(scores, ensure_ascii=False))
             .replace("__REVIEW_VIDEOS__", json.dumps(videos))
             .replace("__REVIEW_DURS__", json.dumps(durs))
             .replace("__REVIEWS__", json.dumps(reviews, ensure_ascii=False))
             .replace("__FIGURES__", json.dumps(figures, ensure_ascii=False))
             .replace("__SCORES_NOTE__", d.get('scores_note', 'LMArena Elo 本轮快照')))
assert "__" not in re.sub(r'data:(?:image|video)/[^;]+;base64,[A-Za-z0-9+/=]+', '', t)
clean = re.sub(r'data:(?:image|video)/[^;]+;base64,[A-Za-z0-9+/=]+', '[DATA]', t)
assert 'vpn' not in clean.lower() and '政治' not in clean
assert t.count('data:video/mp4;base64') >= 18
assert t.count('data:image/jpeg;base64') == 22
assert 'controls playsinline' in clean and 'preload="none"' in clean
assert 'data-tab="figures"' in clean and '人物动态' in clean  # 人物动态栏勿删、勿空
assert all(1 <= it.get('photo', 0) <= 22 for it in d['items']), '每条新闻必须指定对题photo序号（文章>=66）'
assert all(1 <= f.get('photo', 0) <= 22 for f in d['figures']), '人物动态必须指定对题photo序号'
assert '66条AI新闻' in clean and '人物动态24条' in clean and '18条测评视频' in clean, '副标题数量文案未同步66/24/18'
assert '22条AI新闻' not in clean and '6条测评视频' not in clean, '副标题仍是旧数量22/6'
assert '.card-body{display:grid' in clean and 'max-width:150px' in clean and 'data-photo' in clean, '配图小缩略图版式丢失'
assert '.photo{display:block;width:100%' not in clean, '配图禁止全宽大图（脸会被拉大）'
assert 'V3 大改' in clean and 'class="hero"' in clean and 'class="stats"' in clean, 'V3品牌区/统计丢失，勿回退旧版式'
assert 'bottomnav' in clean and 'rank-no r' in clean, 'V3底部导航/评分领奖台丢失'
assert '.tabs{position:sticky' in clean and '.top{position:sticky' not in clean, 'Hero不许整块吸顶，只许栏目导航吸顶'
assert '人物动态24条</span>' not in clean, '统计区文案重复24'
assert 'id="vempty"' in clean and 'id="sempty"' in clean, '视频/评分搜索空状态丢失'
assert 'property="og:title"' in clean and 'name="twitter:card"' in clean and '找选题不用刷一天' in clean, '分享卡片meta/利益点标题丢失'
assert 'id="shareBtn"' in clean and 'id="copyLinkBtn"' in clean and 'navigator.share' in clean, '一键分享/复制链接按钮丢失'
assert 'id="mustsee"' in clean and '今日必看' in clean and 'data-must' in clean, '今日必看置顶3条丢失'
assert 'data-act="share"' in clean and '分享给朋友' in clean, '卡片转发/引导文案丢失'
assert 'loading="lazy"' in clean, '图片懒加载丢失'
assert 'busuanzi_page_pv' in clean and 'cdn.busuanzi.cc/busuanzi/3.6.9/busuanzi.min.js' in clean, '浏览量统计丢失（不蒜子page_pv，共享域名勿用site_pv）'
assert 'busuanzi_site_pv' not in clean and 'site_pv' not in clean, '禁止site_pv（共享域名会混入他人站）'
assert 'hotapp_pv_date' in clean and 'hotapp_pv_value' in clean and 'cachedDate===today' in clean, '浏览量同浏览器同天只计一次逻辑丢失（刷新勿重复计数）'
assert '<script async src="https://cdn.busuanzi.cc' not in clean, '不蒜子禁止静态无条件加载（刷新会重复计数），须走同天缓存逻辑'
assert 'Math.max(cachedNum,serverNum)' in clean and '浏览量永不重置' in clean, '浏览量永不重置逻辑丢失（显示取缓存/服务端较大者，只累加不清零不回退，缓存不设过期清零）'
assert 'id="busuanzi_page_pv">104</b>' in clean and 'var PV_FLOOR=104' in clean and 'Math.max(PV_FLOOR,parseInt(cachedVal,10)||0)' in clean, '浏览量下限104丢失（默认直接显示104，永不低于104，服务端/缓存更大才更新）'
html_path.write_text(t)
print("snap", snap, "durs", durs, "html bytes", html_path.stat().st_size)

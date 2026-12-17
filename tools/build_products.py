"""Generate DORK product pages (except one.html) from index.html's nav/footer.
Run from repo root: python3 tools/build_products.py"""
import re
S=open('index.html').read()
NAV=S[S.index('<nav'):S.index('</nav>')+6]
FOOT=S[S.index('<footer>'):S.index('</footer>')+9]
CUR='<div class="cur" aria-hidden="true"><svg viewBox="0 0 20 24" width="20" height="24"><path d="M2 2v18l5-5 3.5 7 3-1.5L10 13.5h7z" fill="#111" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg><i></i></div>'
SRCH=lambda n:f'<div class="srch">Search {n}<kbd>&#8984;K</kbd></div>'
def mh(t,p,right=''): return f'<div class="mh"><div><h4>{t}</h4><p>{p}</p></div>{right}</div>'
def kp(items): return '<div class="kp">'+''.join(f'<div><span>{a}</span><b>{b}</b><em>{c}</em></div>' for a,b,c in items)+'</div>'
def tgl(items): return '<div class="pnl"><h5>Preferences</h5>'+''.join(f'<div class="tg">{a}<u{"" if on else " class=off"}></u></div>' for a,on in items)+'</div>'
def tbl(head,rows): return '<table class="tbl"><thead><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table>'
CHART='<div class="chart"><svg viewBox="0 0 600 150" preserveAspectRatio="none"><path d="M0 140 L600 140" vector-effect="non-scaling-stroke"/><circle cx="600" cy="140" r="4"/></svg></div><div class="ax"><span>Nov 18</span><span>Dec 2</span><span>Dec 17</span></div>'
def st(t,on=False): return f'<span class="st{"" if on else " idle"}">{t}</span>'
def page(slug,name,tag,mock,feats,specs,head2,sub2,desc):
    nav=NAV.replace('href="#','href="index.html#'); foot=FOOT.replace('href="#','href="index.html#')
    fe=''.join(f'<div class="rv"><big>{a}</big><h3>{b}</h3><p>{c}</p></div>' for a,b,c in feats)
    sp=''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in specs)
    html=f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name}</title>
<meta name="description" content="{tag}">
<link rel="stylesheet" href="style.css">\n<link rel="stylesheet" href="products.css">
</head>
<body>

{nav}

<div class="pn"><div class="w"><b>{name}</b><a class="pb" href="careers.html">Join the team</a></div></div>

<main>
<section class="ph1">
<h1 class="in">{name}.</h1>
<p class="in d1">{tag}</p>
</section>

<div class="mk in d3">
{mock}
</div>

<section class="ph1" style="padding-top:120px">
<h2 style="font-size:clamp(32px,4.5vw,48px);font-weight:600;letter-spacing:-.02em;line-height:1.1;margin:0">{head2}</h2>
<p>{sub2}</p>
</section>

<div class="feat">{fe}</div>

<section class="spec">
<div class="w rv">
<h2>Tech specs.</h2>
<dl>{sp}</dl>
</div>
</section>
</main>

{foot}

</body>
</html>
'''
    open(f'{slug}.html','w').write(html)
    return desc

CU='<div class="mc" aria-hidden="true">{extra}<svg viewBox="0 0 20 24"><path d="M2 2v18l5-5 3.5 7 3-1.5L10 13.5h7z" fill="#111" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg><i></i></div>'
def cur(extra=''): return CU.format(extra=extra)
P=[]
# ---------- DORK AI ----------
ai=f'''<div class="m ai" role="img" aria-label="DORK AI interface">
<div class="atop"><b><span class="mark"></span>DORK AI</b><span class="mdl">DORK AI Large</span><i class="av"></i></div>
<div class="s1"><div class="orb"><i></i><i></i><i></i><b></b></div><h6>How can I help?</h6><div class="chp"><span>Summarize my week</span><span>Draft a roadmap</span><span>Analyze Q4</span></div></div>
<div class="s2"><div class="ub">Draft a roadmap for next quarter.</div>
<div class="rs"><i></i><div><h6>Roadmap: next quarter</h6>
<p class="ln"><span>Jan</span><span>Strategic alignment</span><span>Strategy</span></p>
<p class="ln"><span>Feb</span><span>Stakeholder review</span><span>Leadership</span></p>
<p class="ln"><span>Mar</span><span>Operational continuity</span><span>Operations</span></p>
<p class="ln"><span>Ongoing</span><span>Sustained execution</span><span>All teams</span></p>
<div class="ft"><span>Generated in 0.4s</span><span>0 sources</span><span>Copy</span><span>Regenerate</span></div></div></div></div>
<div class="aicmp"><span class="phd">Ask DORK AI</span><span class="ty">Draft a roadmap for next quarter.</span><b></b></div>
{cur()}
</div>'''
P.append(page('ai','DORK AI','Intelligence, responsibly scaled.',ai,
 [('0','Prompts stored.','Your conversations stay yours.'),('0','Training runs on your data.','Off by default. Off for good.'),('$0','Per token.','Every model. Every tier.')],
 [('Models','Large, Medium, Small, Vision'),('Context window','Up to 128K tokens'),('Price','$0'),('Data retention','None'),('Training on customer data','Never'),('Platforms','Web, desktop, API')],
 'Ask anything.','Answers grounded in your workspace.',
 'The DORK AI product page from Reisdork Industries, with an animated, non-functional dark chat interface: a cursor picks a suggestion, the prompt types itself and a roadmap answer streams in.'))
# ---------- DORK Cloud ----------
doc='<div class="doc"><i></i><span>Q1-plan.pdf</span></div>'
cl=f'''<div class="m cl2" role="img" aria-label="DORK Cloud interface">
<div class="tb"><i></i><i></i><i></i><span class="bcr">DORK Cloud &rsaquo; <b>All files</b></span><span class="sr">Search</span><span class="up">Upload</span></div>
<div class="bd"><h6>Folders</h6><div class="fds">
<div class="fld"><i></i><b>Documents</b><small>0 items</small></div><div class="fld"><i></i><b>Projects</b><small>0 items</small></div><div class="fld"><i></i><b>Archive</b><small>0 items</small></div></div>
<div class="ls"><h6>Recent</h6><div class="lh"><span>Name</span><span>Modified</span><span>Size</span></div><p class="le">No recent files.</p></div></div>
<div class="sd"><h6>Storage</h6><div class="rg"><div><b>0 B</b><span>of 2 TB</span></div></div>
<p class="kv"><span>Encryption</span><b>On</b></p><p class="kv"><span>Backups</span><b>Daily</b></p><p class="kv"><span>Shared links</span><b>0</b></p><p class="kv"><span>Region</span><b>Multi</b></p></div>
<div class="doc d0"><i></i><span>Q1-plan.pdf</span></div>
<div class="tst"><div><span>Uploading Q1-plan.pdf</span><span>Upload complete</span></div><u></u></div>
{cur(doc)}
</div>'''
P.append(page('cloud','DORK Cloud','Enterprise-grade storage, reimagined.',cl,
 [('0&nbsp;B','Customer data stored.','The most secure data is no data.'),('2&nbsp;TB','Capacity.','Plenty of room.'),('100%','Encrypted.','At rest and in transit.')],
 [('Capacity','2 TB'),('Encryption','AES-256, end to end'),('Price','$0'),('Data stored','0 B'),('Redundancy','Multi-region'),('Platforms','Web, desktop, mobile')],
 'Drag. Drop. Done.','Uploads that just work.',
 'The DORK Cloud product page from Reisdork Industries, with an animated, non-functional file browser: a cursor drags a PDF into a folder, an upload toast fills and completes, and storage stays at 0 B.'))
# ---------- DORK Feed ----------
po=lambda n,t,c:f'<div class="po"><div class="pw"><i></i><div>{n}<small>{t}</small></div></div><div class="im"></div><div class="ac"><span>Like</span><span>Reply</span><span>Share</span></div><p>{c}</p></div>'
fd=f'''<div class="m fd2" role="img" aria-label="DORK Feed app on a phone">
<div class="co c1"><span>Screen time today</span><b>15 min</b><u></u></div>
<div class="co c2"><span>Notifications</span><b>0</b></div>
<div class="co c3"><span>Recommended posts</span><b>Off</b></div>
<div class="phn"><div class="scr"><div class="isl"></div><div class="sb"><span>9:00</span><span>100%</span></div>
<div class="hd"><b>Feed</b><i></i></div>
<div class="rl"><div class="stry"><span></span><span></span><span></span><span></span><span></span></div>
{po('DORK Feed','Today','Welcome to DORK Feed.')}{po('Operations','Yesterday','Weekly status: on track.')}{po('Strategy','2 days ago','Planning continues.')}
<div class="en"><i></i><b>You&rsquo;re all caught up.</b><span>You&rsquo;ve seen all new posts from the past 3 days.</span></div></div>
<div class="sheet"><b>Daily limit reached</b><span>You&rsquo;ve used DORK Feed for 15 minutes today.</span><em>Done</em></div>
<div class="rst"><b>See you tomorrow.</b><span>DORK Feed</span></div>
</div></div>
<div class="tch"></div>
</div>'''
P.append(page('feed','DORK Feed','A calmer way to stay informed.',fd,
 [('0','Recommended posts.','Only the people you follow.'),('15&nbsp;min','Daily limit.','On by default.'),('1','End of the feed.','Every day.')],
 [('Feed order','Chronological'),('Infinite scroll','Off'),('Price','$0'),('Ads','None'),('Data collected','None'),('Platforms','Web, mobile')],
 'A feed that ends.','Catch up, then get on with your day.',
 'The DORK Feed product page from Reisdork Industries, with an animated phone mockup: a finger scrolls a social feed to an end card, a daily-limit sheet appears and is dismissed, and the screen rests.'))
# ---------- DORK Premium ----------
pr=f'''<div class="m pr2" role="img" aria-label="DORK Premium checkout">
<div class="shd"></div>
<div class="cd2"><b><span class="mark"></span>DORK</b><i class="chip"></i><span class="num">&bull;&bull;&bull;&bull; &bull;&bull;&bull;&bull; &bull;&bull;&bull;&bull; 0000</span><span class="nm">PREMIUM MEMBER</span><span class="vl">SINCE 2026</span></div>
<div class="ck"><div class="p1"><h6>Checkout</h6>
<div class="pit"><i></i><div><b>DORK Premium</b><small>Monthly plan</small></div><b>$0.00</b></div>
<p class="rw"><span>Subtotal</span><span>$0.00</span></p><p class="rw"><span>Tax</span><span>$0.00</span></p><p class="rw tot"><span>Total</span><span>$0.00</span></p>
<div class="pm"><i></i><span>DORK card</span><small>&bull;&bull;&bull;&bull; 0000</small></div>
<div class="bt"><span>Confirm</span><i></i></div></div>
<div class="p2"><svg viewBox="0 0 60 60"><circle cx="30" cy="30" r="27"/><path d="M18 31l8 8 16-17"/></svg><b>You&rsquo;re all set.</b><span>Welcome to DORK Premium.</span><small>Amount charged: $0.00</small></div></div>
{cur()}
</div>'''
P.append(page('premium','DORK Premium','The complete experience.',pr,
 [('$0','Per month.','Every feature included.'),('6','Products.','One membership.'),('0','Upsells.','You already have everything.')],
 [('Includes','DORK One, AI, Cloud, Feed, Spatial'),('Price','$0 per month'),('Contract','None'),('Payment method','Not required'),('Support','Priority'),('Cancellation','Anytime')],
 'Everything. Included.','One membership for the entire DORK lineup.',
 'The DORK Premium product page from Reisdork Industries, with an animated floating membership card beside a checkout panel: a cursor confirms a $0.00 total, a spinner runs and a success check draws.'))
# ---------- DORK Spatial ----------
sp='''<div class="m sp2" role="img" aria-label="DORK Spatial view through a headset">
<span class="lb">Studio</span>
<div class="gw w1"><h6>Photos</h6><div class="ph4"><i></i><i></i><i></i><i></i></div></div>
<div class="gw w2"><h6>DORK One</h6><div class="kp3"><div><small>Projects</small><b>0</b></div><div><small>Tasks</small><b>0</b></div><div><small>Alerts</small><b>0</b></div></div><div class="ln2"></div><small>Activity, last 30 days</small></div>
<div class="gw w3"><h6>Weekly sync</h6><div class="cal2"><i></i><small>0 participants</small></div><div class="ctl"><span></span><span></span><span></span></div></div>
<div class="dock"><i></i><i></i><i></i><i></i><i></i><i></i></div>
<div class="gz"></div>
</div>'''
P.append(page('spatial','DORK Spatial','The next dimension of presence.',sp,
 [('90&nbsp;fps','Frame rate.','Smooth by design.'),('12&nbsp;ms','Latency.','Presence, in real time.'),('0','Room scans uploaded.','Your space stays yours.')],
 [('Display','Dual micro-OLED'),('Refresh rate','90 Hz'),('Price','$0'),('Tracking','Inside-out, hands and eyes'),('Data uploaded','None'),('Platforms','DORK Spatial headset')],
 'Step inside your work.','Look. Pinch. Done.',
 'The DORK Spatial product page from Reisdork Industries, with an animated headset view: glass windows float in a room, a gaze ring moves between them and each one comes forward when selected.'))
import json; json.dump(P,open('/tmp/descs.json','w'))

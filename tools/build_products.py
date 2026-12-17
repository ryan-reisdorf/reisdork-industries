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
def page(slug,name,tag,tabs,fill,teams,views,feats,specs,head2,sub2,desc):
    t=tabs
    side=(f'<b><span class="mark"></span>{name}</b>'
      f'<a class="n1">{t[0]}</a><a>{fill[0]}</a><a class="n2">{t[1]}</a><a class="n3">{t[2]}</a><a class="n4">{t[3]}</a><a>{fill[1]}</a>'
      f'<small>{teams[0]}</small>'+''.join(f'<a>{x}</a>' for x in teams[1:])+'<div class="me"><i></i><span>Account</span></div>')
    vs=''.join(f'<div class="v v{i+1}">\n{v}\n</div>\n' for i,v in enumerate(views))
    mock=(f'<div class="win" role="img" aria-label="{name} app interface">\n<div class="bar"><i></i><i></i><i></i><span>{name}</span></div>\n{CUR}\n'
      f'<div class="mt">'+''.join(f'<span class="n{i+1}">{x}</span>' for i,x in enumerate(t))+'</div>\n'
      f'<div class="app">\n<aside class="side">{side}</aside>\n<div class="main"><div class="views">\n{vs}</div></div>\n</div>\n</div>')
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
<link rel="stylesheet" href="style.css">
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

P=[]
# ---------- DORK AI ----------
P.append(page('ai','DORK AI','Intelligence, responsibly scaled.',['Chat','Models','Usage','Settings'],['History','Prompts'],['Workspaces','Strategy','Operations','Leadership'],[
 mh('New chat','DORK AI Large',SRCH('DORK AI'))+'<div class="chat"><div class="msgs"><div class="bu">Summarize our Q1 planning documents.</div><div class="ba"><i></i><p>I couldn&rsquo;t find any Q1 planning documents in your workspace.</p></div><div class="bu">Draft a roadmap for next quarter.</div><div class="ba"><i></i><div class="dots"><b></b><b></b><b></b></div></div></div><div><div class="chips"><span>Summarize</span><span>Draft</span><span>Analyze</span><span>Plan</span></div><div class="cmp" style="margin-top:10px">Ask DORK AI<b></b></div></div></div>',
 mh('Models','3 available')+'<div class="pnl">'+tbl(['Model','Context','Latency','Status'],[['DORK AI Large','128K','&mdash;',st('Available',1)],['DORK AI Medium','64K','&mdash;',st('Available',1)],['DORK AI Small','16K','&mdash;',st('Available',1)],['DORK AI Vision','32K','&mdash;',st('Preview')]])+'</div>',
 mh('Usage','December 2026')+kp([('Requests','0','No change'),('Tokens','0','No change'),('Spend','$0.00','No change'),('Errors','0','No change')])+'<div class="pnl"><h5>Requests <span>Last 30 days</span></h5>'+CHART+'</div>',
 mh('Settings','Workspace defaults')+'<div class="row"><div class="pnl"><h5>Data</h5><div class="tg">Train on your data<u class=off></u></div><div class="tg">Save chat history<u class=off></u></div><div class="tg">Web access<u class=off></u></div><div class="tg">Safety filters<u></u></div></div><div class="pnl"><h5>Default model</h5><div class="tg">DORK AI Large<u></u></div><div class="tg">DORK AI Medium<u class=off></u></div><div class="tg">DORK AI Small<u class=off></u></div></div></div>'],
 [('0','Prompts stored.','Your conversations stay yours.'),('0','Training runs on your data.','Off by default. Off for good.'),('$0','Per token.','Every model. Every tier.')],
 [('Models','Large, Medium, Small, Vision'),('Context window','Up to 128K tokens'),('Price','$0'),('Data retention','None'),('Training on customer data','Never'),('Platforms','Web, desktop, API')],
 'Ask anything.','Answers grounded in your workspace.',
 'The DORK AI product page from Reisdork Industries, with a non-functional mock of an AI chat assistant where an animated cursor clicks through Chat, Models, Usage and Settings views.'))
# ---------- DORK Cloud ----------
P.append(page('cloud','DORK Cloud','Enterprise-grade storage, reimagined.',['Files','Backups','Storage','Security'],['Shared','Trash'],['Locations','Documents','Projects','Archive'],[
 mh('All files','4 folders',SRCH('DORK Cloud'))+'<p class="crumb">DORK Cloud &rsaquo; All files</p><div class="fg">'+''.join(f'<div class="fo"><i></i><b>{n}</b><small>0 items</small></div>' for n in ['Documents','Projects','Archive','Shared'])+'</div><div class="drop"><i></i><b>Drop files to upload</b><span>Up to 2 TB per file</span></div>',
 mh('Backups','Automatic')+'<div class="pnl">'+tbl(['Backup','Frequency','Last run','Status'],[['Workspace','Daily','&mdash;',st('Scheduled',1)],['Documents','Hourly','&mdash;',st('Scheduled',1)],['Projects','Weekly','&mdash;',st('Scheduled',1)],['Archive','Monthly','&mdash;',st('Paused')]])+'</div>',
 mh('Storage','2 TB plan')+'<div class="stg"><div class="ring"><div><b>0 B</b><span>of 2 TB used</span></div></div><div class="brs">'+''.join(f'<div><span>{n}</span><u></u><em>0 B</em></div>' for n in ['Documents','Photos','Projects','Backups','Other'])+'</div></div>',
 mh('Security','All protections on')+'<div class="row"><div class="pnl"><h5>Protection</h5><div class="tg">End-to-end encryption<u></u></div><div class="tg">Two-factor authentication<u></u></div><div class="tg">Public link sharing<u class=off></u></div><div class="tg">Third-party access<u class=off></u></div></div><div class="pnl"><h5>Access log <span>Last 30 days</span></h5><div class="emp"><i></i><b>No access events.</b><span>Activity will appear here.</span></div></div></div>'],
 [('0&nbsp;B','Customer data stored.','The most secure data is no data.'),('2&nbsp;TB','Capacity.','Plenty of room.'),('100%','Encrypted.','At rest and in transit.')],
 [('Capacity','2 TB'),('Encryption','AES-256, end to end'),('Price','$0'),('Data stored','0 B'),('Redundancy','Multi-region'),('Platforms','Web, desktop, mobile')],
 'Everything in its place.','Files, backups and security in one view.',
 'The DORK Cloud product page from Reisdork Industries, with a non-functional mock of a cloud storage app where an animated cursor clicks through Files, Backups, Storage and Security views.'))
# ---------- DORK Feed ----------
post=lambda w,t,body,img='':f'<div class="post"><div class="who"><i></i><div><b>{w}</b><small>{t}</small></div></div><p>{body}</p>{img}<div class="act"><span>0 likes</span><span>0 replies</span><span>Share</span></div></div>'
P.append(page('feed','DORK Feed','A calmer way to stay informed.',['Home','Following','Saved','Settings'],['Explore','Lists'],['Topics','Technology','Business','Design'],[
 mh('Home','Following',SRCH('DORK Feed'))+'<div class="fc">'+post('DORK Feed','Today','Welcome to DORK Feed.','<div class="pim"></div>')+post('Operations','Yesterday','Weekly status: no updates.')+'<div class="end"><b>You&rsquo;re all caught up.</b>Check back tomorrow.</div></div>',
 mh('Following','4 accounts')+'<div class="pnl fl2">'+''.join(f'<div class="it"><span class="who"><i></i></span><div><b>{n}</b><small>{d}</small></div><span class="btn2 on">Following</span></div>' for n,d in [('DORK Feed','Official account'),('Strategy','0 posts this week'),('Operations','1 post this week'),('Leadership','0 posts this week')])+'</div>',
 mh('Saved','0 posts')+'<div class="pnl"><div class="emp" style="padding:80px 8px"><i></i><b>No saved posts.</b><span>Posts you save will appear here.</span></div></div>',
 mh('Settings','Feed preferences')+'<div class="row"><div class="pnl"><h5>Experience</h5><div class="tg">Infinite scroll<u class=off></u></div><div class="tg">Autoplay video<u class=off></u></div><div class="tg">Recommended posts<u class=off></u></div><div class="tg">Chronological order<u></u></div></div><div class="pnl"><h5>Wellbeing</h5><div class="tg">Daily limit: 15 min<u></u></div><div class="tg">Notifications<u class=off></u></div><div class="tg">Read receipts<u class=off></u></div></div></div>'],
 [('0','Recommended posts.','Only the people you follow.'),('15&nbsp;min','Daily limit.','On by default.'),('1','End of the feed.','Every day.')],
 [('Feed order','Chronological'),('Infinite scroll','Off'),('Price','$0'),('Ads','None'),('Data collected','None'),('Platforms','Web, mobile')],
 'A feed that ends.','Catch up, then get on with your day.',
 'The DORK Feed product page from Reisdork Industries, with a non-functional mock of a social feed app where an animated cursor clicks through Home, Following, Saved and Settings views.'))
# ---------- DORK Premium ----------
plan=lambda n,f,on=False:f'<div{" class=on" if on else ""}><b>{n}</b><big>$0<small> /mo</small></big><ul>'+''.join(f'<li>{x}</li>' for x in f)+'</ul>'+(f'<span class="btn2 on" style="justify-self:start">Current plan</span>' if on else '<span class="btn2" style="justify-self:start">Select</span>')+'</div>'
P.append(page('premium','DORK Premium','The complete experience.',['Membership','Plans','Billing','Account'],['Benefits','Gifts'],['Support','Help center','Contact','Status'],[
 mh('Membership','Premium member')+'<div class="mrow"><div class="mcard"><b><span class="mark"></span>DORK</b><span>PREMIUM MEMBER</span></div>'+kp([('Plan','Premium','Active'),('Price','$0','Per month'),('Member since','Dec 2026','Founding'),('Renewal','Auto','Monthly')]).replace('class="kp"','class="kp" style="grid-template-columns:repeat(2,minmax(0,1fr))"')+'</div>',
 mh('Plans','Choose your plan')+'<div class="pl">'+plan('Basic',['DORK One','DORK Feed'])+plan('Plus',['Everything in Basic','DORK Cloud','DORK AI'])+plan('Premium',['Everything in Plus','DORK Spatial','Priority support'],True)+'</div>',
 mh('Billing','Payment history')+'<div class="row"><div class="pnl"><h5>Invoices</h5>'+tbl(['Date','Description','Amount'],[['Dec 1, 2026','DORK Premium','$0.00'],['Nov 1, 2026','DORK Premium','$0.00'],['Oct 1, 2026','DORK Premium','$0.00']])+'</div><div class="pnl"><h5>Payment method</h5><div class="emp"><i></i><b>None required.</b><span>Your plan is fully covered.</span></div></div></div>',
 mh('Account','Profile and privacy')+tgl([('Priority support',True),('Early access',True),('Marketing emails',False),('Usage analytics',False)])],
 [('$0','Per month.','Every feature included.'),('6','Products.','One membership.'),('0','Upsells.','You already have everything.')],
 [('Includes','DORK One, AI, Cloud, Feed, Spatial'),('Price','$0 per month'),('Contract','None'),('Payment method','Not required'),('Support','Priority'),('Cancellation','Anytime')],
 'Everything. Included.','One membership for the entire DORK lineup.',
 'The DORK Premium product page from Reisdork Industries, with a non-functional mock of a membership and billing app where an animated cursor clicks through Membership, Plans, Billing and Account views.'))
# ---------- DORK Spatial ----------
P.append(page('spatial','DORK Spatial','The next dimension of presence.',['Spaces','Devices','Scenes','Settings'],['Library','People'],['Rooms','Studio','Office','Lounge'],[
 mh('Spaces','Studio',SRCH('DORK Spatial'))+'<div class="vp"><div class="sp"><div><i></i><i></i><i></i></div></div><em>Studio &middot; 0 participants</em></div>'+kp([('Participants','0','Live'),('Windows','3','Open'),('Frame rate','90 fps','Stable'),('Latency','12 ms','Stable')]),
 mh('Devices','Paired hardware')+'<div class="pnl">'+tbl(['Device','Type','Battery','Status'],[['DORK Spatial Headset','Headset','&mdash;',st('Not paired')],['Left controller','Controller','&mdash;',st('Not paired')],['Right controller','Controller','&mdash;',st('Not paired')],['Base station','Tracker','&mdash;',st('Ready',1)]])+'</div>',
 mh('Scenes','4 scenes')+'<div class="scn">'+''.join(f'<div><i></i><p><b>{n}</b><small>{d}</small></p></div>' for n,d in [('Studio','Default'),('Office','Focus'),('Lounge','Ambient'),('Gallery','Presentation')])+'</div>',
 mh('Settings','Device defaults')+'<div class="row"><div class="pnl"><h5>Experience</h5><div class="tg">Passthrough<u></u></div><div class="tg">Hand tracking<u></u></div><div class="tg">Spatial audio<u></u></div></div><div class="pnl"><h5>Privacy</h5><div class="tg">Eye tracking data<u class=off></u></div><div class="tg">Room scanning upload<u class=off></u></div><div class="tg">Usage analytics<u class=off></u></div></div></div>'],
 [('90&nbsp;fps','Frame rate.','Smooth by design.'),('12&nbsp;ms','Latency.','Presence, in real time.'),('0','Room scans uploaded.','Your space stays yours.')],
 [('Display','Dual micro-OLED'),('Refresh rate','90 Hz'),('Price','$0'),('Tracking','Inside-out, hands and eyes'),('Data uploaded','None'),('Platforms','DORK Spatial headset')],
 'Step inside your work.','Spaces, scenes and devices, all in one place.',
 'The DORK Spatial product page from Reisdork Industries, with a non-functional mock of a mixed-reality control app where an animated cursor clicks through Spaces, Devices, Scenes and Settings views.'))
import json; json.dump(P,open('/tmp/descs.json','w'))

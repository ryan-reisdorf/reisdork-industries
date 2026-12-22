"""Generate DORK product pages (except one.html and spatial.html).
Run from repo root: python3 tools/build.py"""
import shell
def page(slug,name,tag,mock,feats,specs,head2,sub2):
    fe=''.join(f'<div class="rv"><big>{a}</big><h3>{b}</h3><p>{c}</p></div>' for a,b,c in feats)
    sp=''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in specs)
    shell.page(slug,name,tag,f'''<section class="ph1">
<h1 class="in">{name}.</h1>
<p class="in d1">{tag}</p>
</section>

<div class="mk in d3">
{mock}
</div>

<section class="ph1 sub-head">
<h2>{head2}</h2>
<p>{sub2}</p>
</section>

<div class="feat">{fe}</div>

<section class="spec" id="specs">
<div class="w rv">
<h2>Tech specs.</h2>
<dl>{sp}</dl>
</div>
</section>

{shell.extras(slug)}''',css=('products',),before=shell.bar(slug,name)+'\n\n')

CU='<div class="mc" aria-hidden="true">{extra}<svg viewBox="0 0 20 24"><path d="M2 2v18l5-5 3.5 7 3-1.5L10 13.5h7z" fill="#111" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg><i></i></div>'
def cur(extra=''): return CU.format(extra=extra)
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
page('ai','DORK AI','Intelligence, responsibly scaled.',ai,
 [('0','Prompts stored.','Your conversations stay yours.'),('0','Training runs on your data.','Off by default. Off for good.'),('$0','Per token.','Every model. Every tier.')],
 [('Models','Large, Medium, Small, Vision'),('Context window','Up to 128K tokens'),('Price','$0'),('Data retention','None'),('Training on customer data','Never'),('Platforms','Web, desktop, API')],
 'Ask anything.','Answers grounded in your workspace.')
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
page('cloud','DORK Cloud','Enterprise-grade storage, reimagined.',cl,
 [('0&nbsp;B','Customer data stored.','The most secure data is no data.'),('2&nbsp;TB','Capacity.','Plenty of room.'),('100%','Encrypted.','At rest and in transit.')],
 [('Capacity','2 TB'),('Encryption','AES-256, end to end'),('Price','$0'),('Data stored','0 B'),('Redundancy','Multi-region'),('Platforms','Web, desktop, mobile')],
 'Drag. Drop. Done.','Uploads that just work.')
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
page('feed','DORK Feed','A calmer way to stay informed.',fd,
 [('0','Recommended posts.','Only the people you follow.'),('15&nbsp;min','Daily limit.','On by default.'),('1','End of the feed.','Every day.')],
 [('Feed order','Chronological'),('Infinite scroll','Off'),('Price','$0'),('Ads','None'),('Data collected','None'),('Platforms','Web, mobile')],
 'A feed that ends.','Catch up, then get on with your day.')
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
page('premium','DORK Premium','The complete experience.',pr,
 [('$0','Per month.','Every feature included.'),('5','Products included.','One membership.'),('0','Upsells.','You already have everything.')],
 [('Includes','DORK One, AI, Cloud, Feed, Spatial'),('Price','$0 per month'),('Contract','None'),('Payment method','Not required'),('Support','Priority'),('Cancellation','Anytime')],
 'Everything. Included.','One membership for the entire DORK lineup.')
# DORK Spatial is built by tools/build_spatial.py

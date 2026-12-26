"""Turns the Claude versions of the pages (source/) into the three websites, and copies the shared server into each repo.
Keep the three repos side by side, change source/ or shared/, run this, then commit and push all three."""
import re, pathlib, json, shutil
SHOP, ADMIN, PARTNERS = ("https://khana-makhana-%s.vg-strikes.workers.dev" % x for x in ("main", "admin", "extra"))
K = pathlib.Path(__file__).resolve().parent.parent; BASE = K.parent.parent
REPO = {'shop': BASE/'khana-makhana-main', 'admin': BASE/'khana-makhana-admin', 'partners': BASE/'khana-makhana-extra'}
def page(name, site, out, edits):
    s = (K/'source'/name).read_text(encoding='utf-8')
    s, n = re.subn(r'<meta name="claude:search"[^>]*>\n?', '', s); assert n == 1
    def r(a, b, n=1):
        nonlocal s
        assert s.count(a) == n, (name, s.count(a), a[:100]); s = s.replace(a, b)
    r('<head><meta charset="utf-8">', '<head><meta charset="utf-8">\n<script src="/km.js"></script>')
    s, n = re.subn(r"const KEY='[0-9a-f]{64}';\n?", '', s); assert n == 1   # the password is checked on the server only
    for e in edits: r(*e)
    assert 'claude.ai' not in s and 'Claude' not in s and 'KEY)' not in s, re.findall(r'.{40}(?:claude\.ai|Claude).{40}', s)
    (REPO[site]/'public').mkdir(parents=True, exist_ok=True); (REPO[site]/'public'/out).write_text(s, encoding='utf-8')
HASH = "x=[...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(m+'\\n'+w)))].map(n=>n.toString(16).padStart(2,'0')).join('')"
BRING = '<button class="btn alt" data-a="bring">Bring in from partner site</button>'
shop = [
    ("'https://claude.ai/artifact/LcEpoPjQSWKbug4nasWnoW#style-'+style()+'.'+(S.set.fest||'auto')", "'%s'" % PARTNERS),
    ("https://claude.ai/artifact/BdsbbeepNqiT9AZBkiyWb9", ADMIN), ("https://claude.ai/artifact/UfnwdNC1qTD41oLPfRLe8M", SHOP),
    (HASH, "x=await km.login(m,w)"),
    ("if(x!==KEY)$('le').textContent='No account matches that email and password.';else if(!boss)$('le').textContent='Open this page signed in to the owner’s Claude account, then log in again.';else openSheet('adminlink');return}",
     "if(x)$('le').textContent=x;return}"),
    ("logout(){unl=false;try{sessionStorage.removeItem('mk-in')}catch{}go('shop')}", "logout(){try{sessionStorage.removeItem('mk-in')}catch{}km.logout().then(()=>location.href='/')}"),
    ("Make sure you are signed in to Claude, then open this page again.", "Check your internet connection, then open this page again."),
    (BRING, "", 2),
    ('<a class="btn" target="_blank" rel="noopener" href="${partners()}">Match the partner site</a>', ''),
    (" After changing it, press “Match the partner site” once so both sites look the same.", " The partner site changes with it."),
    ("Only you and people you make Editors can open this.", "Only someone logged in as admin can open this."),
    # A price or stock change while someone is checking out: show them the updated cart instead of sending the old one.
    ("saved=true}catch(e){console.warn(e)}\n busy=false;", "saved=true}catch(e){console.warn(e);if(['changed','rate_limited'].includes(e.code)){busy=false;toast(e.code==='changed'?e.message+'. Check your cart and try again.':e.message);openSheet('cart');return}}\n busy=false;"),
]
# The public shop can also be added to a phone's home screen.
page('shop.html', 'shop', 'index.html', shop + [('<script src="/km.js"></script>', '<script>window.KM_APP=1</script><script src="/km.js"></script>\n<link rel="manifest" href="/manifest.webmanifest"><link rel="apple-touch-icon" href="/icon-192.png"><link rel="icon" href="/icon-192.png"><meta name="theme-color" content="#0f5a43"><meta name="apple-mobile-web-app-title" content="Khana Makhana">')])
for f in (K/'app').iterdir(): shutil.copy(f, REPO['shop']/'public'/f.name)
page('shop.html', 'admin', 'panel.html', shop)   # the admin app shows this copy inside itself
page('admin.html', 'admin', 'index.html', [
    ("https://claude.ai/artifact/UfnwdNC1qTD41oLPfRLe8M", SHOP, 3), ("https://claude.ai/artifact/LcEpoPjQSWKbug4nasWnoW", PARTNERS),
    ("const DOWN='The admin panel can’t open inside this app right now. Open the shop instead, choose Login in its menu, then “Use it here instead”.';", "const DOWN='The admin panel didn’t open. Check your internet connection, then reload this page.';"),
    ("say('This Claude account can’t manage the shop. Sign in to the owner’s Claude account and open this app again.')", "$('out').click();$('le').textContent='Please log in again.'"),
    ("x=[...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode($('l-email').value.trim().toLowerCase()+'\\n'+$('l-pass').value)))].map(n=>n.toString(16).padStart(2,'0')).join('')", "x=await km.login($('l-email').value,$('l-pass').value)"),
    ("if(x!==KEY)return $('le').textContent='No account matches that email and password.';", "if(x)return $('le').textContent=x;"),
    ("$('out').onclick=()=>{", "$('out').onclick=()=>{km.logout();"),
    # Arriving from the shop's hidden login with a one-minute pass.
    ("if(was)open();", "const pass=location.hash.match(/^#in=([\\w.]+)$/)?.[1];if(pass){history.replaceState(null,'','/');km.pass(pass).then(ok=>{if(ok){try{sessionStorage.setItem('mk-in','1')}catch{}open()}else $('le').textContent='Please log in.'})}else if(was)open();"),
])
page('partners.html', 'partners', 'index.html', [
    (HASH, "x=await km.login(m,w)"),
    ("if(x!==KEY)$('le').textContent='No account matches that email and password.';else if(!boss)$('le').textContent='Open this page signed in to the owner’s Claude account, then log in again.';else{unl=true;try{sessionStorage.setItem('mk-in','1')}catch{}A.go('inbox')}",
     "if(x)$('le').textContent=x;else{try{sessionStorage.setItem('mk-in','1')}catch{}location.hash='inbox';location.reload()}"),
    ("logout(){unl=false;try{sessionStorage.removeItem('mk-in')}catch{}view='supply';draw(true)}", "logout(){try{sessionStorage.removeItem('mk-in')}catch{}km.logout().then(()=>location.href='/')}"),
    ("user?.canEdit?.()??false]);boss=!!boss;", "user?.canEdit?.()??false]);boss=!!boss;if(boss&&unl&&location.hash==='#inbox')view='inbox';"),
    ("Copy new entries, then open Sourcers or Wholesale buyers in your shop’s admin panel and choose “Bring in from partner site”.", "Every entry is also waiting for your approval in the admin app, under Sourcers or Wholesale buyers."),
    ("""<button class="btn" data-a="take" ${n?'':'disabled'}>Copy ${n} new ${n===1?'entry':'entries'}</button>${L.length?'<button class="btn alt" data-a="takeall">Copy all</button>':''}""", '<a class="btn" target="_blank" rel="noopener" href="%s">Open the admin app</a>' % ADMIN),
    ("seen only by the shop owner and people they make editors.", "seen only by the shop owner.", 2),
])
NAME = {'shop': 'khana-makhana-main', 'admin': 'khana-makhana-admin', 'partners': 'khana-makhana-extra'}
for site, d in REPO.items():
    shutil.copytree(K/'shared'/'src', d/'src', dirs_exist_ok=True); shutil.copy(K/'shared'/'km.js', d/'public'/'km.js')
    for f in ('.gitignore', 'package-lock.json', 'schema.sql'): shutil.copy(K/'shared'/f, d/f)
    head = "/*\n  X-Content-Type-Options: nosniff\n  X-Frame-Options: SAMEORIGIN\n  Referrer-Policy: strict-origin-when-cross-origin\n" + ("  X-Robots-Tag: noindex\n" if site == 'admin' else '')
    (d/'public'/'_headers').write_text(head)
    pk = json.loads((K/'shared'/'package.json').read_text()); (d/'package.json').write_text(json.dumps(pk, indent=2) + '\n')
    w = json.loads((K/'shared'/'wrangler.json').read_text()); w['name'] = NAME[site]; w['vars'] = {'SITE': site, 'ADMIN_URL': ADMIN}
    (d/'wrangler.jsonc').write_text(json.dumps(w, indent=2) + '\n')
print('built')

#!/usr/bin/env python3
"""Builds dutcho.app/go/<src>/ : one tracked "our apps" page per social channel.
Run: python3 go/build.py   (from the repo root). Edit SOURCES / APPS below.
Every view and store tap is logged to the Duel Supabase project (public.link_clicks via log_link_click).
"""
import json, os

SOURCES = {
    # src: (app order, headline, subline)
    "retold":   (["partygames", "duel"], "Mystery solve kar liya? Ab dosto ke saath khelo", "Free games from the makers of Retold"),
    "whatd":    (["partygames", "duel"], "Dosto ke saath khelo", "Free games from the makers of What The AI"),
    "yt-retold":(["partygames", "duel"], "Mystery solve kar liya? Ab dosto ke saath khelo", "Free games from the makers of Retold"),
    "getduel":  (["duel", "partygames"], "Dost ko haraao", "Free 2 player games on one phone"),
    "yt-duel":  (["duel", "partygames"], "Dost ko haraao", "Free 2 player games on one phone"),
}

APPS = {
    "duel": {
        "name": "Duel: 2 Player Games",
        "line": "Two players, one phone. Darts, Connect 4, Air Hockey, Ludo and more. Works offline.",
        "icon": "/go/img/duel.jpg",
        "ios": "https://apps.apple.com/app/id6810398308",
        "android": "https://play.google.com/store/apps/details?id=com.dutcho.duel",
        "web": "/duel/play/",
    },
    "partygames": {
        "name": "Party Games: Mafia & Imposter",
        "line": "Pass the phone. Mafia with no narrator, find the Imposter, Undercover. No wifi needed.",
        "icon": "/go/img/partygames.jpg",
        "ios": "https://apps.apple.com/app/id6823681208",
        "android": None,  # not on Google Play yet
        "web": None,
    },
}

ANON = None  # read from duel/join/index.html so the key lives in one place

def anon_key():
    src = open("duel/join/index.html", encoding="utf-8").read()
    i = src.index("var ANON='") + len("var ANON='")
    return src[i:src.index("'", i)]

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Free games to play with friends</title>
<meta name="robots" content="noindex">
<link rel="icon" href="/favicon.png">
<style>
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:#14182e;color:#fff}
main{max-width:460px;margin:0 auto;padding:28px 18px 40px}
h1{font-size:26px;line-height:1.2;margin:4px 0 6px}p.sub{color:#aab0d6;margin:0 0 22px;font-size:15px}
.card{background:#1f2547;border-radius:18px;padding:16px;margin:0 0 14px}
.top{display:flex;gap:14px;align-items:center}.top img{width:64px;height:64px;border-radius:15px;flex:none}
.top b{font-size:17px;display:block}.top span{color:#c8cdf0;font-size:14px;line-height:1.35;display:block;margin-top:3px}
.btns{display:flex;gap:8px;margin-top:14px;flex-wrap:wrap}
.btns a{flex:1;min-width:120px;text-align:center;text-decoration:none;font-weight:700;font-size:15px;padding:12px 10px;border-radius:12px;background:#e8531a;color:#fff}
.btns a.alt{background:#343b6b}.soon{color:#8a90b8;font-size:13px;margin-top:10px}
.hide{display:none!important}footer{color:#6f76a3;font-size:12px;text-align:center;margin-top:24px}
</style></head><body><main>
<h1>__H1__</h1><p class="sub">__SUB__</p>
__CARDS__
<footer>Free to download. Made in India by the Dutcho team.</footer>
</main>
<script>
(function(){
var SRC='__SRC__',ANON='__ANON__';
var ua=navigator.userAgent,os=/iPhone|iPad|iPod/.test(ua)||(/Macintosh/.test(ua)&&'ontouchend' in document)?'ios':/Android/.test(ua)?'android':'other';
function log(kind,app,store){try{fetch('https://blfjpzibrecpmrbiqaua.supabase.co/rest/v1/rpc/log_link_click',{method:'POST',keepalive:true,headers:{'content-type':'application/json',apikey:ANON,authorization:'Bearer '+ANON},body:JSON.stringify({p_src:SRC,p_kind:kind,p_app:app,p_store:store,p_os:os})})}catch(e){}}
log('view',null,null);
document.querySelectorAll('[data-store]').forEach(function(a){
  var s=a.getAttribute('data-store');
  if(os==='ios'&&s==='android')a.classList.add('hide');
  if(os==='android'&&s==='ios')a.classList.add('hide');
  a.addEventListener('click',function(){log('click',a.getAttribute('data-app'),s)});
});
document.querySelectorAll('[data-soon]').forEach(function(e){if(os!=='android')e.classList.add('hide')});
})();
</script></body></html>
"""

def card(key, src):
    a = APPS[key]
    ios = f'{a["ios"]}?ct=ig-{src}&mt=8'
    btns = [f'<a data-store="ios" data-app="{key}" href="{ios}">App Store</a>']
    if a["android"]:
        and_ = f'{a["android"]}&referrer=utm_source%3D{src}%26utm_medium%3Dbio'
        btns.append(f'<a data-store="android" data-app="{key}" href="{and_}">Google Play</a>')
    if a["web"]:
        btns.append(f'<a class="alt" data-store="web" data-app="{key}" href="{a["web"]}?s={src}">Play in browser</a>')
    soon = '' if a["android"] else '<div class="soon" data-soon>Android version coming soon.</div>'
    return (f'<div class="card"><div class="top"><img src="{a["icon"]}" alt=""><div><b>{a["name"]}</b>'
            f'<span>{a["line"]}</span></div></div><div class="btns">{"".join(btns)}</div>{soon}</div>')

def main():
    key = anon_key()
    for src, (order, h1, sub) in SOURCES.items():
        html = (PAGE.replace("__H1__", h1).replace("__SUB__", sub).replace("__SRC__", src)
                .replace("__ANON__", key).replace("__CARDS__", "\n".join(card(k, src) for k in order)))
        os.makedirs(f"go/{src}", exist_ok=True)
        open(f"go/{src}/index.html", "w", encoding="utf-8").write(html)
        print("built go/%s/" % src)

if __name__ == "__main__":
    main()

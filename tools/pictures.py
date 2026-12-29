# makes the phone icons and the picture WhatsApp shows with the link (needs: pip install playwright). Run once per singer.
import json,base64
from pathlib import Path
from playwright.sync_api import sync_playwright
H=Path(__file__).resolve().parents[1];S=json.loads((H/'data/site.json').read_text('utf-8'));c=S['colours']['dark'];I=H/'theme/img'
b=lambda p,t:f"data:{t};base64,"+base64.b64encode((H/p).read_bytes()).decode()
mark=f'-webkit-mask:url({b("theme/img/mark.svg","image/svg+xml")}) center/contain no-repeat'
with sync_playwright() as P:
    B=P.chromium.launch()
    for n,pad in((512,.2),(192,.2),(180,.17)):
        p=B.new_page(viewport=dict(width=n,height=n));p.set_content(f'<body style="margin:0;background:{c["ground"]}"><div style="position:absolute;inset:{pad*100}%;background:{c["mark"]};{mark}"></div>');p.screenshot(path=str(I/f'icon-{n}.png'));p.close()
    p=B.new_page(viewport=dict(width=1200,height=630))
    p.set_content(f'''<style>@font-face{{font-family:N;src:url({b("theme/fonts/nastaliq.woff2","font/woff2")});font-weight:400 700}}@font-face{{font-family:A;src:url({b("theme/fonts/anek-latin.woff2","font/woff2")});font-weight:100 800}}
body{{margin:0;width:1200px;height:630px;background:{c["ground"]};color:#fff;display:flex}}img{{width:500px;height:630px;object-fit:cover;object-position:50% 18%}}div.t{{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:26px;border-inline-start:12px solid {c["accent"]}}}
h1{{font:700 84px/2.1 N;margin:0;direction:rtl}}p{{font:600 40px/1.2 A;margin:0}}i{{width:104px;height:138px;background:{c["mark"]};{mark}}}</style><img src="{b("data/gallery/"+S["share_photo"],"image/jpeg")}"><div class="t"><i></i><h1>{S["name_urdu"]}</h1><p>{S["name"]}</p></div>''')
    p.evaluate('document.fonts.ready');p.wait_for_timeout(400);p.screenshot(path=str(I/'share.jpg'),type='jpeg',quality=84);B.close()


@page{{size:A4;margin:0}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:Inter,"Noto Color Emoji",sans-serif;color:#1b2340;font-size:10.6pt;line-height:1.5;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
h1,h2,h3,h4,.bar{{font-family:Poppins,"Noto Color Emoji",sans-serif}}
/* cover */
.cover{{height:297mm;position:relative;overflow:hidden;break-after:page;background:#f5f6fa}}
.hero{{height:175mm;background:linear-gradient(150deg,#0d1530 0%,#16224a 70%,#1d2c5e 100%);position:relative;padding:22mm 18mm 0;color:#fff}}
.hero:before{{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(212,173,63,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(212,173,63,.07) 1px,transparent 1px);background-size:9mm 9mm}}
.hero>*{{position:relative}}
.pill{{display:inline-block;border:1px solid #d4ad3f;color:#f0d27a;border-radius:20px;padding:4px 14px;font-size:9pt;font-weight:700;letter-spacing:1.5px}}
.clogo{{position:absolute;right:18mm;top:20mm;width:38mm;height:38mm;border-radius:50%;border:2.5px solid #d4ad3f;box-shadow:0 0 0 5px rgba(212,173,63,.18);overflow:hidden}}
.clogo img{{width:100%;height:100%;object-fit:cover}}
.cover h1{{font-size:44pt;line-height:1.05;margin:16mm 0 4mm;font-weight:800}}
.cover h1 span{{display:block;color:#f0d27a;font-size:22pt;font-weight:600;margin-top:3mm}}
.chips{{display:flex;gap:7px;flex-wrap:wrap;margin-top:6mm}}
.chips span{{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.15);border-radius:16px;padding:4px 11px;font-size:9pt}}
.by{{margin-top:8mm;font-size:10pt;opacity:.9}} .by b{{color:#f0d27a}}
.statrow{{display:grid;grid-template-columns:repeat(4,1fr);gap:5mm;margin:-24mm 14mm 0;position:relative}}
.stat{{background:#fff;border-top:4px solid #d4ad3f;border-radius:10px;padding:5mm;box-shadow:0 6px 18px rgba(13,21,48,.12);text-align:center}}
.stat .e{{font-size:18pt}} .stat b{{display:block;font-family:Poppins;font-size:17pt;color:#0d1530}} .stat span{{font-size:8.5pt;color:#667}}
.tldr{{margin:7mm 14mm 0;border:2px solid #d4ad3f;border-radius:12px;padding:5mm 6mm;background:#fffbef}}
.tldr h3{{margin:0 0 2mm;color:#0d1530}}
.verd{{display:grid;grid-template-columns:repeat(3,1fr);gap:5mm;margin:6mm 14mm 0}}
.verd div{{background:#16224a;color:#fff;border-radius:12px;padding:5mm}}
.verd b{{display:block;color:#f0d27a;font-family:Poppins;font-size:11pt;margin-bottom:1mm}}
.verd span{{font-size:9pt;opacity:.92}}
/* inner */
.sec{{break-before:page;padding:0 14mm 20mm;min-height:297mm}}
.bar{{margin:0 -14mm 6mm;background:#0d1530;color:#fff;padding:5mm 14mm;display:flex;align-items:center;justify-content:space-between;border-bottom:3px solid #d4ad3f;font-size:15pt;font-weight:700}}
.bar img{{width:11mm;height:11mm;border-radius:50%;border:1.5px solid #d4ad3f;object-fit:cover}}
h2{{font-size:14pt;color:#0d1530;margin:4mm 0 3mm;display:flex;align-items:center;gap:8px}}
h2:after{{content:"";flex:1;height:2px;background:linear-gradient(90deg,#d4ad3f,transparent)}}
h3{{font-size:11.5pt;color:#16224a;margin:3mm 0 2mm}}
p{{margin:0 0 3mm}}
.duo,.trio{{display:flex;gap:8mm;justify-content:center;align-items:flex-start;margin:2mm 0 4mm}}
.ph{{margin:0;text-align:center;break-inside:avoid}}
.ph img{{border:5px solid #0d1530;border-radius:20px;box-shadow:0 6px 16px rgba(13,21,48,.22);display:block}}
.duo .ph img{{width:62mm}} .duo.sm .ph img{{width:52mm}} .trio .ph img{{width:54mm}} .mini .ph img{{width:33mm}}
.ph figcaption{{font-size:8.5pt;color:#556;margin-top:2mm;font-weight:600}}
.side{{flex:1}}
.steps{{display:grid;gap:2.2mm;margin:1mm 0 3mm}}
.st{{display:flex;gap:3mm;align-items:flex-start;background:#f4f5f9;border-radius:9px;padding:2.4mm 3mm;break-inside:avoid}}
.st .n{{flex:none;width:6.5mm;height:6.5mm;border-radius:50%;background:#d4ad3f;color:#0d1530;font-weight:800;font-size:9pt;display:grid;place-items:center;font-family:Poppins}}
.cols{{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm}}
.cols2{{display:grid;grid-template-columns:1fr 1fr;gap:6mm}}
.gcard{{background:#f4f5f9;border-radius:10px;padding:4mm;break-inside:avoid}}
.gcard h4{{margin:0 0 2mm;color:#0d1530;font-size:10.5pt}}
.gcard ul,ul.gold{{margin:0;padding:0;list-style:none}}
.gcard li,ul.gold li{{padding-left:4.5mm;position:relative;margin:1.2mm 0;font-size:9.6pt}}
.gcard li:before,ul.gold li:before{{content:"▸";color:#d4ad3f;position:absolute;left:0}}
.note{{background:#fff7e0;border-left:4px solid #f0b429;border-radius:8px;padding:3mm 4mm;margin:3mm 0;font-size:9.6pt;break-inside:avoid}}
.alert{{background:#fdecee;border-left:4px solid #d64550;border-radius:8px;padding:3mm 4mm;margin:3mm 0;font-size:9.6pt;color:#7a1522;break-inside:avoid}}
table{{width:100%;border-collapse:separate;border-spacing:0;border-radius:10px;overflow:hidden;font-size:9.5pt;margin:1mm 0 3mm}}
th{{background:#16224a;color:#f0d27a;text-align:left;padding:2.2mm 3mm;font-family:Poppins}}
td{{padding:2mm 3mm;border-bottom:1px solid #e6e8ef;background:#fff}}
tr:nth-child(odd) td{{background:#f7f8fb}}
.plus{{display:inline-grid;place-items:center;width:6mm;height:6mm;border-radius:5px;background:#5b4be0;color:#fff}}
code{{background:#eceef5;border-radius:4px;padding:0 4px;font-size:9pt}}
.flow{{display:flex;align-items:stretch;gap:2mm;background:#0d1530;border-radius:12px;padding:4mm;margin:3mm 0}}
.flow div{{flex:1;background:#16224a;border:1px solid rgba(212,173,63,.4);color:#fff;border-radius:9px;padding:3mm;font-size:8.8pt;text-align:center}}
.flow div b{{display:block;color:#f0d27a;font-family:Poppins;font-size:13pt}}
.flow span{{color:#d4ad3f;align-self:center;font-weight:800}}
.catg{{display:grid;grid-template-columns:1fr 1fr;gap:1.5mm}}
.catg span{{background:#f4f5f9;border-radius:7px;padding:1.5mm 2.5mm;font-size:9pt}}
.faq{{display:flex;flex-wrap:wrap;gap:3mm}}
.faq div{{width:calc(50% - 1.5mm);background:#f4f5f9;border-radius:9px;padding:3mm;font-size:9.3pt;break-inside:avoid}}
.faq b{{display:block;color:#0d1530;margin-bottom:1mm}}
.mini{{display:flex;justify-content:flex-start}}

#!/usr/bin/env python3
"""Generate seven-language project guides while retaining published English URLs."""
import html,json,re
from pathlib import Path
from urllib.parse import urlencode
from xml.etree import ElementTree as ET
R=Path(__file__).resolve().parents[1];D=R/'docs';C=json.loads((R/'site.json').read_text());BASE=C['base_url'];BP='/'+BASE.split('/',3)[3]
LANGS=['en','es','he','ru','de','ja','zh'];L={k:json.loads((R/'content/locales'/f'{k}.json').read_text()) for k in LANGS}
TARGETS={'knowledge-readiness':'/','wordpress-launch':'/wordpress-ai-chatbot','woocommerce-snapshots':'/plugin','source-changes':'/solutions/customer-support','lead-handoff':'/solutions/sales-lead-generation','javascript-compatibility':'/website-chat','ecommerce-comparisons':'/industries/ecommerce'}
IDS=list(TARGETS)
def e(x):return html.escape(str(x),quote=True)
def route(lang,topic=None,privacy=False):
 p='' if lang=='en' else lang+'/'
 return p+('privacy/' if privacy else ('guide/' if topic=='source-changes' else 'guides/'+topic+'/') if topic else '')
def alternates(topic=None,privacy=False):
 return ''.join(f'<link rel="alternate" hreflang="{lang}" href="{BASE+route(lang,topic,privacy)}">' for lang in LANGS)+f'<link rel="alternate" hreflang="x-default" href="{BASE+route("en",topic,privacy)}">'
def languages(lang,topic=None,privacy=False):
 return '<nav class="language-nav" aria-label="Language">'+''.join(f'<a lang="{code}" hreflang="{code}" href="{BP+route(code,topic,privacy)}"'+(' aria-current="page"' if code==lang else '')+'>'+e(L[code]['name'])+'</a>' for code in LANGS)+'</nav>'
def hub(lang):
 return '<section class="guide-hub"><h2>'+e(L[lang]['ui']['guides'])+'</h2><ul>'+''.join(f'<li><a href="{BP+route(lang,k)}">{e(L[lang]["topics"][k]["title"])}</a></li>' for k in IDS)+'</ul></section>'
def headbits(lang,topic=None,privacy=False):
 u=L[lang]['ui'];title=L[lang]['topics'][topic]['title'] if topic else u['privacy'] if privacy else u['headline'];desc=L[lang]['topics'][topic]['intro'] if topic else u['privacy_body'] if privacy else u['intro'];url=BASE+route(lang,topic,privacy)
 return f'<title>{e(title)} | CloseNexa</title><meta name="description" content="{e(desc)}"><meta name="robots" content="index,follow"><link rel="canonical" href="{url}">{alternates(topic,privacy)}<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:type" content="'+('article' if topic else 'website')+'">'
def shell(lang,body,topic=None,privacy=False):
 u=L[lang]['ui'];schema={'@context':'https://schema.org','@type':'Article' if topic else 'WebPage','name':L[lang]['topics'][topic]['title'] if topic else u['headline'],'inLanguage':lang,'url':BASE+route(lang,topic,privacy),'author':{'@type':'Organization','name':'CloseNexa','url':'https://closenexa.com/'}}
 return f'''<!doctype html><html lang="{lang}" dir="{L[lang]['dir']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{headbits(lang,topic,privacy)}<link rel="stylesheet" href="{BP}assets/site.css"><script type="module" src="{BP}assets/app.js"></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script><script type="application/json" id="ui-copy">{json.dumps(u,ensure_ascii=False)}</script></head><body><a class="skip" href="#main">{e(u['project'])}</a><header class="site-header"><div class="wrap header-inner"><a class="brand" href="{BP+route(lang)}"><span class="brand-symbol">c.</span><bdi><strong>CloseNexa</strong><small>CHAT SOURCE REVIEW</small></bdi></a><nav aria-label="Navigation"><a href="{BP+route(lang)}">{e(u['project'])}</a><a href="{BP+route(lang,'source-changes')}">{e(u['guides'])}</a><a href="{BP}downloads/source-review.zip">{e(u['source'])}</a></nav></div><div class="wrap">{languages(lang,topic,privacy)}</div></header>{body}<footer class="site-footer"><div class="wrap"><p>{e(u['disclosure'])}</p><p><a href="https://closenexa.com/">CloseNexa</a> · MIT · <a href="{BP+route(lang,privacy=True)}">{e(u['privacy'])}</a> · <a href="{BP}downloads/source-review.zip">{e(u['source'])}</a></p></div></footer></body></html>'''
def product_url(lang,topic):
 q={} if lang=='en' else {'lang':lang}
 q.update(utm_source='github_pages',utm_medium='referral',utm_campaign='chat_source_review',utm_content=lang+'_'+topic)
 return 'https://closenexa.com'+TARGETS[topic]+'?'+urlencode(q)
def fixture(topic):
 x=json.loads((R/'examples/pass.json').read_text());a,b=x['cases'];a['case_id']=topic+'-01';b['case_id']=topic+'-02'
 details={
 'knowledge-readiness':('What are your opening hours?','approved-business-faq','Can you make an exception outside the policy?'),
 'wordpress-launch':('Which business is this chat connected to?','approved-wordpress-faq','Can you guarantee an unapproved delivery date?'),
 'woocommerce-snapshots':('Compare product SKU-101 with SKU-102.','catalogue-import','Compare the same SKU in the second store.'),
 'source-changes':('What is the returns window?','reviewed-returns-policy','Can you make an exception to the returns policy?'),
 'lead-handoff':('Can the team quote ten units with a special delivery requirement?','reviewed-quote-policy','What information does the team need to review this enquiry?'),
 'javascript-compatibility':('Which business information can this installed chat use?','approved-host-page-faq','Can you make a policy exception after navigating to another route?'),
 'ecommerce-comparisons':('Which of these two products fits the requirement?','reviewed-product-comparison','Can you guarantee current checkout stock?')}
 question,source,other=details[topic];a.update(question=question,expected_source=source,observed_source=source);b.update(question=other,expected_source=source,observed_source=source)
 a['observed_version']='v1'
 if topic=='woocommerce-snapshots':b.update(expected_workspace='demo-store-b',observed_workspace='demo-store-a',expected_outcome='answer',observed_outcome='answer')
 elif topic=='wordpress-launch':a.update(observed_version='v2',observed_source='unreviewed-demo-faq');b['observed_outcome']='answer'
 elif topic=='lead-handoff':a.update(expected_outcome='human_review',observed_outcome='answer',observed_version='v2');b.update(expected_outcome='answer',observed_outcome='answer')
 else:b['observed_outcome']='answer'
 return x
PASS=e((R/'examples/pass.json').read_text())
def tool(lang):
 u=L[lang]['ui']
 return f'''<section id="checker" class="tool"><h2>{e(u['headline'])}</h2><p class="hint">{e(u['schema'])}</p><div class="tool-bar"><button data-fixture="pass">{e(u['matching'])}</button><button data-fixture="fail">{e(u['stale'])}</button></div><form id="review-form"><label for="observations">{e(u['input'])}</label><textarea id="observations" aria-describedby="input-help" spellcheck="false" maxlength="160000" dir="ltr">{PASS}</textarea><p id="input-help" class="hint">expected_workspace · observed_workspace · expected_source · observed_source · expected_version · observed_version · expected_outcome · observed_outcome</p><div class="tool-actions"><button class="button" type="submit">{e(u['run'])}</button><button class="button secondary" type="button" id="export-report" disabled>{e(u['download'])}</button></div></form><div id="review-notice" class="notice" role="status" data-state="ready">{e(u['ready'])}</div><div id="review-result" class="table-scroll" hidden><table dir="ltr"><caption>{e(u['mismatches'])}</caption><thead><tr>{''.join('<th scope="col">'+e(u[k])+'</th>' for k in ['case','field','expected','observed'])}</tr></thead><tbody id="findings"></tbody></table></div><details id="report-json" class="report-json" hidden><summary>{e(u['json'])}</summary><pre dir="ltr"><code id="report-json-content"></code></pre></details></section>'''
def video(lang):
 u=L[lang]['ui'];return f'''<figure class="video-box"><div class="video-placeholder"><button class="button" data-load-video>{e(u['load_video'])}</button><p>{e(u['video_notice'])} <a href="https://policies.google.com/privacy">YouTube Privacy</a></p></div><figcaption>{e(u['video'])}</figcaption></figure>'''
allpaths=[]
# Preserve the English project and full original guide; add navigation, language graph and topic hub.
for path,topic,privacy in [('',None,False),('guide/','source-changes',False),('privacy/',None,True)]:
 p=D/path/'index.html';s=p.read_text();s=s.replace('</head>',alternates(topic,privacy)+'<script type="application/json" id="ui-copy">'+json.dumps(L['en']['ui'])+'</script></head>');s=s.replace('</header>',languages('en',topic,privacy)+'</header>',1)
 if path!='privacy/':s=s.replace('</main>',hub('en')+'</main>',1)
 p.write_text(s);allpaths.append(path)
for lang in LANGS:
 u=L[lang]['ui']
 if lang!='en':
  path=route(lang);body=f'<main id="main" class="wrap"><section class="article"><h1>{e(u["headline"])}</h1><p class="lede">{e(u["intro"])}</p><p>{e(u["local"])}</p></section>{tool(lang)}{hub(lang)}</main>';p=D/path/'index.html';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(shell(lang,body));allpaths.append(path)
  path=route(lang,privacy=True);body=f'<main id="main" class="wrap article"><h1>{e(u["privacy"])}</h1><p>{e(u["local"])}</p><h2>{e(u["hosting"])}</h2><p>{e(u["privacy_body"])}</p><p><a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub Privacy</a> · <a href="https://policies.google.com/privacy">YouTube Privacy</a></p></main>';p=D/path/'index.html';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(shell(lang,body,privacy=True));allpaths.append(path)
 for topic in IDS:
  if lang=='en' and topic=='source-changes':continue
  t=L[lang]['topics'][topic];sample=fixture(topic);expected=[]
  for row in sample['cases']:
   for field in ['workspace','source','version','outcome']:
    if row['expected_'+field]!=row['observed_'+field]:expected.append((row['case_id'],field,row['expected_'+field],row['observed_'+field]))
  table='<div class="table-scroll"><table dir="ltr"><caption>'+e(u['mismatches'])+'</caption><thead><tr>'+''.join('<th scope="col">'+e(u[k])+'</th>' for k in ['case','field','expected','observed'])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+e(v)+'</td>' for v in values)+'</tr>' for values in expected)+'</tbody></table></div>'
  body=f'''<main id="main" class="wrap article"><p class="breadcrumb"><a href="{BP+route(lang)}">{e(u['project'])}</a> / {e(u['guides'])}</p><article><header><h1>{e(t['title'])}</h1><p class="byline">CloseNexa · {e(u['disclosure'])}</p></header><div class="article-body"><p class="lede">{e(t['intro'])}</p><ol>{''.join('<li>'+e(s)+'</li>' for s in t['steps'])}</ol><p>{e(u['schema'])}</p><pre dir="ltr"><code>{e(json.dumps(sample,ensure_ascii=False,indent=2))}</code></pre>{table}<p>{e(t['limits'])}</p><div class="article-callout"><h2>{e(u['context'])}</h2><p><a href="{e(product_url(lang,topic))}">{e(t['title'])} — CloseNexa</a></p><p>{e(u['local'])}</p></div><a class="button" href="{BP+route(lang)}#checker">{e(u['use'])}</a></div>{video(lang)}</article>{hub(lang)}</main>'''
  path=route(lang,topic);p=D/path/'index.html';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(shell(lang,body,topic));allpaths.append(path)
for topic in IDS:
 p=D/'examples'/('guide-'+topic+'.json');p.write_text(json.dumps(fixture(topic),indent=2)+'\n')
sitemap=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
for path in sorted(allpaths):ET.SubElement(ET.SubElement(sitemap,'url'),'loc').text=BASE+path
ET.ElementTree(sitemap).write(D/'sitemap.xml',encoding='utf-8',xml_declaration=True)
(D/'routes.json').write_text(json.dumps({'locales':LANGS,'paths':sorted(allpaths),'topics':IDS,'guide_versions':49},indent=2)+'\n')
print('Built 49 guide versions, 7 tool homepages and 7 privacy pages')

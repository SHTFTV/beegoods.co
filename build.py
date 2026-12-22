from pathlib import Path
from html import escape as E
from urllib.parse import quote
import json,shutil,textwrap
from PIL import Image,ImageOps,ImageDraw,ImageFont
from articles import ARTICLES
ROOT=Path(__file__).parent
OUT=ROOT/'public';OUT.mkdir(exist_ok=True)
if (ROOT/'media').exists(): shutil.copytree(ROOT/'media',OUT/'media',dirs_exist_ok=True)
for n in ['style.css','site.js']:shutil.copy(ROOT/n,OUT/n)
URL='https://beegoods.co';EMAIL='frameinsteel@gmail.com';DATE='2026-10-17';STAMP='2026-10-17T16:28:00Z'
bee='<svg class="bee" viewBox="0 0 100 80" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><ellipse cx="34" cy="25" rx="19" ry="13" transform="rotate(32 34 25)" stroke="currentColor" stroke-width="2.5"/><ellipse cx="66" cy="25" rx="19" ry="13" transform="rotate(-32 66 25)" stroke="currentColor" stroke-width="2.5"/><ellipse cx="50" cy="49" rx="28" ry="20" fill="currentColor"/><path d="M42 30v38M57 30v38" stroke="#1d382d" stroke-width="8"/><path d="m22 49-9 1m65-1 9 1M42 16l-6-9m22 9 6-9" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/></svg>'
logo=f'<span class="brand">{bee}<span class="wordmark">BeeGoods<span style="color:#b27d14">.</span></span></span>'
(OUT/'logo.svg').write_text(bee.replace('aria-hidden="true"','role="img" aria-label="BeeGoods bee emblem"').replace('currentColor','#b27d14'))
HEADER=f'<a class="skip" href="#main">Skip to content</a><header class="site-head"><a class="brand" href="/" aria-label="BeeGoods home">{bee}<span class="wordmark">BeeGoods.</span></a><nav aria-label="Main navigation"><a href="/honey/">Honey</a><a href="/home-goods/">Home goods</a><a href="/our-story/">Our story</a><a href="/journal/">Journal</a><a class="pill" href="/contact/">Say hello ↗</a></nav></header>'
FOOTER=f'<section class="closing"><div class="kicker">THE NEXT LITTLE BUZZ</div><h2>Good things<br/>are growing here.</h2><p>Follow the collection as it takes shape. Or introduce something you make, with a story worth sharing.</p><a class="button light" href="/contact/">Start a conversation ↗</a></section><footer class="footer"><div class="wrap"><div>{logo}<p>Bee-inspired goods. Thoughtful everyday moments.<br/>A developing collection, connected to Med Bee Tate.</p><small>© 2026 BeeGoods.co · An Industry Army Marketing brand.</small></div><nav aria-label="Explore"><b>EXPLORE</b><a href="/honey/">Honey & the table</a><a href="/home-goods/">Wax & home goods</a><a href="/gifts/">Thoughtful gifts</a><a href="/for-makers/">For makers</a><a href="/journal/">The journal</a></nav><nav aria-label="Connected brands"><b>THE WIDER HIVE</b><a href="https://medbeetate.com">Med Bee Tate ↗</a><a href="https://treatments.tv">Treatments.tv ↗</a><a href="https://www.livingwellfestivals.com">Living Well Festivals ↗</a><a rel="nofollow" href="https://www.industryarmymarketing.com/">Powered by Industry Army Marketing</a><a href="/privacy/">Privacy & contact</a><a href="/credits/">Visual credits</a></nav></div></footer><details class="floater"><summary>BeeGoods · Say hello</summary><div class="inside"><div class="kicker">A LITTLE INTRODUCTION</div><h3>Meet the<br/>next collection.</h3><p>Collection questions, maker introductions and launch enquiries.</p><a class="button" href="mailto:{EMAIL}?subject=BeeGoods%20enquiry">Email the launch team ↗</a><p class="note">Opens your email app. Sending a message does not place an order or subscribe you automatically.</p></div></details>'
SOURCES={'bees':('https://www.pexels.com/video/honey-bee-on-a-flower-5299949/','Brent Olson / Pexels'),'honey':('https://www.pexels.com/video/a-person-dipping-a-honey-dipper-in-a-jar-of-honey-8802319/','Mike Jones / Pexels'),'craft':('https://www.pexels.com/video/a-person-making-candles-6747800/','Anna Shvets / Pexels')}
# Craft contributor credit is kept at platform level if not yet confirmed.
SOURCES['craft']=(SOURCES['craft'][0],'Pexels')
import datetime, re, hashlib
from email.utils import format_datetime
from zoneinfo import ZoneInfo

def released_history(records, existing, origin, prefix):
    """Read immutable published records supplied by the site's publisher.
    This is a renderer. It cannot promote, schedule or approve an article.
    """
    seen=set(existing)
    result=[]
    for item in records:
        if item.get('state') != 'published':
            continue
        slug=item['slug']
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug) or slug in seen:
            raise ValueError('Duplicate or invalid article slug')
        if item.get('url') != origin+prefix+slug+'/':
            raise ValueError('Article URL mismatch')
        stamp=datetime.datetime.fromisoformat(item['publishedAt'].replace('Z','+00:00'))
        if stamp.tzinfo is None or stamp>datetime.datetime.now(datetime.timezone.utc):
            raise ValueError('Future or ambiguous publication date')
        local=stamp.astimezone(ZoneInfo('America/Vancouver'))
        stamp=stamp.astimezone(datetime.timezone.utc)
        if not item.get('imageAlt') or not item.get('imageCredit'):
            raise ValueError('Missing image provenance')
        if not item.get('sources') or any(not r.get('url','').startswith('https://') or not r.get('title') for r in item['sources']):
            raise ValueError('Missing source references')
        seen.add(slug)
        result.append({**item,'publishedAt':stamp.isoformat().replace('+00:00','Z'),
                        'displayDate':local.strftime('%B ')+str(local.day)+local.strftime(', %Y'),
                        'date':local.date().isoformat(),'rssDate':format_datetime(stamp,usegmt=True)})
    return result

# Only render records already published by the authorised site owner.
# The original launch tuples have a fixed historic timestamp.
launch=ARTICLES
history_file=ROOT/'publication-history.json'
records=json.loads(history_file.read_text()) if history_file.exists() else []
extra=released_history(records, [a[0] for a in launch], URL, '/journal/')
extra.sort(key=lambda r:r['slug'])
extra.sort(key=lambda r:datetime.datetime.fromisoformat(r['publishedAt'].replace('Z','+00:00')),reverse=True)
released={r['slug']:r for r in extra}
for r in extra:
 if not re.fullmatch('[a-z0-9-]+',r['image']):raise ValueError('Bad image name')
 if not r['sections'] or any(not t.strip() for heading,t in r['sections']):raise ValueError('Empty article section')
 for key,asset,expected in [('imageSha256',OUT/'media'/(r['image']+'.jpg'),None),('shareSha256',OUT/'share'/('journal-'+r['slug']+'.jpg'),(1200,630))]:
  if hashlib.sha256(asset.read_bytes()).hexdigest()!=r[key]:raise ValueError('Image integrity mismatch')
  with Image.open(asset) as im:
   if (expected and im.size!=expected) or (not expected and (im.width<1600 or im.height<900)):raise ValueError('Image dimensions')
   im.verify()
def time_for(slug):
 r=released.get(slug)
 return '<time datetime="'+r['publishedAt']+'">'+r['displayDate']+'</time>' if r else '<time datetime="2026-10-17">October 17, 2026</time>'
def mod_for(path):
 if path in ('/','/journal/','/credits/') and extra:return extra[0]['date']
 if path.startswith('/journal/'):return released.get(path.strip('/').split('/')[-1],{}).get('date',DATE)
 return DATE
new_items=[(r['slug'],r['title'],r['category'],r['image'],r['description'],r['sections']) for r in extra]
ARTICLES=new_items+launch
ARTICLES.sort(key=lambda a:datetime.datetime.fromisoformat(released.get(a[0],{}).get('publishedAt',STAMP).replace('Z','+00:00')),reverse=True)
PAGES=[]
font='/System/Library/Fonts/Supplemental/Georgia.ttf';bold='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
def share(slug,title,category,image):
 if slug.startswith('journal-') and slug[8:] in released:return '/share/'+slug+'.jpg'
 d=OUT/'share';d.mkdir(exist_ok=True)
 im=Image.new('RGB',(1200,630),'#1d382d');pic=Image.open(OUT/'media'/f'{image}.webp').convert('RGB');pic=ImageOps.fit(pic,(510,630));im.paste(pic,(690,0));draw=ImageDraw.Draw(im);draw.text((55,47),'BeeGoods.',font=ImageFont.truetype(font,43),fill='#edb851');draw.text((55,139),category.upper()[:40],font=ImageFont.truetype(bold,15),fill='#e9d8a6');y=193
 for line in textwrap.wrap(title,23):draw.text((55,y),line,font=ImageFont.truetype(font,46),fill='#fff8e7');y+=57
 draw.text((55,570),'BEEGOODS.CO  /  THE NEXT LITTLE BUZZ',font=ImageFont.truetype(bold,13),fill='#d7dfca');im.save(d/f'{slug}.jpg',quality=90)
 return f'/share/{slug}.jpg'
def page(path,title,description,body,image='collection-concept',category='Bee-inspired goods',article=False):
 slug=path.strip('/').replace('/','-') or 'home';og=share(slug,title,category,image);canonical=URL+path
 stamp=released.get(path.strip('/').split('/')[-1],{}).get('publishedAt',STAMP) if article else STAMP
 ld=[{'@context':'https://schema.org','@type':'Organization','@id':URL+'/#organization','name':'BeeGoods','url':URL,'logo':URL+'/logo.svg','parentOrganization':{'@type':'Organization','name':'Industry Army Marketing','url':'https://www.industryarmymarketing.com'}}]
 ld.append({'@context':'https://schema.org','@type':'BlogPosting' if article else 'WebPage','headline':title,'name':title,'description':description,'url':canonical,'image':URL+og,'inLanguage':'en-CA','publisher':{'@id':URL+'/#organization'},**({'datePublished':stamp,'dateModified':stamp,'author':{'@type':'Organization','name':'BeeGoods Editorial'}} if article else {})})
 ld.append({'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'BeeGoods','item':URL},{'@type':'ListItem','position':2,'name':title,'item':canonical}]})
 robots='noindex,follow' if path=='/404/' else 'index,follow,max-image-preview:large'
 html=f'<!doctype html><html lang="en-CA"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{E(title)} | BeeGoods</title><meta name="description" content="{E(description)}"><link rel="canonical" href="{canonical}"><meta name="robots" content="{robots}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(description)}"><meta property="og:type" content="{"article" if article else "website"}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{URL+og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{E(title)} — BeeGoods editorial card"><meta property="og:locale" content="en_CA"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{URL+og}"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(description)}"><link rel="icon" href="/logo.svg" type="image/svg+xml"><link rel="stylesheet" href="/style.css"><script type="application/ld+json">{json.dumps(ld)}</script></head><body>{HEADER}<main id="main">{body}</main>{FOOTER}<script src="/site.js" defer></script></body></html>'
 target=OUT/path.strip('/')/'index.html';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(html);PAGES.append((path,title,description,og,article))
def video_break(key,kicker,title,text):
 source,credit=SOURCES[key]
 return f'<section class="video-break" data-topic="{key}" aria-label="{E(title)}"><video muted loop playsinline preload="none" poster="/media/{key}.webp"><source src="/media/{key}.mp4" type="video/mp4"></video><div class="break-copy"><div class="kicker">{E(kicker)}</div><h2>{E(title)}</h2><p>{E(text)}</p></div><button class="motion" type="button" aria-pressed="false" aria-label="Pause {E(kicker)} video">Pause video</button><small>Illustrative footage · <a href="{source}" target="_blank" rel="noopener">{credit} ↗</a> · Not BeeGoods products or apiary.</small></section>'
def card(a):
 slug,title,cat,img,desc,_=a
 return f'<a class="card" href="/journal/{slug}/"><img src="/share/journal-{slug}.jpg" width="1200" height="630" loading="lazy" alt="{E(title)} — illustrated editorial guide"><div class="card-body"><div class="kicker">{E(cat)}</div>{time_for(slug)}<h3>{E(title)}</h3><p>{E(desc)}</p><span class="read">Read the story ↗</span></div></a>'
def pagehero(title,desc,cat,img,slug):
 if slug.startswith('journal-') and slug[8:] in released:
  r=released[slug[8:]]
  return f'<div class="wrap page-hero"><div class="kicker">{E(cat)} / BEEGOODS</div><h1>{E(title)}</h1><p>{E(desc)}</p><figure class="page-visual"><img src="/media/{img}.jpg" width="1672" height="941" style="height:auto;max-height:none" alt="{E(r["imageAlt"])}"><figcaption>{E(r["imageCredit"])}</figcaption></figure></div>'

 # Each page has its own labelled explanatory hero / share visual.
 return f'<div class="wrap page-hero"><div class="kicker">{E(cat)} / BEEGOODS</div><h1>{E(title)}</h1><p>{E(desc)}</p><figure class="page-visual"><img src="/share/{slug}.jpg" width="1200" height="630" alt="{E(title)} — BeeGoods editorial visual"><figcaption>BeeGoods editorial design. {"AI-generated collection concept; illustrative goods, not confirmed stock." if img in ["collection-concept","wax-concept","medbeetate-space","medbeetate-merch"] else "Illustrative stock frame from the credited Pexels footage; not BeeGoods stock or production."}</figcaption></figure></div>'
# Journal pages first, so homepage cards are always backed by real published pages.
for a in ARTICLES:
 slug,title,cat,img,desc,sections=a
 body=pagehero(title,desc,cat,img,'journal-'+slug)+f'<article class="article"><p class="note">BeeGoods Editorial · {time_for(slug)}</p>'
 for heading,text in sections:
  body+='<h2>'+E(heading)+'</h2>'+''.join('<p>'+E(piece)+'</p>' for piece in text.split('\n\n'))
 if slug in released:
  body+='<h2>Sources and further reading</h2><ul>'+''.join('<li><a href="'+E(ref['url'])+'">'+E(ref['title'])+'</a></li>' for ref in released[slug]['sources'])+'</ul>' 
 if slug=='honey-label-questions':body+='<p class="note">Official reference: <a href="https://inspection.canada.ca/en/food-labels/labelling/industry/honey">CFIA honey labelling requirements</a>.</p>'
 body+='<p>Explore <a href="/honey/">honey</a>, <a href="/home-goods/">home goods</a> or <a href="/for-makers/">introduce your work</a>. <a href="/contact/">Send a collection enquiry ↗</a></p></article><section class="wrap related"><div class="kicker">KEEP EXPLORING</div><div class="cards">'+''.join(card(x) for x in ARTICLES if x[0]!=slug)[:0]+'</div><a class="button outline" href="/journal/">Back to the journal ↗</a></section>'
 page('/journal/'+slug+'/',title,desc,body,img,cat,True)
hero=f'<section class="hero"><video muted loop playsinline preload="metadata" poster="/media/bees.webp"><source src="/media/bees.mp4" type="video/mp4"></video><div class="hero-content"><div class="kicker">FROM THE HIVE. INTO THE EVERYDAY.</div>{bee}<span class="wordmark">BeeGoods.</span><h1>A little more good.<br/>A little more buzz.</h1><p>Honey, wax and thoughtful little things.<br/>A new collection is taking shape.</p><div class="hero-actions"><a class="button light" href="#collection">Explore the direction ↓</a><a class="button outline" href="/our-story/">Meet BeeGoods ↗</a></div></div><button class="motion" type="button" aria-pressed="false" aria-label="Pause hero video">Pause video</button><div class="hero-credit">Illustrative bee footage · <a href="{SOURCES["bees"][0]}">Brent Olson / Pexels ↗</a> · Not our apiary.</div></section>'
body=hero+'<div class="wrap"><section class="intro" id="collection"><div><div class="kicker">THE START OF SOMETHING GOOD</div><h2>Small things.<br/>A story worth<br/><em>bringing home.</em></h2></div><div class="intro-copy"><p>Some ideas grow sideways. A wellness portal leads to a place to pause. That place sparks a collection for everyday life.</p><p><strong>BeeGoods is the next chapter beside Med Bee Tate.</strong> We’re exploring honey, wax, gifts and the makers behind them.</p><a href="/our-story/">Follow the thread ↗</a></div></section><div class="divider"><span>HONEY & THE TABLE</span><span>WAX & HOME</span><span>THOUGHTFUL GIFTS</span><span>COLLECTION IN DEVELOPMENT</span></div></div>'
body+=video_break('honey','01 / HONEY & THE TABLE','The sweeter side of everyday.','A jar for the table. A moment to slow down. A story behind the spoon.')
body+='<div class="wrap content-block"><div class="collection-grid"><figure class="collection-feature"><img src="/media/collection-concept.webp" alt="Honey jars, wax candle and linen on an outdoor table, BeeGoods concept" loading="lazy"><figcaption>AI-generated launch concept. Collection direction, not confirmed stock.</figcaption></figure><div class="collection-info"><div class="kicker">A GOOD PLACE TO START</div><h3>Honey, with<br/>something to say.</h3><p>We want more than a pretty jar. Origin, maker, quantity and availability should be easy to understand.</p><p class="note">Honey and related goods are being explored. Products and prices will be confirmed before sales open.</p><a class="button" href="/honey/">Explore honey ↗</a></div></div></div>'
body+=video_break('craft','02 / WAX & HOME','Made for the little moments.','Objects with texture, warmth and a clear story. Meet the home-goods direction.')
body+='<div class="wrap content-block"><div class="split"><div><div class="kicker">A WARMER KIND OF EVERYDAY</div><h2>Less clutter.<br/>More character.</h2><p>Candles, wax-based objects and thoughtful handmade additions. We’re looking for goods that feel considered, with useful details behind the design.</p><a class="button" href="/home-goods/">Wax & home goods ↗</a></div><figure><img src="/media/wax-concept.webp" alt="Wax candles, soap and botanicals — collection concept" loading="lazy"><figcaption>AI-generated collection concept. Products and makers not yet confirmed.</figcaption></figure></div></div>'
body+=video_break('bees','03 / THOUGHTFUL CONNECTIONS','A gift. A maker. A new connection.','The good part is finding the thread that brings them together.')
body+='<div class="wrap content-block"><div class="cards"><a class="card" href="/gifts/"><img src="/share/gifts.jpg" alt="Thoughtful gifts — BeeGoods concept" loading="lazy"><div class="card-body"><div class="kicker">GIVE WITH A LITTLE THOUGHT</div><h3>A small gesture.<br/>A good story.</h3><p>Explore the gift direction, from a thank-you to a shared occasion.</p><span class="read">Discover gifts ↗</span></div></a><a class="card" href="/for-makers/"><img src="/share/for-makers.jpg" alt="Maker introductions — BeeGoods" loading="lazy"><div class="card-body"><div class="kicker">FOR THE PEOPLE WHO MAKE</div><h3>Making something<br/>worth meeting?</h3><p>Introduce your goods, your process and the practical details.</p><span class="read">Say hello ↗</span></div></a><a class="card" href="https://medbeetate.com"><img src="/media/medbeetate-space.webp" alt="Med Bee Tate greenhouse and rest-space concept" loading="lazy"><div class="card-body"><div class="kicker">THE WIDER HIVE</div><h3>A place<br/>to pause.</h3><p>Meet Med Bee Tate, the developing bee-inspired space in Langley.</p><span class="read">Explore the concept ↗</span></div></a></div><p class="note">Collection and greenhouse visuals are generated concepts. Maker enquiries do not guarantee inclusion.</p></div>'
body+='<section class="journal"><div class="wrap"><div class="section-head"><div><div class="kicker">THE BEEGOODS JOURNAL</div><h2>A little food<br/>for thought.</h2><p class="note">Latest content: '+time_for(ARTICLES[0][0])+'</p></div><a href="/journal/">All stories ↗</a></div><div class="cards">'+''.join(card(a) for a in (ARTICLES[:4] if extra else [ARTICLES[0],ARTICLES[1],ARTICLES[4],ARTICLES[7]]))+'</div></div></section>'
# Add home last once all page-specific cards have been written.
HOME=body
pages={
'honey':('Honey & the table','A good jar deserves a clear story.','honey',[('Start with the honey','Honey is the first collection direction we are exploring. We want the product, origin, maker and quantity to be easy to understand when a range is confirmed.'),('A collection, taking shape','Images introduce the mood. Product sourcing, ingredients where relevant, sizes, prices and availability will be confirmed before sales open. There are no orders or online checkout at this stage.'),('Something you would like to see?','Tell us whether you are interested in a table honey, a gift or introducing a product you make. A useful first message helps us develop the range around real questions.')]),
'home-goods':('Wax, warmth & everyday goods','Objects with texture. Details that make sense.','wax-concept',[('Meet the home-goods direction','We are exploring wax-based objects, candles and considered handmade additions for the home. The aim is a small, coherent collection with a clear purpose for each item.'),('Material matters','A finished product needs a precise material description, size and relevant care information. We will not infer composition or a certification from a concept image, colour or product name.'),('Made something that fits?','Introduce the specific goods you make, the current stage of the range and the product information available. An introduction starts a conversation; it is not a confirmed listing or purchase commitment.')]),
'gifts':('Small gifts. Good stories.','Thoughtful gestures, with a little buzz.','collection-concept',[('Start with the occasion','A thank-you, a welcome, a shared table or a gathering: tell us what the gift is for. The occasion gives the collection direction more meaning than a box filled with unrelated things.'),('Make it personal and practical','Food, fragrance and material preferences matter. So do quantities, timing and the information that stays with the gift. Our gift direction is developing, with no pre-made sets or delivery dates confirmed yet.'),('Let’s talk about the idea','For a future gift enquiry, include the occasion, approximate quantity and the date you are working toward. We can discuss what is possible once products and supply details are confirmed.')]),
'our-story':('One idea leads to another.','Treatments.tv. Med Bee Tate. And now, BeeGoods.','bees',[('The thread between the brands','A health and wellness portal can reveal ideas that need a home of their own. Med Bee Tate develops a bee-inspired greenhouse and rest-space concept. BeeGoods carries the goods direction into everyday life.'),('A different job for each brand','Treatments.tv provides the wider health and wellness context. Med Bee Tate explores a place to pause. BeeGoods explores objects for the table, the home and thoughtful giving. Industry Army Marketing connects the creative and digital work.'),('Still building','This is the start of the BeeGoods story. We are developing a collection, inviting useful maker conversations and keeping the stage of each idea clear. Our artwork and stock footage are labelled; product availability will be confirmed before anything is offered for sale.')]),
'for-makers':('Make something worth meeting?','Introduce your goods and the story behind them.','craft',[('A focused introduction','Tell us which products you would like us to consider, who makes them and what makes the range fit a bee-inspired goods collection. Send a small selection of images you have permission to share.'),('Bring the details','Include the current stage of the product, materials or ingredients where relevant, sizes, packaging and the business contact we should reply to. Tell us which supply details are confirmed and which need discussion.'),('What happens next','Your message opens a conversation with the launch team. It does not guarantee a listing, establish a supplier relationship or create a purchase order. We will discuss any proposed collaboration and its details directly before confirming it.')]),
'privacy':('Privacy & clear next steps','A simple, enquiry-led launch site.','bees',[('When you send an enquiry','Our email links and enquiry builder open your own email app. Nothing is sent until you send that message. Your email provider and the receiving mailbox handle the message; there is no automatic newsletter enrolment or online order.'),('What to include','Use a business contact and share only the information needed for the enquiry. Do not send payment-card details or sensitive personal information. The launch team uses your message to respond and continue the conversation you started.'),('Site services and contact','The site is hosted on Vercel. Fonts are requested from Google Fonts, and normal hosting services may process technical request information. No advertising tracker or checkout is added by this build. For a question about your message, contact the launch team through the contact page.')])}
for slug,(title,desc,img,sections) in pages.items():
 body=pagehero(title,desc,'THE COLLECTION' if slug in ['honey','home-goods','gifts'] else 'THE WIDER HIVE',img,slug)+'<article class="article">'
 for heading,txt in sections:body+=f'<h2>{E(heading)}</h2><p>{E(txt)}</p>'
 body+='<p><a class="button" href="/contact/">Start a conversation ↗</a></p></article>'
 if slug=='our-story':body+='<div class="wrap related"><div class="cards"><a class="card" href="https://treatments.tv"><div class="card-body"><h3>Treatments.tv</h3><p>The health & wellness context.</p></div></a><a class="card" href="https://medbeetate.com"><div class="card-body"><h3>Med Bee Tate</h3><p>A developing place to pause.</p></div></a><a class="card" href="https://www.industryarmymarketing.com/blog/building-sideways-treatments-med-bee-tate-beegoods"><div class="card-body"><h3>Industry Army Marketing</h3><p>Read the story behind the connected brands.</p></div></a></div></div>'
 page('/'+slug+'/',title,desc,body,img)
page('/journal/','The BeeGoods journal','Ideas for the table, the home and the next little buzz. Explore the journal.',pagehero('A little food for thought.','Collection notes, maker stories and useful questions.','THE JOURNAL','bees','journal')+'<div class="wrap content-block"><p class="note">BeeGoods Editorial</p><div class="cards">'+''.join(card(a) for a in ARTICLES)+'</div></div>','bees')
contact=pagehero('Let’s start with hello.','Collection questions, maker introductions and the next good idea.','CONTACT','collection-concept','contact')+f'<div class="wrap content-block split"><div><h2>A useful first<br/>conversation.</h2><p>Tell us what you are interested in and how we can reply. Maker introductions are welcome.</p><a class="button" href="mailto:{EMAIL}?subject=BeeGoods%20enquiry">Email the launch team ↗</a><p class="note">The receiving contact is Colin’s existing portfolio inbox: {EMAIL}. Email links open a draft for you to send. No automatic signup or order.</p></div><form class="contact-box" id="enquiry"><div class="kicker">PREPARE AN ENQUIRY</div><label for="name">Your name</label><input id="name" name="name" autocomplete="name" required><label for="topic">What brings you here?</label><select id="topic" name="topic"><option>Collection question</option><option>Maker introduction</option><option>Future gifts enquiry</option><option>Launch updates request</option></select><label for="message">A little about your enquiry</label><textarea id="message" name="message" rows="4" required></textarea><button class="button" type="submit">Open email draft ↗</button><p class="note" id="email-status" role="status">This prepares an email on your device. Send it in your email app to contact us.</p></form></div>'
page('/contact/','Say hello to BeeGoods','Email the launch team about collection ideas, maker introductions and future gifts.',contact)
page('/','A little more good. A little more buzz.','BeeGoods is a developing bee-inspired goods brand: honey, wax, thoughtful gifts and maker stories, connected to Med Bee Tate.',HOME)
# A helpful 404 retains the brand and navigation.
notfound=pagehero('Let’s head back to the hive.','This page could not be found.','A LITTLE OFF THE PATH','bees','404')+'<div class="wrap content-block"><a class="button" href="/">BeeGoods home ↗</a></div>'
page('/404/','Page not found','Find your way back to the BeeGoods collection and journal.',notfound,'bees');shutil.copy(OUT/'404/index.html',OUT/'404.html')
page('/credits/','Visual credits','How BeeGoods distinguishes editorial concepts, stock footage and confirmed products.',pagehero('Picture the idea. Know the source.','How we distinguish editorial concepts, stock footage and confirmed products.','IMAGE SOURCES','collection-concept','credits')+'<article class="article"><p>Collection and wax still lifes were generated for BeeGoods as launch concepts. They do not show confirmed inventory. Med Bee Tate greenhouse and merchandise images are owner-supplied generated concepts.</p>'+''.join(f'<h2>{key.title()}</h2><p>Illustrative footage: <a href="{url}">{credit}</a>. Licensed through <a href="https://www.pexels.com/license/">Pexels</a>. This is not BeeGoods production or an owned apiary.</p>' for key,(url,credit) in SOURCES.items())+''.join('<h2>'+E(r['title'])+'</h2><p>'+E(r['imageCredit'])+'</p>' for r in extra)+'<p>Editorial layouts and the new BeeGoods wordmark and bee emblem were created for this launch.</p></article>','collection-concept')
(OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n')
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{URL}{p}</loc><lastmod>{mod_for(p)}</lastmod></url>' for p,*_ in PAGES if p!='/404/')+'</urlset>')
(OUT/'llms.txt').write_text('# BeeGoods.co\n\nA developing bee-inspired goods brand connected to Med Bee Tate and Industry Army Marketing. No online checkout, confirmed stock or open venue bookings are announced here.\n\n'+ '\n'.join(f'- [{title}]({URL}{path}): {desc}' for path,title,desc,*_ in PAGES if path!='/404/'))
(OUT/'rss.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>BeeGoods Journal</title><link>'+URL+'/journal/</link><description>BeeGoods launch stories and collection notes</description>'+''.join(f'<item><title>{E(a[1])}</title><link>{URL}/journal/{a[0]}/</link><guid>{URL}/journal/{a[0]}/</guid><pubDate>{released.get(a[0],{}).get("rssDate","Sat, 17 Oct 2026 16:28:00 GMT")}</pubDate><description>{E(a[4])}</description></item>' for a in ARTICLES)+'</channel></rss>')
(OUT/'build-evidence.json').write_text(json.dumps({'published':DATE,**({'latestArticlePublishedAt':extra[0]['publishedAt']} if extra else {}),'routes':len(PAGES),'journalArticles':len(ARTICLES),'cards':'1200x630 JPEG per route','checkout':False,'email':'mailto draft only; receipt not independently verified'},indent=2))
print(f'Built {len(PAGES)} routes, {len(ARTICLES)} articles and unique share cards.')


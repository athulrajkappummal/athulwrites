#!/usr/bin/env python3
"""Static site generator. Edit CONFIG + CONTENT, run `python3 build.py`, publish the `dist/` folder."""
import os,json,re,shutil,html,math
# ---------- CONFIG ----------
SITE="https://YOUR_DOMAIN"   # no trailing slash; set to real URL before launch (canonical, sitemap, schema)
BASE=""                      # "" for custom domain / user site; "/repo-name" for GitHub project pages
EMAIL="athulrajkappummal@gmail.com"    # replace with real address
FORM_ENDPOINT=""             # e.g. a Formspree/Basin URL; leave "" for mailto fallback
NEWS_ENDPOINT=""             # newsletter service form URL (Buttondown, MailerLite, etc.)
SOCIAL={"Instagram":"https://www.instagram.com/athulraj.k_/"}      # add profile URLs; empty ones are hidden
# ---------- CONTENT ----------
# Each book's "links" is a list of stores. Add as many as you like:  ("Store name", "https://...")  or  ("Store name", "https://...", "Custom button text")
# Long book pages: put text in content/<slug>.txt (first line = page title, blank line between paragraphs, "## " = heading).
AUTHOR="Athul Raj K."
TAGLINE="Some stories are written. Some are lived first."
BOOKS=[
 {"slug":"hi","title":"Hi...","cat":"Emotional Fiction","cover":"assets/hi-cover.jpg","status":"Published",
  "desc":"\"Hi...\" is a story about the beginning of a connection, the innocence of first feelings, and the experiences that help us understand love and ourselves.",
  "more":"A simple message becomes the beginning of an emotional journey. Through memories, relationships, and the passage of time, the story explores how even a small moment can leave a lasting impression.",
  "links":[("Google Play Books","https://play.google.com/store/books/details?id=bF-WEQAAQBAJ","Read on Google Play"),("Amazon","https://www.amazon.in/dp/B0FFCP3L1N","Find on Amazon")]},
 {"slug":"hi-part-2","title":"Hi... Part II","cat":"Emotional Fiction / Continuation","cover":"assets/hi2-cover.jpg","status":"Published",
  "desc":"The story continues beyond the first chapter of life, exploring friendship, choices, emotional growth, and the complicated ways our past shapes our present.",
  "more":"Subtitle: The Silence I Left Behind. Some goodbyes happen without a word. Some love stories never truly end. A tender, haunting story of love, loss, and the things we leave unsaid.",
  "details":"Also known as: The Silence I Left Behind. Available on Amazon and Google Play Books.","links":[("Amazon","https://a.co/d/035VtMVi","Find on Amazon"),("Google Play Books","https://play.google.com/store/books/details/Athul_Raj_K_Hi_Part_2?id=z1kxEgAAQBAJ","Read on Google Play")]},  # add ("Buy","https://...") to links
 {"slug":"hi-part-3","title":"Hi... Part III","cat":"Upcoming / In Development","cover":"","status":"Coming Soon",
  "desc":"The planned final chapter of the \"Hi...\" journey. A story about the past, the people we become, and the meaning of finding our way forward.","more":"","links":[]},
]
CATS=["Writer's Journal","Behind the Books","Thoughts & Reflections","Short Stories","Writing Updates","Creative Life"]
POSTS=[{"slug":"a-story-that-began-with-a-simple-hi","title":"A Story That Began With a Simple Hi...","date":"2026-12-08","cat":"Behind the Books","image":"",
 "body":["Every story has a beginning.","Sometimes it begins with a place, a moment, or a person. Sometimes it begins with something so small that we never imagine how much it will mean later.","For me, \"Hi...\" began with the idea of a simple connection.","A small word can open the door to a thousand possibilities. It can create excitement, curiosity, hope, and sometimes even a memory that stays for years.","As I developed the story, I realised that I was not simply writing about a beginning. I was exploring the emotions that follow it — the happiness of connection, the uncertainty of growing up, and the lessons that come from experiences we cannot always control.","The journey of writing \"Hi...\" taught me that stories do not need to be extraordinary to be meaningful.","Sometimes, the most powerful stories are the ones that feel familiar.","And sometimes, a simple \"Hi...\" is where everything begins."]}]
QUOTE="Every person carries a story, and every story deserves a voice."
DESC='Discover the books, stories, and creative journey of Athul Raj K., an independent author from Kerala, India. Explore the "Hi..." book series, personal reflections, and literary writing.'
E=html.escape
def L(p):return BASE+p
def exists(p):return os.path.exists(p)
def longtext(slug):
    f=f"content/{slug}.txt"
    if not exists(f):return None,[]
    parts=[x.strip() for x in open(f,encoding="utf-8").read().split("\n\n") if x.strip()]
    return parts[0],parts[1:]
def rt(post):return max(1,math.ceil(len(" ".join(post["body"]).split())/220))
def ld(o):return '<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False)+'</script>'
PERSON={"@type":"Person","@id":SITE+"/#author","name":AUTHOR,"jobTitle":"Independent Author and Storyteller","url":SITE+"/","nationality":"Indian",
 "homeLocation":{"@type":"Place","name":"Kerala, India"},"sameAs":[v for v in SOCIAL.values() if v],"email":"mailto:"+EMAIL if False else EMAIL,"description":"Independent author and storyteller from Kerala, India, author of the \"Hi...\" book series."}
def bookld(b):
    if b["status"]=="Coming Soon" or not b["links"]:return None
    return {"@context":"https://schema.org","@type":"Book","name":b["title"],"author":{"@id":SITE+"/#author"},"genre":"Emotional Fiction","inLanguage":"en","image":SITE+L("/"+b["cover"]) if b["cover"] else None,"bookFormat":"https://schema.org/EBook","description":b["desc"],"url":SITE+L("/books/"),"sameAs":[l[1] for l in b["links"]]}
NAV=[("Books","/books/"),("Journal","/journal/"),("About","/about/"),("Readers","/readers/"),("Contact","/contact/")]
def page(path,title,desc,body,extra="",typ="website",out=None,noindex=False):
    url=SITE+L(path)
    nav="".join(f'<li><a href="{L(h)}"{" aria-current=page" if path.startswith(h) else ""}>{n}</a></li>' for n,h in NAV)
    soc="".join(f'<li><a href="{u}" rel="me noopener">{n}</a></li>' for n,u in SOCIAL.items() if u)
    fnav="".join(f'<li><a href="{L(h)}">{n}</a></li>' for n,h in NAV)
    segs=[x for x in path.strip("/").split("/") if x and not x.endswith(".html")]
    crumbs=[("Home",SITE+L("/"))]+[(x.replace("-"," ").title(),SITE+L("/"+"/".join(segs[:i+1])+"/")) for i,x in enumerate(segs)]
    if segs:extra+=ld({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(crumbs)]})
    h=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<meta name="keywords" content="Athul Raj K., Athul Raj author, Hi... book, Hi... Part II, Kerala independent author, Emotional fiction, Author website, Storyteller from Kerala">
<meta name="author" content="{AUTHOR}">{'<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index,follow,max-image-preview:large">'}
<link rel="canonical" href="{url}"><link rel="alternate" type="text/plain" href="{SITE}/llms.txt" title="LLM summary">
<meta property="og:type" content="{typ}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="{AUTHOR}"><meta property="og:image" content="{SITE}{L('/assets/og-image.jpg')}">
<meta property="og:locale" content="en_IN"><meta property="og:image:alt" content="Athul Raj K., author of the Hi... book series"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{SITE}{L('/assets/og-image.jpg')}"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="sitemap" type="application/xml" href="{SITE}/sitemap.xml"><script>document.documentElement.className="js"</script><meta name="theme-color" content="#F7F3EB">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Inter:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{L('/style.css')}">{ld({"@context":"https://schema.org","@graph":[PERSON,{"@type":"WebSite","@id":SITE+"/#site","url":SITE+"/","name":AUTHOR+" | Official Author Website","publisher":{"@id":SITE+"/#author"},"potentialAction":{"@type":"SearchAction","target":SITE+L("/journal/")+"?q={q}","query-input":"required name=q"}}]})}{extra}</head>
<body><a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap"><a class="logo" href="{L('/')}">ATHUL RAJ K.</a><button id="menu" aria-expanded="false" aria-controls="nav-list">Menu</button><nav aria-label="Main"><ul id="nav-list">{nav}</ul></nav></div></header>
<main id="main">{body}</main>
<footer class="site"><div class="wrap"><a class="logo" href="{L('/')}">ATHUL RAJ K.</a><p>Turning memories into stories, and stories into something that stays.</p>
<ul>{fnav}{soc}</ul><p class="small">Official Author Website · Books • Stories • Thoughts • Creative Journey<br>All original writing and literary works are the property of their respective author unless otherwise stated.<br>Made with words, memories, and imagination.<br><a href="{L('/privacy/')}">Privacy</a> · <a href="{L('/terms/')}">Terms</a><br>© 2026 Athul Raj K. All rights reserved.</p></div></footer>
<script src="{L('/main.js')}" defer></script></body></html>'''
    out=out or path.strip("/")+"/index.html" if path!="/" else "index.html"
    if out!="404.html":  # relative links with explicit index.html: works on file://, GitHub project pages, any host
        pre="../"*out.count("/") or "./"
        def rel(m):
            t=m.group(2)
            t=t+"index.html" if t.endswith("/") or t=="" else t
            return f'{m.group(1)}="{pre}{t}"'
        h=re.sub(r'(href|src)="/(?!/)([^"]*)"',rel,h)
    fp=os.path.join("dist",out);os.makedirs(os.path.dirname(fp) or ".",exist_ok=True);open(fp,"w",encoding="utf-8").write(h)
def cover(b,cls=""):
    if b["cover"] and exists(b["cover"]):return f'<img class="cover" src="{L("/"+b["cover"])}" alt="Book cover of {E(b["title"])} by {AUTHOR}" width="300" height="450" loading="lazy">'
    return f'<div class="cover" role="img" aria-label="Cover placeholder for {E(b["title"])}"><i>{AUTHOR}</i><b>{E(b["title"])}</b><i>{E(b["cat"])}</i></div>'
def buttons(b):
    return "".join(f'<a class="btn{" ghost" if i else ""}" href="{l[1]}" rel="noopener" target="_blank">{E(l[2] if len(l)>2 else "Buy on "+l[0])}</a>' for i,l in enumerate(b["links"]))
def form(kind,fields,btn,ep=None):
    f="".join(fields)+'<div hidden><input name="website" tabindex="-1" autocomplete="off"></div>'
    return f'<form data-form="{kind}" data-endpoint="{ep or FORM_ENDPOINT}" data-email="{EMAIL}" novalidate>{f}<p><button class="btn" type="submit">{btn}</button></p><div class="msg" role="status" aria-live="polite"></div></form>'
def fld(n,l,t="text",req=True,area=False):
    r=" required" if req else ""
    i=f'<textarea id="{n}" name="{n}" rows="5"{r}></textarea>' if area else f'<input id="{n}" name="{n}" type="{t}"{r}{" autocomplete=email" if t=="email" else ""}>'
    return f'<label for="{n}">{l}{"" if req else " (optional)"}</label>{i}'
def postcard(p):
    return f'''<article class="post" data-t="{E((p["title"]+" "+p["cat"]+" "+" ".join(p["body"])).lower())}"><div class="img" aria-hidden="true">{"<img src='"+L("/"+p["image"])+"' alt='' loading=lazy>" if p["image"] and exists(p["image"]) else E(p["cat"])}</div><div class="b"><p class="meta"><time datetime="{p["date"]}">{p["date"]}</time> · {E(p["cat"])} · {rt(p)} min read</p><h3>{E(p["title"])}</h3><p>{E(p["body"][2] if len(p["body"])>2 else p["body"][0])}</p><a class="btn ghost" href="{L("/journal/"+p["slug"]+"/")}">Read Article</a></div></article>'''
def hero_portrait():
    return f'<img class="portrait" src="{L("/assets/author.jpg")}" alt="Portrait of author {AUTHOR}" width="800" height="1000">' if exists("assets/author.jpg") else '<div class="portrait" role="img" aria-label="Author portrait placeholder">Add your portrait as<br>assets/author.jpg</div>'
NEWS=f'''<section class="alt"><div class="narrow"><h2>Letters From My World</h2><p>Occasional notes about my books, new writing, creative journey, and stories worth sharing.</p>{form("newsletter",[fld("email","Email address","email")],"Subscribe",NEWS_ENDPOINT)}<p class="small">Your email is used only to send these notes. No spam, and you can unsubscribe any time.</p></div></section>'''
# ---------- PAGES ----------
b1=BOOKS[0]
home=f'''<section class="hero"><div class="wrap"><div><h1>ATHUL RAJ K.</h1><p class="tag">Some stories are written.<br>Some are lived first.</p>
<p class="meta" style="margin-top:-.6rem">Author | Storyteller | Creative Artist</p><p><strong>Welcome to my world of words.</strong></p><p>I am Athul Raj K., an independent writer and creative artist from Kerala, India. I write stories inspired by the emotions, memories, relationships, and moments that quietly shape our lives.</p>
<p>My writing explores the beauty of ordinary experiences — a simple conversation, an unexpected connection, an unspoken feeling, or a memory that refuses to fade.</p><p>I believe that even the smallest moments can become meaningful stories when we look at them through the heart.</p><p>Through my books, I hope to create a place where readers can pause, remember, feel, and discover something of themselves.</p><p>This is more than an author's website. It is a collection of my stories, my creative journey, and the thoughts that continue to inspire me. Welcome. I am glad you are here.</p>
<div class="row"><a class="btn" href="{L('/books/')}">Explore My Books</a><a class="btn ghost" href="{L('/about/')}">About the Author</a></div></div>{hero_portrait()}</div></section>
<section class="alt"><div class="wrap"><h2>Stories That Stay</h2><p style="max-width:620px">Some stories begin with a single word. Others become a journey that stays with us long after the final page.</p>
<div class="book">{cover(b1)}<div><h3>{E(b1["title"])}</h3><p class="meta">By {AUTHOR} · {b1["cat"]} · Available on Google Play Books and Amazon.in</p><p>{E(b1["desc"])}</p><div class="row"><a class="btn ghost" href="{L('/books/hi/')}">Read More</a><a class="btn" href="{b1["links"][0][1]}" rel="noopener" target="_blank">Buy Book</a></div></div></div></div></section>
<section><div class="narrow"><h2>Behind the Words</h2><p>Athul Raj K. is an independent author and storyteller who finds inspiration in the emotions, memories, and experiences of everyday life.</p><p>His writing explores love, friendship, personal growth, and the moments that shape who we become.</p><p>For him, writing is a way to preserve memories, understand emotions, and transform lived experiences into meaningful stories.</p><a class="btn" href="{L('/about/')}">Read My Story</a></div></section>
<section class="alt"><div class="wrap"><h2>From My Journal</h2><div class="posts">{"".join(postcard(p) for p in POSTS[:3])}</div></div></section>
<section class="quote"><div class="wrap"><blockquote>“{QUOTE}”</blockquote><cite>{AUTHOR}</cite></div></section>{NEWS}'''
page("/",f"{AUTHOR} | Author, Storyteller & Writer",DESC,home,ld(bookld(b1)|{"@context":"https://schema.org"}))
about=f'''<section><div class="narrow"><h1>About the Author</h1>{hero_portrait()}
<p style="margin-top:2rem"><strong>Athul Raj K.</strong> is an independent author, storyteller, and creative artist from Kerala, India. He is the author of Hi..., an emotional story that explores the delicate beginnings of human connection and the experiences that shape us as we grow.</p>
<p>His journey as a writer began with a simple idea: that ordinary moments can hold extraordinary meaning. A message, a conversation, a friendship, or a feeling that remains unspoken can sometimes become a story worth telling.</p>
<p>Athul's writing is rooted in emotion and personal reflection. He is drawn to stories that explore love, innocence, friendship, rejection, memories, healing, and personal growth. Rather than focusing only on dramatic events, he finds inspiration in the quiet details of everyday life — the moments people often overlook but remember for years.</p>
<p>As a young independent author, Athul represents a generation of creators who are discovering their voices beyond traditional publishing boundaries. Through digital publishing and independent creative work, he continues to build his identity as a writer and connect his stories with readers.</p>
<p>His debut book, Hi..., captures the emotional experience of a first connection and the journey of understanding love, loss, and oneself. The story reflects his interest in the way memories remain with us, even after the moments that created them have passed.</p>
<p>Writing, for Athul, is not simply about creating fictional characters or arranging words on a page. It is about giving shape to emotions that are sometimes difficult to explain. It is about preserving moments, understanding people, and finding meaning in experiences that might otherwise disappear.</p>
<p>Beyond writing, Athul explores music, visual creativity, and digital projects. These creative interests influence the way he imagines stories, develops ideas, and expresses emotions through different forms of art.</p>
<p>He continues to write, learn, and explore new possibilities, with the hope of creating stories that feel honest, relatable, and memorable. His belief is simple: every person carries a story, and every story deserves a voice.</p>
<h2>The Hi... Collection</h2><p>Some stories begin with a grand moment. Others begin with a single word.</p><p>The Hi... collection follows the emotional journey of connection, memories, friendship, and growing up. It explores how a small beginning can leave a lasting impression on a person's life.</p><p>Across the series, the story moves through different stages of emotion and understanding — from the innocence of first feelings to the difficult lessons of relationships and the hope of finding peace.</p><p>Each part carries a different piece of the journey. And sometimes, the most meaningful ending is not about forgetting the past, but learning how to live with it.</p>
<h2>Why I Write</h2><p>I write because some feelings are too meaningful to remain only in memory.</p><p>There are moments in life that seem ordinary when they happen, yet become unforgettable as time passes. A conversation, a smile, a friendship, or a silent goodbye can stay with us long after everything has changed.</p><p>I want to turn those moments into stories.</p><p>My writing is not about creating perfect characters or perfect relationships. It is about understanding imperfect people, their choices, their mistakes, and the emotions they carry.</p><p>I believe stories should make readers feel something real. They should remind us that we are not alone in our experiences and that even difficult moments can teach us something about ourselves.</p><p>For me, writing is a journey of remembering, understanding, and becoming. Every page is an attempt to give a voice to something that once lived quietly inside me.</p>
<h2>The Journey Behind the Words</h2><p>My journey as a writer has been shaped by curiosity, imagination, and a desire to express emotions through stories.</p><p>I began with ideas that felt personal and meaningful. Over time, those ideas grew into a larger creative journey — one that introduced me to independent publishing, book design, digital platforms, and the process of bringing a story into the world.</p><p>Publishing my first book, Hi..., was an important milestone. It taught me that writing a book is not only about completing a manuscript. It is also about having the courage to share something personal with readers.</p><p>With every new project, I continue to learn about storytelling, creativity, and the responsibility of an author. I am still growing as a writer, and I believe that is one of the most beautiful parts of the journey.</p><p>There are more stories to tell, more ideas to explore, and more pages waiting to be written.</p></div></section>
<section class="quote"><div class="wrap"><blockquote>“{QUOTE}”</blockquote><cite>{AUTHOR}</cite></div></section>
<section><div class="narrow"><h2>Beyond the Pages</h2><p>Writing is one part of my creative journey.</p><p>I also explore music, visual storytelling, digital creativity, and independent projects. These different forms of expression help me discover new ways to communicate ideas and emotions.</p></div></section>'''
page("/about/",f"About {AUTHOR} | Independent Author from Kerala",f"Biography of {AUTHOR}, independent author and storyteller from Kerala, India, and creator of the \"Hi...\" emotional fiction series.",about,ld({"@context":"https://schema.org","@type":"ProfilePage","mainEntity":PERSON}),"profile")
bk=""
for b in BOOKS:
    st=f'<span class="soon">{b["status"]}</span>' if b["status"]=="Coming Soon" else ""
    bk+=f'<div class="book" id="{b["slug"]}">{cover(b)}<div><h2>{E(b["title"])}</h2><p class="meta">By {AUTHOR} · {E(b["cat"])}</p><p>{E(b["desc"])}</p><p>{E(b["more"])}</p><p class="meta">{E(b.get("details",""))}</p>{st}<div class="row">{buttons(b)}<a class="btn ghost" href="{L("/books/"+b["slug"].replace("hi-part-2","hi-part-2")+"/")}">About this book</a></div></div></div>'
FAQ=[("Who is the author of the Hi... book series?","Hi... and Hi... Part II are written by Athul Raj K., an independent author and storyteller from Kerala, India."),("Where can I buy Hi... and Hi... Part II?","Both books are available on Google Play Books and Amazon. Use the store buttons on this page."),("Is there a Hi... Part III?","Hi... Part III is the planned final chapter of the series. It is in development and has no release date yet.")]
faq=ld({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]})
page("/books/",f"Books by {AUTHOR} | Hi... Series",f"Books by Athul Raj K.: \"Hi...\" and \"Hi... Part II\" on Google Play Books and Amazon, plus the upcoming \"Hi... Part III\".",f'<section><div class="wrap"><h1>Books</h1><p style="max-width:620px">The "Hi..." series: emotional fiction about first connections, growing up, and finding your way forward.</p>{bk}<h2>Questions about the books</h2>{"".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q,a in FAQ)}</div></section>',"".join(ld(x) for x in map(bookld,BOOKS) if x)+faq)
for b in BOOKS:
    ttl,paras=longtext(b["slug"]);ttl=ttl or b["title"]
    def blk(x):return f"<h2>{E(x[3:])}</h2>" if x.startswith("## ") else f"<p>{E(x)}</p>"
    body=("".join(blk(x) for x in paras)) or f"<p>{E(b['desc'])}</p><p>{E(b['more'])}</p>"
    stores=(f'<h2>Where to buy</h2><ul>'+"".join(f'<li><a href="{l[1]}" rel="noopener" target="_blank">{E(l[0])}</a></li>' for l in b["links"])+'</ul><div class="row">'+buttons(b)+'</div>') if b["links"] else ('<p><span class="soon">Coming Soon</span></p>' if b["status"]=="Coming Soon" else '<p class="meta">Purchase links will be added here soon.</p>')
    oth="".join(f'<li><a href="{L("/books/"+o["slug"]+"/")}">{E(o["title"])}</a></li>' for o in BOOKS if o is not b)
    page("/books/"+b["slug"]+"/",f"{ttl} | {AUTHOR}",b["desc"],f'<section><div class="wrap"><p class="meta"><a href="{L("/books/")}">Books</a> · {E(b["cat"])}</p><div class="book">{cover(b)}<div><h1 style="font-size:clamp(2rem,5vw,3.4rem)">{E(ttl)}</h1><p class="meta">By {AUTHOR} | Author & Storyteller</p>{stores}</div></div><div class="narrow entry">{"".join(blk(x).replace("<p>","<p>",1) for x in [])}<article>{body}</article><h2>More books</h2><ul>{oth}</ul></div></div></section>',ld(bookld(b)|{"@context":"https://schema.org"}) if bookld(b) else "","book")
cl="".join(f'<span class="soon" style="margin:0 .4rem .4rem 0">{E(c)}</span>' for c in CATS)
page("/journal/",f"Journal | {AUTHOR}","Articles, reflections, and writing updates from author Athul Raj K.",f'<section><div class="wrap"><h1>From My Journal</h1><div>{cl}</div><p><label for="q" style="margin-top:1.5rem">Search the journal</label><input class="search" id="q" type="search" placeholder="Search articles"></p><div class="posts">{"".join(postcard(p) for p in POSTS)}</div><p id="none" hidden>No articles match your search.</p></div></section>')
for p in POSTS:
    rel=[x for x in POSTS if x is not p]
    rel.sort(key=lambda x:x["cat"]!=p["cat"])
    u=SITE+L("/journal/"+p["slug"]+"/");t=E(p["title"])
    sh=" · ".join(f'<a href="{h}" rel="noopener" target="_blank">{n}</a>' for n,h in [("WhatsApp","https://wa.me/?text="+t+"%20"+u),("Facebook","https://www.facebook.com/sharer/sharer.php?u="+u),("X","https://twitter.com/intent/tweet?url="+u+"&text="+t)])
    art=ld({"@context":"https://schema.org","@type":"Article","headline":p["title"],"datePublished":p["date"],"dateModified":p["date"],"author":{"@id":SITE+"/#author"},"publisher":{"@id":SITE+"/#author"},"articleSection":p["cat"],"mainEntityOfPage":u,"image":SITE+L("/assets/og-image.jpg"),"inLanguage":"en"})
    body=f'<section><article class="narrow entry"><p class="meta"><a href="{L("/journal/")}">Journal</a> · {E(p["cat"])}</p><h1 style="font-size:clamp(2.2rem,6vw,3.6rem)">{t}</h1><p class="meta">By {AUTHOR} · <time datetime="{p["date"]}">{p["date"]}</time> · {rt(p)} min read</p>{"".join("<p>"+E(x)+"</p>" for x in p["body"])}<p class="meta">Share: {sh}</p></article></section>'
    if rel:body+=f'<section class="alt"><div class="wrap"><h2>Related articles</h2><div class="posts">{"".join(postcard(x) for x in rel[:3])}</div></div></section>'
    page("/journal/"+p["slug"]+"/",f"{p['title']} | {AUTHOR}",p["body"][2] if len(p["body"])>2 else p["body"][0],body,art,"article")
page("/contact/",f"Contact {AUTHOR} | Let's Connect","Contact author Athul Raj K. for book enquiries, reader messages, collaborations, and interviews.",f'''<section><div class="narrow"><h1>Let's Connect</h1><p>Thank you for visiting my website.</p><p>For book-related enquiries, reader messages, collaboration opportunities, interviews, or creative projects, feel free to contact me.</p><p>I appreciate every message from readers and fellow creators. Whether you want to share your thoughts about a book, discuss a creative idea, or simply say hello, this space is always open for meaningful conversations.</p><p><em>“Let's connect through stories.”</em></p><p>Email: <a href="mailto:{EMAIL}">{EMAIL}</a><br>Instagram: <a href="{SOCIAL["Instagram"]}" rel="me noopener">@athulraj.k_</a></p>{form("contact",[fld("name","Name"),fld("email","Email","email"),fld("subject","Subject"),fld("message","Message",area=True)],"Send Message")}</div></section>''')
opts="".join(f"<option>{E(b['title'])}</option>" for b in BOOKS[:2])
page("/readers/",f"A Space for Readers | {AUTHOR}","Share your thoughts about the Hi... books by Athul Raj K.",f'''<section><div class="narrow"><h1>A Space for Readers</h1><p>Every reader brings something different to a story.</p><p>A character may remind you of someone you once knew. A sentence may bring back a memory. An ending may make you think about your own journey.</p><p>This space is for everyone who has read my books, connected with the characters, or found something meaningful in the words.</p><p>Thank you for being part of this journey. Your support, thoughts, and encouragement make the world of these stories a little bigger.</p><p><strong>Have you read Hi...?</strong> I would love to know what the story meant to you.</p>{form("reader-feedback",[fld("name","Your name"),'<label for="book">Book title</label><select id="book" name="book" required>'+opts+'</select>',fld("feedback","Your feedback",area=True),'<label for="rating">Rating</label><select id="rating" name="rating"><option value="">No rating</option>'+"".join(f"<option>{i}</option>" for i in range(5,0,-1))+'</select>'],"Share Feedback")}<p class="small">Feedback is reviewed before anything is shown publicly. No reviews are displayed until the author approves them.</p></div></section><section class="alt"><div class="narrow"><h2>Beyond the Pages</h2><p>Writing is one part of my creative journey. I also explore music, visual storytelling, digital creativity, and independent projects.</p></div></section>''')
legal=lambda t,x:f'<section><div class="narrow"><h1>{t}</h1><p class="small">Last updated: 8 December 2026. Replace with text reviewed by a legal professional if needed.</p>{x}</div></section>'
page("/privacy/",f"Privacy Policy | {AUTHOR}","How this author website handles your information.",legal("Privacy Policy","<p>This site does not use tracking cookies or advertising. If you use the contact, reader feedback, or newsletter forms, the details you enter are used only to reply to you, review feedback, or send the newsletter, through the service the author has configured. Google Fonts are loaded from Google's servers. Third-party sites such as Google Play, Amazon, and social platforms have their own privacy policies. To ask for your data to be removed, contact the author through the Contact page.</p>"))
page("/terms/",f"Terms of Use | {AUTHOR}","Terms of use for this author website.",legal("Terms of Use","<p>All text, books, and images on this site belong to Athul Raj K. unless stated otherwise. You may share links and short quotations with credit. Please do not copy or republish books or articles without written permission. Purchases are completed on third-party stores under their own terms. The site is provided as is, and links to external sites are not under the author's control.</p>"))
page("/404.html","Page not found | Athul Raj K.","Page not found.",f'<section><div class="narrow"><h1>This page is still unwritten.</h1><p>The page you are looking for does not exist or has moved.</p><a class="btn" href="{L("/")}">Back to home</a></div></section>',out="404.html",noindex=True)
# ---------- ROOT FILES ----------
urls=["/","/about/","/books/"]+[f"/books/{b['slug']}/" for b in BOOKS]+["/journal/","/readers/","/contact/","/privacy/","/terms/"]+[f"/journal/{p['slug']}/" for p in POSTS]
open("dist/sitemap.xml","w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{SITE}{L(u)}</loc><lastmod>2026-12-08</lastmod></url>" for u in urls)+"</urlset>")
bots="GPTBot OAI-SearchBot ChatGPT-User ClaudeBot Claude-SearchBot Claude-User PerplexityBot Google-Extended Applebot-Extended CCBot Bingbot Googlebot".split()
open("dist/robots.txt","w").write("User-agent: *\nAllow: /\n\n"+"".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots)+f"Sitemap: {SITE}/sitemap.xml\n")
open("dist/llms.txt","w").write(f"# {AUTHOR}\n\n> Independent author and storyteller from Kerala, India. Author of the emotional fiction series \"Hi...\". Official website.\n\n## Books\n"+"".join(f"- [{b['title']}]({SITE}{L('/books/')}): {b['desc']} ({b['status']})\n" for b in BOOKS)+f"\n## Pages\n- [About]({SITE}{L('/about/')}): biography and writing philosophy\n- [Journal]({SITE}{L('/journal/')}): articles and reflections\n- [Contact]({SITE}{L('/contact/')}): enquiries\n\n## Purchase links for \"Hi...\"\n"+"".join(f"- [{l[0]}]({l[1]})\n" for l in BOOKS[0]["links"]))
for f in ["style.css","main.js"]:shutil.copy(f,"dist/"+f)
if os.path.isdir("assets"):shutil.copytree("assets","dist/assets",dirs_exist_ok=True)
open("dist/.nojekyll","w").write("")
print("Built",len(urls)+1,"pages")

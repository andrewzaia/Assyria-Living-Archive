from pathlib import Path
import json, html, re, math, shutil
from site_config import ROOT, OUT, STATIC, SITE_URL, BASE_PATH, ALLOW_INDEXING, public_url, prefix_html
from content import ARTICLES as FOUNDATION_ARTICLES, TIMELINE
from biblical_content import ARTICLES as BIBLICAL_ARTICLES
from bible_pages import make_pages as make_bible_pages, passage_panel
from bible_support import validate_passages
EDITORIAL_ARTICLES = FOUNDATION_ARTICLES + BIBLICAL_ARTICLES
from archive_support import load_references, reference_sources, corpus_metrics, normalise
from article_media import render as render_article_media, report as media_report, triage as media_triage, load_library, validate_library
from map_page import render_atlas
from persecution_page import render as render_persecution
from glossary import render as render_glossary
from language_page import render as render_languages, validate as validate_languages
from heritage_page import DATA as HERITAGE_DATA, render as render_heritage, validate as validate_heritage
from governance_page import DATA as EDITORIAL_DATA, render as render_governance, validate as validate_governance
from stewardship_page import render as render_stewardship
from audit_page import AUDIT as SOURCE_AUDIT, render as render_audit
from dossier_page import render as render_dossiers
from middle_assyrian_page import render as render_middle_assyrian
from case_files import DATA as CASEFILES, BY_SLUG as CASEFILE_BY_SLUG, object_panel, validate as validate_case_files
from case_files_page import render as render_case_files
from text_comparisons import DATA as TEXT_DATA, BY_SLUG as TEXT_BY_SLUG, render_lines as render_text_lines, validate as validate_text_comparisons
from text_comparisons_page import render as render_text_comparisons
from concordance import DATA as CONCORDANCE_DATA, article_links as concordance_article_links, build_view as build_concordance_view, validate as validate_concordance
from concordance_page import render as render_concordance
from identity_register import DATA as IDENTITY_DATA, validate as validate_identity, build_view as build_identity_view
from identity_page import render as render_identity
from royal_witnesses import DATA as ROYAL_DATA, validate as validate_royal, build_view as build_royal_view, article_links as royal_article_links
from royal_witnesses_page import render as render_royal
from samaria_succession import DATA as SAMARIA_DATA, validate as validate_samaria, build_view as build_samaria_view, article_links as samaria_article_links
from samaria_succession_page import render as render_samaria
from exile_provinces import DATA as EXILE_DATA, validate as validate_exile, build_view as build_exile_view, article_links as exile_article_links
from exile_provinces_page import render as render_exile
from preservation import create_manifest
from growth_report import measure as measure_growth, render as render_growth
from evidence_report import build as build_evidence, render as render_evidence
from project_roadmap import DATA as PROJECT_ROADMAP, render as render_roadmap
from navigation import render_navigation
from section_evidence import trail as section_trail, validate as validate_section_evidence
from bible_support import reference_label, reference_url
REFERENCES = load_references()
ARTICLES = EDITORIAL_ARTICLES + REFERENCES
METRICS = corpus_metrics(EDITORIAL_ARTICLES, REFERENCES)

SOURCES = json.loads((ROOT/'sources.json').read_text(encoding='utf-8'))
SOURCES += reference_sources(REFERENCES)
validate_section_evidence(EDITORIAL_ARTICLES, SOURCES)
validate_case_files(SOURCES)
validate_text_comparisons(CASEFILES, SOURCES)
CONCORDANCE_REPORT = validate_concordance(EDITORIAL_ARTICLES, CASEFILES, TEXT_DATA)
CONCORDANCE_VIEW = build_concordance_view(EDITORIAL_ARTICLES, CASEFILES, TEXT_DATA)
IDENTITY_COUNTS = validate_identity()
IDENTITY_VIEW = build_identity_view(CONCORDANCE_VIEW)
ROYAL_COUNTS = validate_royal(SOURCES, EDITORIAL_ARTICLES)
ROYAL_VIEW = build_royal_view(SOURCES)
SAMARIA_COUNTS = validate_samaria(SOURCES, EDITORIAL_ARTICLES)
SAMARIA_VIEW = build_samaria_view(SOURCES)
EXILE_COUNTS = validate_exile(SOURCES, EDITORIAL_ARTICLES)
EXILE_VIEW = build_exile_view(SOURCES)
EVIDENCE = build_evidence(EDITORIAL_ARTICLES, REFERENCES, SOURCES)
SM = {s['id']:s for s in SOURCES}
REFERENCE_MEDIA = {a['record']['id']: a.get('media_candidates', []) for a in REFERENCES}
MEDIA_LIBRARY = load_library()
validate_library(MEDIA_LIBRARY)
AM = {a['slug']:a for a in ARTICLES}
CATS = ['History & archaeology','Language & literature','Arts & traditions','Faith & communities','Places & heritage','People & diaspora']
CAT_DESC = ['Cities, empires, archaeology and the evidence they leave.','Living languages, literary worlds and the written word.','Music, dance, food and the ways culture is carried forward.','Churches, traditions and shared spiritual inheritances.','Historic places and the responsibility of preservation.','Lives, journeys and communities across generations.']
H = html.escape
ICON = {
'search':'<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',
'arrow':'<path d="M4 12h15m-6-6 6 6-6 6"/>',
'external':'<path d="M14 4h6v6m0-6L10 14M10 4H4v16h16v-6"/>',
'book':'<path d="M12 5C8 2 4 3 2 4v15c4-2 7-1 10 1 3-2 6-3 10-1V4c-3-1-7-2-10 1Zm0 0v15"/>',
'save':'<path d="M6 3h12v18l-6-4-6 4Z"/>',
'close':'<path d="m6 6 12 12M6 18 18 6"/>',
'menu':'<path d="M4 6h16M4 12h16M4 18h16"/>',
'clock':'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
'check':'<path d="m5 12 4 4L19 6"/>',
'copy':'<rect x="8" y="8" width="12" height="13" rx="1"/><path d="M16 8V3H3v13h5"/>',
'download':'<path d="M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"/>',
'globe':'<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/>',
'sun':'<circle cx="12" cy="12" r="4"/><path d="M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2"/>',
'moon':'<path d="M20.5 13.3A8.8 8.8 0 0 1 10.7 3.5 8.8 8.8 0 1 0 20.5 13.3Z"/>'}
def icon(name): return f'<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{ICON[name]}</svg>'
def rosette(): return '<svg class="rosette" viewBox="0 0 48 48" aria-hidden="true"><path d="m24 2 5.8 13.5L44 8l-7.5 14.2L46 24l-13.5 5.8L40 44l-14.2-7.5L24 46l-5.8-13.5L4 40l7.5-14.2L2 24l13.5-5.8L8 4l14.2 7.5Z" fill="currentColor"/><circle cx="24" cy="24" r="5" fill="var(--paper)"/></svg>'
def link(slug): return '/articles/'+slug+'/'
def minutes(a): return max(1,math.ceil(len((' '.join(s['text'] for s in a['sections'])).split())/190))
def badge(text): return f'<span class="badge">{H(text)}</span>'
def card(a, image=False):
    label = 'Preserved reference' if a.get('kind') == 'preserved_reference' else 'Biblical reading guide' if a.get('bible_group') else 'Sourced introduction'
    visual = ''
    if image and a.get('image'):
        visual = f'<div class="card-image"><img src="/assets/{a["image"]}.webp" alt="{H(image_alt(a["image"]))}" loading="lazy" decoding="async"></div>'
    elif image:
        # Use only assets whose file-level rights, checksum and attribution were
        # validated in the local media registry. The full credit is in the article.
        images = MEDIA_LIBRARY['articles'].get(a['slug'], [])
        if images:
            selected = images[0]
            local_file = MEDIA_LIBRARY['assets'][selected['asset_id']]['file']
            alt = H(normalise(selected['alt']), quote=True)
            visual = f'<div class="card-image"><img src="{H(local_file, quote=True)}" alt="{alt}" loading="lazy" decoding="async" data-archive-image="true"></div>'
    return f'<article class="article-card" data-category="{H(a["category"])}" data-search="{H((a["title"]+" "+a["summary"]+" "+a["category"]).lower())}">{visual}<a class="card-main" href="{link(a["slug"])}"><span class="eyebrow">{H(a["category"])}</span><h3>{H(a["title"])}</h3><p>{H(a["summary"])}</p><span class="card-meta">{minutes(a)} min read <span aria-hidden="true">/</span> {H(label)} {icon("arrow")}</span></a><button class="save small-save" data-save="{a["slug"]}" aria-label="Save {H(a["title"])}" aria-pressed="false">{icon("save")}</button></article>'
def image_alt(name):return {'lamassu':'Human-headed winged lion from Nimrud, The Met, object 32.143.2','relief':'Assyrian carved relief panel from Nimrud, The Met, object 32.143.3','khigga':'Khigga circle dance at an Assyrian wedding, photographed by Yucalyptus'}.get(name,'Assyrian folk dancers at Taraz Fest in Yerevan')
def credit(name):
    if name=='lamassu':return '<a href="https://www.metmuseum.org/art/collection/search/322609" target="_blank" rel="noopener">Human-headed winged lion, Nimrud, c. 883-859 BCE. The Met, 32.143.2.</a> Public domain image; resized.'
    if name=='relief':return '<a href="https://www.metmuseum.org/art/collection/search/322610" target="_blank" rel="noopener">Relief panel, Nimrud, c. 883-859 BCE. The Met, 32.143.3.</a> Public domain image; resized.'
    if name=='khigga':return '<a href="https://commons.wikimedia.org/wiki/File:Khigga_dance_at_Assyrian_wedding.jpg" target="_blank" rel="noopener">Khigga dance at an Assyrian wedding, Yucalyptus, 2024.</a> <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>; resized.'
    return '<a href="https://commons.wikimedia.org/wiki/File:04_Assyrian_folk_dance.jpg" target="_blank" rel="noopener">Assyrian folk dance at Taraz Fest, Yerevan, 2023. Volare42.</a> <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a>. Resized and displayed with a crop; this image adaptation is available under the same licence.'
def source_item(s, numbering=None):
    date = H(s.get('checked') or 'not recorded')
    local = (' <a href="' + H(s['local_url']) + '">Read retained copy</a>') if s.get('local_url') else ''
    used = EVIDENCE['source_usage'].get(s['id'], []) if numbering is None else []
    linked = ', '.join(
        '<a href="' + link(slug) + '">' + H(AM[slug]['title']) + '</a>'
        for slug in used[:3]
    )
    more = (' <a href="/about/evidence/">See full register</a>' if len(used) > 3 else '')
    back_label = ' editorial guide: ' if len(used) == 1 else ' editorial guides: '
    backlinks = ('<small>Linked from ' + str(len(used)) + back_label + linked + more + '</small>') if used else ''
    return (f'<li id="source-{s["id"]}" class="source-item" data-source-search="{H((s["title"]+" "+s["publisher"]+" "+s["type"]).lower())}">'
            f'<span class="source-no">{numbering or icon("book")}</span><div><span class="eyebrow">{H(s["type"])}</span>'
            f'<h3><a href="{H(s["url"])}" target="_blank" rel="noopener">{H(s["title"])} {icon("external")}</a></h3>'
            f'<p>{H(s["publisher"])}</p><small>{H(s["access"])}. Recorded source check: {date}.{local}</small>'
            f'{backlinks}</div></li>')

def shell(title, description, path, main, section='', extra=''):
    canonical_url = public_url(path)
    canonical = f'<link rel="canonical" href="{H(canonical_url)}"><meta property="og:url" content="{H(canonical_url)}">' if canonical_url else ''
    robots = 'index,follow' if ALLOW_INDEXING else 'noindex,nofollow'
    nav = render_navigation(path)
    reading_current = ' aria-current="page"' if path == '/reading-list/' else ''
    return f'''<!doctype html>
<html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{H(title)} | Assyria</title><meta name="description" content="{H(description)}"><meta name="robots" content="{robots}"><meta name="site-base-path" content="{H(BASE_PATH)}"><meta name="theme-color" content="#132521"><script>try{{document.documentElement.dataset.theme=localStorage.getItem("assyria-theme-v1")==="dark"?"dark":"light"}}catch{{}}</script>{canonical}<meta property="og:title" content="{H(title)} | Assyria"><meta property="og:description" content="{H(description)}"><meta property="og:type" content="website"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/display.css"><link rel="stylesheet" href="/assets/body.css"><link rel="stylesheet" href="/assets/syriac.css"><link rel="stylesheet" href="/styles.css">{extra}<link rel="stylesheet" href="/theme.css"><script defer src="/app.js"></script></head>
<body><a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="wrap header-inner"><a class="brand" href="/" aria-label="Assyria home">{rosette()}<span>ASSYRIA<small>THE LIVING ARCHIVE</small></span></a><nav aria-label="Main navigation" class="desktop-nav">{nav}</nav><div class="header-actions"><a class="reading-link" href="/reading-list/" aria-label="Reading list"{reading_current}>{icon('save')}<span>Reading list</span><span class="saved-count" hidden></span></a><button class="theme-toggle icon-button" type="button" aria-label="Switch to dark theme" aria-pressed="false" title="Switch to dark theme"><span class="theme-icon-moon">{icon('moon')}</span><span class="theme-icon-sun">{icon('sun')}</span></button><button class="search-open icon-button" aria-label="Search the archive">{icon('search')}</button><button class="menu-toggle icon-button" type="button" aria-label="Open navigation" aria-expanded="false" aria-controls="mobile-site-nav">{icon('menu')}</button></div></div><nav id="mobile-site-nav" class="mobile-nav" aria-label="Mobile navigation" hidden>{nav}<a class="mobile-reading-link" href="/reading-list/"{reading_current}>Reading list</a></nav></header>
{main}
<footer class="site-footer"><div class="wrap footer-top"><div><a class="brand" href="/">{rosette()}<span>ASSYRIA<small>THE LIVING ARCHIVE</small></span></a><p>A place for our history.<br>A home for our living story.</p></div><div><span class="eyebrow">Discover</span><a href="/explore/">Explore all articles</a><a href="/timeline/">Through the ages</a><a href="/map/">Interactive map</a><a href="/bible/">Assyria in the Bible</a><a href="/bible/passages/">Biblical verse index</a><a href="/glossary/">Glossary</a></div><div><span class="eyebrow">Research & project</span><a href="/sources/">Source library</a><a href="/about/evidence/">Evidence register</a><a href="/about/expansion/">Expansion dashboard</a><a href="/about/">About & roadmap</a><a href="/contribute/">Prepare a contribution</a><a href="/credits/">Credits & reuse</a></div><div class="footer-note"><span class="eyebrow">Research and preservation edition</span><p>An independent editorial project. Introductions are sourced, but have not received specialist peer review. Coverage is growing.</p><a href="/credits/">Image credits & reuse</a></div></div><div class="wrap footer-bottom"><span>Compiled 26 October 2026</span><span>History. Language. Culture. Community.</span><a href="/about/#privacy">Privacy & local storage</a></div></footer>
<dialog id="search-dialog" aria-labelledby="search-title"><div class="search-dialog-head"><h2 id="search-title">Find your next discovery</h2><button class="icon-button search-close" aria-label="Close search">{icon('close')}</button></div><label class="search-field">{icon('search')}<input id="global-search" type="search" autocomplete="off" placeholder="Try Nineveh, Sureth or music" aria-label="Search all articles"></label><p id="search-status" class="muted" role="status">Search titles, topics and article text.</p><div id="search-results"></div><div class="dialog-foot">Press Esc to close <span>Ctrl / Cmd + K to search</span></div></dialog><div id="toast" role="status" class="toast"></div>
</body></html>'''
def write(path, text):
    p=OUT/path.lstrip('/');p.parent.mkdir(parents=True,exist_ok=True)
    if p.suffix == '.html':
        text = prefix_html(text)
    p.write_text(text,encoding='utf-8')
def heading(kicker,title,intro):return f'<div class="page-heading"><span class="eyebrow">{kicker}</span><h1>{title}</h1><p>{intro}</p></div>'

def home():
    topics=''.join(f'<a class="topic" href="/explore/?topic={i}"><span class="topic-no">0{i+1}</span><div><h3>{H(c)}</h3><p>{CAT_DESC[i]}</p></div>{icon("arrow")}</a>' for i,c in enumerate(CATS))
    featured=card(AM['ancient-assyria'],True)+card(AM['assyrian-identity'])+card(AM['aramaic'])
    main=f'''<main id="main"><section class="hero"><div class="hero-image" aria-hidden="true"></div><div class="wrap hero-inner"><div class="hero-copy"><span class="eyebrow hero-eyebrow"><span class="live-dot"></span> An Assyrian knowledge archive</span><h1>A civilisation.<br>A people.<br><em>A living story.</em></h1><p>Explore the history, language and culture of Assyria. From the cities of ancient Mesopotamia to the voices carrying a rich heritage into tomorrow.</p><div class="hero-buttons"><a class="button gold" href="/explore/">Explore the archive {icon('arrow')}</a><a class="text-link light" href="/articles/assyrian-identity/">Start with the story {icon('book')}</a></div></div><div class="hero-image-label"><span>THE GUARDIANS OF NIMRUD</span><a href="/articles/lamassu/">Discover the lamassu {icon('arrow')}</a></div></div><div class="hero-caption wrap">{credit('lamassu')}</div></section>
<section class="archive-bar"><div class="wrap archive-bar-inner"><div><strong>{len(ARTICLES):02}</strong><span>Articles and references</span></div><div><strong>{len(CATS):02}</strong><span>Paths to explore</span></div><div><strong>{len(SOURCES):02}</strong><span>Selected source records</span></div><span class="edition-label">FOUNDATION EDITION <span>01</span></span></div></section>
<section class="wrap section"><div class="section-top"><div><span class="eyebrow">Many ways into one rich story</span><h2>Where will you begin?</h2></div><p class="section-intro">Follow a curiosity. Discover a connection.<br>There is more than one way to know a culture.</p></div><div class="topics">{topics}</div></section>
<section class="section beginnings"><div class="wrap"><div class="section-top"><div><span class="eyebrow">A place to start</span><h2>Know the foundations.</h2></div><a href="/explore/" class="text-link">View all articles {icon('arrow')}</a></div><div class="featured-grid">{featured}</div></div></section>
<section class="living-section wrap section"><div class="living-image"><img src="/assets/folk-dance.webp" alt="Assyrian folk dancers at Taraz Fest in Yerevan, photographed by Volare42 in 2023" loading="lazy"><span class="image-label">CULTURE, IN MOTION</span><p class="image-credit">{credit('folk-dance')}</p></div><div class="living-copy"><span class="eyebrow">A heritage carried forward</span><h2>Heritage lives<br>through people.</h2><p>In a song passed between generations. In a language spoken at home. In a dance that brings everyone into the circle.</p><p>Meet the traditions, stories and communities that make Assyrian culture a living inheritance.</p><a href="/explore/?topic=2" class="button outline">Discover living culture {icon('arrow')}</a><a class="living-secondary" href="/articles/oral-history/">Explore voices and migration {icon('arrow')}</a></div></section>
<section class="time-preview"><div class="wrap"><div class="section-top"><div><span class="eyebrow">Place stories in context</span><h2>Across the centuries.</h2></div><a href="/timeline/" class="text-link light">Explore the timeline {icon('arrow')}</a></div><div class="timeline-preview">{''.join(f'<a href="{link(slug)}"><span>{date}</span><i></i><h3>{title}</h3><p>{desc}</p></a>' for date,title,desc,slug in [('Early 2nd millennium BCE','The merchants of Ashur','Clay tablets record an interconnected trading world.','old-assyrian-trade'),('Fourth century CE','The Syriac literary world','Poetry, scholarship and the life of Ephrem.','ephrem'),('Twentieth century','Journeys and new homes','Hear one family\'s migration story in Australia.','oral-history'),('Living culture','The next chapter','Languages and traditions carried forward.','endangered-languages')])}</div><p class="timeline-note">Selected moments across different histories. Connections require evidence; the timeline does not imply an unchanged political or linguistic identity.</p></div></section>
<section class="wrap section source-promo"><div><span class="eyebrow">Wonder, with an evidence trail</span><h2>Every story starts<br>with a source.</h2></div><div><p>Go beyond the introduction. Follow links to museum objects, linguistic research, manuscripts, oral histories and community perspectives.</p><a class="text-link" href="/sources/">Open the source library {icon('arrow')}</a></div><div class="source-names"><span>The Metropolitan Museum of Art</span><span>University of Cambridge</span><span>Beth Mardutho</span><span>UNESCO World Heritage Centre</span><small>Selected reference publishers. No affiliation or endorsement.</small></div></section>
<section class="next-banner"><div class="wrap"><div><span class="eyebrow">An ambitious archive, built carefully</span><h2>This is the beginning.</h2><p>A growing foundation for deeper articles, a cultural atlas, oral histories and community knowledge.</p></div><a class="button outline" href="/about/#next-chapters">See the next chapters {icon('arrow')}</a></div></section></main>'''
    write('/index.html',shell('A civilisation. A people. A living story.','An independent reference hub for Assyrian history, languages, arts, faith, places and diaspora communities.','/',main))

def explore():
    chips='<button class="chip active" data-topic="all" aria-pressed="true">All topics</button>'+''.join(f'<button class="chip" data-topic="{i}" aria-pressed="false">{H(c)}</button>' for i,c in enumerate(CATS))
    main=f'<main id="main" class="wrap section">{heading("THE ENCYCLOPAEDIA","Follow your curiosity.","Browse the foundation collection, from archaeological cities to the everyday life of a living culture.")}<div class="explore-tools"><label class="search-field">{icon("search")}<input type="search" id="article-search" placeholder="Search articles, places and ideas" aria-label="Search articles"></label><label class="sort-label">Sort by <select id="sort"><option value="curated">Curated order</option><option value="az">Title A-Z</option></select></label></div><div class="filter-chips" role="group" aria-label="Filter by topic">{chips}</div><div class="results-line"><span id="result-count" role="status">{len(ARTICLES)} reading entries</span><span>Research and preservation edition / English</span></div><div class="article-grid" id="article-grid">{"".join(card(a, image=True) for a in ARTICLES)}</div><div class="empty-state" id="no-results" hidden><h2>No matching articles yet.</h2><p>Try a broader term or another topic.</p><button id="clear-filters" class="button outline">Reset search & filters</button></div><aside class="collection-note"><span class="eyebrow">A growing collection</span><p>Editorial guides and attributed, locally preserved reference texts are presented together. Preserved references retain their original authorship and are not independently fact-checked by this project. The next stage will deepen each subject and broaden regional, personal and community coverage.</p><a href="/about/#next-chapters">Read the expansion plan {icon("arrow")}</a></aside></main>'
    write('/explore/index.html',shell('Explore the archive','Browse sourced introductory articles about Assyrian history, languages, arts, communities and heritage.','/explore/',main,'explore'))

def section_reading_trail(article, section, source_numbers):
    """Display only explicitly mapped references - never infer evidence from article citations."""
    mapped = section_trail(article, section['title'])
    if not mapped:
        return ''
    primary = ', '.join(
        '<a href="' + reference_url(tuple(ref)) + '">' + H(reference_label(tuple(ref))) + '</a>'
        for ref in mapped.get('passages', [])
    )
    locations = mapped.get('locations', {})
    supporting = ''.join(
        '<li><a href="#source-' + H(source_id) + '">[' + str(source_numbers[source_id]) + '] ' +
        H(SM[source_id]['title']) + '</a><span class="section-source-detail">' +
        H(SM[source_id]['publisher']) +
        ('; ' + H(locations[source_id]) if locations.get(source_id) else '') + '</span></li>'
        for source_id in mapped.get('sources', [])
    )
    details = []
    if primary:
        details.append('<p><strong>Scripture:</strong> ' + primary + '</p>')
    if supporting:
        details.append('<p><strong>Additional sources:</strong></p><ul class="section-source-list">' + supporting + '</ul>')
    return '<aside class="section-reading-trail" aria-label="Selected references for this section"><span class="eyebrow">Section reading trail</span>' + ''.join(details) + '</aside>'


def article_paragraphs(text):
    """Render original prose as escaped paragraphs, preserving intentional breaks."""
    return ''.join('<p>' + H(paragraph.strip()) + '</p>'
                   for paragraph in text.split('\n\n') if paragraph.strip())


def articles():
    for a in ARTICLES:
        if a.get('kind') == 'preserved_reference':
            reference_page(a)
            continue
        refs={s:i+1 for i,s in enumerate(a['sources'])}
        case_record = CASEFILE_BY_SLUG.get(a['slug'])
        object_metadata = object_panel(case_record) if case_record else ''
        text_comparison_panel = render_text_lines(case_record) if case_record else ''
        concordance_related = concordance_article_links(a['slug'])
        royal_related = royal_article_links(a['slug'])
        samaria_related = samaria_article_links(a['slug'])
        exile_related = exile_article_links(a['slug'])
        compiled_date = '30 October 2026' if (case_record or a.get('updated') or a['slug'] == 'reading-cuneiform-transliteration') else '26 October 2026'
        # Section trails are explicit and partial. The other sources remain article-level.
        citations=''.join(f'<a href="#source-{s}" class="citation" aria-label="Source {n}">[{n}]</a>' for s,n in refs.items())
        body=''.join(f'<section id="section-{i+1}"><h2>{H(s["title"])}</h2>{article_paragraphs(s["text"])}{section_reading_trail(a,s,refs)}</section>' for i,s in enumerate(a['sections']))
        toc=''.join(f'<a href="#section-{i+1}">{H(s["title"])}</a>' for i,s in enumerate(a['sections']))
        if case_record:
            toc='<a href="#object-panel-heading">Object record and edition</a><a href="#compare-lines-title">Edited lines and uncertainties</a>'+toc
        if a.get('passages'):
            toc='<a href="#biblical-passages">Biblical primary passages</a>'+toc
        note=f'<aside class="article-note">{icon("book")}<p>{H(a["note"])}</p></aside>' if a.get('note') else ''
        visual=f'<figure class="article-visual"><img src="/assets/{a["image"]}.webp" alt="{H(image_alt(a["image"]))}" fetchpriority="high"><figcaption>{credit(a["image"])}</figcaption></figure>' if a.get('image') else ''
        media = render_article_media(a, MEDIA_LIBRARY)
        related=''.join(card(AM[s]) for s in a['related'])
        main=f'''<main id="main"><div class="wrap article-header"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/explore/">Explore</a><span>/</span><span>{H(a['category'])}</span></nav><span class="eyebrow">{H(a['category'])}</span><h1>{H(a['title'])}</h1><p class="article-deck">{H(a['summary'])}</p><div class="article-info">{badge('Sourced introduction')}<span>{minutes(a)} min read</span><span>Compiled {compiled_date}</span><button class="save text-action" data-save="{a['slug']}" aria-pressed="false">{icon('save')} <span>Save article</span></button><button class="copy-link text-action">{icon('copy')} Copy link</button></div></div><div class="wrap article-layout"><aside class="article-toc"><span class="eyebrow">In this article</span>{toc}<a href="#article-sources">Sources & further reading</a><a href="#related">Continue exploring</a></aside><article class="article-body">{visual}{media}{note}{object_metadata}{text_comparison_panel}{passage_panel(a)}{body}{concordance_related}{royal_related}{samaria_related}{exile_related}<div class="evidence-line"><span class="eyebrow">Evidence trail</span><p>This introduction draws on the following sources: {citations}. Section reading trails highlight selected references where a more precise relationship has been recorded. Unmapped passages and other references remain at article level; these trails are not a sentence-by-sentence verification. Editorial guidance is identified in the text.</p></div><section id="article-sources" class="article-sources"><span class="eyebrow">Go to the evidence</span><h2>Sources & further reading</h2><ul class="source-list">{''.join(source_item(SM[s],refs[s]) for s in a['sources'])}</ul></section><div class="article-review"><h3>A foundation to build on</h3><p>This introduction was compiled from the linked sources and has not received specialist peer review. It is intended as a route into further research. <a href="/governance/">Read how corrections and reviews are handled.</a></p><a href="/contribute/?type=correction&amp;article={a['slug']}">Prepare a correction or contribution {icon('arrow')}</a></div></article></div><section id="related" class="wrap section"><div class="section-top"><div><span class="eyebrow">A connected story</span><h2>Continue exploring.</h2></div></div><div class="article-grid">{related}</div></section></main>'''
        publication_date='2026-10-30' if (case_record or a['slug'] == 'reading-cuneiform-transliteration') else '2026-10-26'
        structured={'@context':'https://schema.org','@type':'Article','headline':a['title'],'description':a['summary'],'inLanguage':'en-AU','datePublished':publication_date,'dateModified':a.get('updated', publication_date),'citation':[SM[s]['url'] for s in a['sources']]}
        if case_record:
            structured['identifier']=case_record['edition']
        extra='<script type="application/ld+json">'+json.dumps(structured).replace('<','\\u003c')+'</script>' + '<link rel="stylesheet" href="/archive-media.css">'
        if a.get('passages'):
            extra += '<link rel="stylesheet" href="/bible.css">'
        if case_record:
            extra += '<link rel="stylesheet" href="/case-files.css"><link rel="stylesheet" href="/text-comparisons.css">'
        if concordance_related:
            extra += '<link rel="stylesheet" href="/concordance.css">'
        if royal_related:
            extra += '<link rel="stylesheet" href="/royal-witnesses.css">'
        if samaria_related:
            extra += '<link rel="stylesheet" href="/samaria-succession.css">'
        if exile_related:
            extra += '<link rel="stylesheet" href="/exile-provinces.css">'
        write(link(a['slug'])+'index.html',shell(a['title'],a['summary'],link(a['slug']),main,'',extra))

def reference_page(a):
    r=a['record']
    media = render_article_media(a, MEDIA_LIBRARY)
    attribution=f"Text by Wikipedia contributors, retained under CC BY-SA 4.0. Revision {r['revision_id']}. Retrieved {r['retrieved_at']}. Reader formatting and punctuation adapted; original embedded media are not copied. Where available, separately licensed images are stored locally with per-file author and reuse credits. This is a preserved external reference, not an independently reviewed editorial article."
    main=f'<main id="main" class="wrap section narrow-page">{heading(H(a["category"]),H(a["title"]),"Preserved reference / Wikipedia contributors")}<aside class="article-note"><p>{H(attribution)} Entries about neighbouring societies, shared food or music, and related churches provide context; inclusion does not identify every person or tradition as Assyrian or exclusively Assyrian. For biblical accounts, <a href="/bible/">begin with the primary Scripture passages</a>; this retained text preserves the source authors and their perspectives.</p></aside><p><a href="{H(r["revision_url"])}">Original revision</a> / <a href="{H(r["history_url"])}">Authors and history</a> / <a href="{H(r["licence_url"])}">CC BY-SA 4.0 licence</a> / <a href="/archive/{r["raw_path"]}" download>Download retained source JSON</a></p><p class="muted">SHA-256: {r["sha256"]}</p>{media}<article class="article-body preserved-text">{a["html"]}</article></main>'
    write(link(a['slug'])+'index.html',shell(a['title'],a['summary'],link(a['slug']),main,'','<link rel="stylesheet" href="/archive-media.css">'))

def timeline():
    items=''.join(f'<article class="timeline-event" data-era="{era}"><div class="event-date">{H(date)}</div><div class="event-content"><span class="eyebrow">{era}</span><h2><a href="{link(slug)}">{H(title)}</a></h2><p>{H(desc)}</p><a class="text-link" href="{link(slug)}">Read the story {icon("arrow")}</a><a class="event-source" href="{H(SM[src]["url"])}" target="_blank" rel="noopener">Source: {H(SM[src]["publisher"])} {icon("external")}</a></div></article>' for date,era,title,desc,slug,src in TIMELINE)
    filters=''.join(f'<button class="chip {"active" if i==0 else ""}" data-era-filter="{val}" aria-pressed="{"true" if i==0 else "false"}">{label}</button>' for i,(val,label) in enumerate([('all','All periods'),('Ancient','Ancient'),('Literary heritage','Literary heritage'),('Modern','Modern'),('Living culture','Living culture')]))
    main=f'<main id="main" class="wrap section narrow-page">{heading("THROUGH THE AGES","History has many chapters.","A selected chronology of places, writing, migration and cultural life. Follow each moment into its evidence.")}<div class="article-note"><p>These are selected moments across different histories. They do not imply an unchanged identity, language or institution across every interval. Period dates are approximate where indicated. <a class="text-link" href="/map/">Explore ancient Assyria on the interactive map &#8594;</a></p></div><div class="filter-chips" role="group" aria-label="Filter timeline">{filters}</div><div id="timeline-events">{items}</div><p class="muted" id="timeline-count" role="status">{len(TIMELINE)} selected moments</p></main>'
    write('/timeline/index.html',shell('Timeline','A selected chronology connecting ancient Assyria, Syriac literary heritage, migration and living culture.','/timeline/',main,'timeline'))

def sources():
    main=f'<main id="main" class="wrap section narrow-page">{heading("THE SOURCE LIBRARY","Go beyond the introduction.","A curated starting point for further research. Museum records, scholarship, archives, oral histories and community perspectives each offer a different kind of evidence.")}<div class="library-intro"><span>{len(SOURCES)} selected records</span><span>Source dates appear on individual records</span><a href="/catalogue.json" download>{icon("download")} Download catalogue</a></div><label class="search-field">{icon("search")}<input id="source-search" type="search" placeholder="Search sources by title, publisher or type" aria-label="Search sources"></label><p class="muted" id="source-count" role="status">Showing {len(SOURCES)} source records</p><ul class="source-list library-list">{"".join(source_item(s) for s in SOURCES)}</ul><div class="empty-state" id="source-empty" hidden><h2>No sources match that search.</h2><p>Try a publisher, collection or broader term.</p></div><aside class="collection-note"><span class="eyebrow">Access and evidence</span><p><a href="/about/evidence/">Explore the editorial evidence register</a> to see which guides cite each source and what has not been reviewed.</p><p>Publicly accessible does not mean freely reusable. Some book links provide only a public description, with full text access varying. Church and community sources are used for their own perspectives; they are not substitutes for independent scholarship on disputed claims. Publisher names do not imply partnership.</p></aside></main>'
    write('/sources/index.html',shell('Source library','Find the references behind the archive and explore institutional and community resources.','/sources/',main,'sources'))

def about():
    main=f'''<main id="main" class="wrap section narrow-page">{heading('THE PROJECT','An archive with a long horizon.','A source-led home for Assyrian knowledge, built to connect the ancient world with living people and the culture they carry forward.')}<div class="about-quote">A rich culture deserves<br>more than a footnote.</div><div class="prose"><h2>A foundation, with room to grow</h2><p>This expanded edition contains {len(EDITORIAL_ARTICLES)} original introductory articles and {len(REFERENCES)} locally preserved reference texts, six topic collections, a selected timeline and {len(SOURCES)} source records. It is a navigable research foundation, not a claim to contain every available fact or an academically reviewed encyclopaedia.</p><p>The working title is <em>Assyria | The Living Archive</em>. The project is independent and has no implied affiliation with the institutions it cites. Content is initially in English. Native-language translations and pronunciation material require qualified review before publication.</p><h2 id="editorial">How the archive earns trust</h2><ol class="principles"><li><strong>Begin with Scripture for biblical accounts.</strong> Treat the Bible as the primary source for the events and peoples it records. Cite book, chapter and verse before commentary, identify the translation and keep textual differences, genre and historical interpretation visible. <a href="/bible/">Read the biblical collection.</a></li><li><strong>Make claims traceable.</strong> Link introductions to named references and distinguish primary material, scholarship, testimony and institutional self-description.</li><li><strong>Keep the context.</strong> Ancient states, later religious traditions and modern ethnic identities need their own evidence. Do not fill historical gaps with certainty.</li><li><strong>Respect self-identification.</strong> Use the names people and institutions choose for themselves. Church affiliation, language and ethnicity are related but distinct.</li><li><strong>Show the limits.</strong> No invented population totals, unsupported casualty counts or claims of unchanged rituals across millennia. This edition is not specialist peer-reviewed.</li><li><strong>Preserve rights and consent.</strong> Write original summaries, link to copyrighted works, check each image licence and obtain permission for new interviews and family material.</li></ol><h2 id="historical-studies">New historical studies</h2><p>The original encyclopaedia now includes deeper reading routes through <a href="/articles/ashurnasirpal-ii/">Ashurnasirpal II</a>, <a href="/articles/tiglath-pileser-iii/">Tiglath-pileser III</a>, <a href="/articles/sargon-ii/">Sargon II</a>, <a href="/articles/sennacherib/">Sennacherib</a>, <a href="/articles/esarhaddon/">Esarhaddon</a> and <a href="/articles/ashurbanipal/">Ashurbanipal</a>. The supporting guides examine <a href="/articles/assyrian-governance/">government</a>, <a href="/articles/assyrian-deportation/">deportation</a>, <a href="/articles/imperial-languages/">languages</a>, <a href="/articles/assyrian-religious-life/">ancient religion</a>, the <a href="/articles/fall-of-nineveh/">fall of Nineveh</a> and <a href="/articles/post-imperial-assyria/">later regional history</a>. All are source-linked introductory studies, not specialist-reviewed histories.</p><h2 id="language-heritage">Language and cultural heritage</h2><p>Study <a href="/languages/">Syriac script, letterforms and living dialect recordings</a> in the dedicated language reference room. Eight new source-linked guides extend the archive through cuneiform interpretation, manuscripts, Unicode writing and named local Neo-Aramaic varieties. The references are documented, but no new pronunciation audio or specialist approval is claimed.</p><h2 id="community-heritage">Community testimony and cultural preservation</h2><p>The new <a href="/heritage/">community heritage and testimony room</a> links to already published migration accounts, language recordings, cultural practices and Assyrian community institutions. It includes original research guides and blank private-first documentation worksheets, with no public upload or invented participant consent. Pending editorial and rights approvals remain visible in Next Chapters.</p><h2 id="public-editorial-record">Editorial standards and revision record</h2><p>Read the <a href="/governance/">corrections policy, review roles and curated revision history</a> to see what published changes are documented, and what still requires independent subject review. The archive retains its <a href="/about/evidence/">separate claim-level evidence queue</a>. No unverified reviewer is represented as a completed specialist review.</p><h2 id="archive-preservation">Publication and long-term stewardship</h2><p>Our new <a href="/stewardship/">preservation and publication readiness page</a> explains checksum-backed site manifests, a tested offline recovery export and human release gates. { 'Search indexing is enabled by release configuration.' if ALLOW_INDEXING else 'The archive remains deliberately unindexed pending review.' } A local manifest does not mean that an independent or offsite backup has already been established.</p><h2 id="source-and-accessibility-audit">Source and accessibility auditing</h2><p>The <a href="/audit/">public audit report and methods</a> distinguish validated citation metadata from real external link availability and from scholarly verification. New automated checks cover navigation and form semantics across representative pages. Manual device, screen-reader and Syriac shaping reviews remain pending.</p><h2 id="historical-evidence-expansion">Historical and biblical evidence dossiers</h2><p>Eight new <a href="/dossiers/">historical evidence dossiers</a> compare passages in Kings, Isaiah, Chronicles, Nahum and Zephaniah with the Black Obelisk, Sennacherib's prisms, Lachish reliefs and the Babylonian Chronicle. Each section preserves its own source role, and new claim records remain queued for independent review.</p><h2 id="middle-assyrian-everyday-life">The Middle Assyrian world and everyday life</h2><p>Our <a href="/middle-assyrian/">nine new social-history studies</a> trace households, legal rules and practice, agricultural water management, workers, regional administration, scribes and religious institutions through documented Middle Assyrian archives. The ancient Bible passages are identified separately by date and genre; later imperial accounts are not presented as contemporaneous evidence for second-millennium households.</p><h2 id="individual-object-case-files">Individual tablets and archaeological case files</h2><p>The <a href="/case-files/">case-file room</a> identifies nine distinct physical objects by museum collection or CDLI/edition number, text line scope, dating and provenance. Eight are Middle Assyrian records; the later Babylonian Chronicle of Nineveh is explicitly separated by period. Research notes distinguish the text or object from interpretive conjecture and outstanding philological review.</p><h2 id="ancient-text-translation-comparisons">Ancient text and translation comparisons</h2><p>The <a href="/text-comparisons/">side-by-side original-language room</a> displays sixteen brief source-attributed sign-sequence excerpts from seven individually edited Middle Assyrian tablets. English reading cues, competing interpretive limits and damaged or restored marks appear beside each line. Two other object files lack a verified line edition and are explicitly held back. A new <a href="/articles/reading-cuneiform-transliteration/">transliteration method guide</a> explains the research limitations and credits the source editor.</p><h2 id="ancient-text-concordance">Ancient text concordance and cross-reference index</h2><p>The <a href="/concordance/">curated concordance</a> links 25 source-scoped topics across exact tablet-line excerpts, wider object catalogues, related encyclopaedia chapters and eleven biblical reading routes. A search and subject filter work without remote services. Connections explicitly distinguish edited inscription lines, documentary context and biblical accounts, and do not assert the same event merely from shared terminology.</p><h2 id="next-chapters">The next chapters</h2><p><a href="/about/expansion/">View the measured encyclopaedia expansion and preservation record.</a> <a href="/about/evidence/">Inspect the evidence and citation register.</a> <a href="/about/evidence/#claim-register-title">Review the claim-level evidence queue.</a> <a href="/governance/">Inspect the editorial and correction record.</a> The milestones below are maintained from a single roadmap file, including completed, in-progress, proposed and blocked work.</p></div>{render_roadmap()}<div class="prose"><h2>What needs people, not automation</h2><p>Specialist review is essential for contested history, language accuracy and religious interpretation. Community participation should broaden whose experiences are represented, with space for disagreement and clear attribution. Open contribution must come with moderation and a way to correct the record.</p><h2 id="privacy">Privacy and local storage</h2><p>This version has no account system or analytics script. Saved articles and your light/dark appearance preference are stored in this browser using local storage. The reading list can be cleared from its page; the appearance preference can be changed using the header toggle. The contribution form only prepares a local Markdown draft. It does not send email or publish submissions while the submission service is on hold. Any optional contact details are included only if you enter them in your local draft. Search runs locally after the article catalogue loads. Visiting a linked external source follows that provider\'s own privacy and access policies. Hosting may process ordinary request logs.</p><a class="button outline" href="/contribute/">Prepare a contribution {icon('arrow')}</a></div></main>'''
    write('/about/index.html',shell('About the archive','The scope, editorial principles and proposed expansion plan for Assyria | The Living Archive.','/about/',main))

def reading_list():
    main=f'<main id="main" class="wrap section">{heading("YOUR READING LIST","Keep a thread to follow.","Save articles while you explore, then return to the stories that caught your attention.")}<div class="results-line"><span id="reading-count" role="status"></span><button class="text-action" id="clear-saved">Clear reading list</button></div><div id="reading-grid" class="article-grid"></div><div class="empty-state" id="reading-empty" hidden>{icon("save")}<h2>Your next discoveries belong here.</h2><p>Use the bookmark button on any article to save it on this browser.</p><a href="/explore/" class="button outline">Explore the archive {icon("arrow")}</a></div><p class="local-note">Saved on this browser only. No account or synchronisation is used.</p></main>'
    write('/reading-list/index.html',shell('Reading list','Return to articles you have saved in this browser.','/reading-list/',main))

def contribute():
    main=f'''<main id="main" class="wrap section narrow-page">{heading('ADD TO THE STORY','Knowledge begins with someone.','Prepare a sourced article suggestion, correction or heritage contribution as a Markdown draft.')}<aside class="article-note">{icon('book')}<p>Email submissions are not currently enabled. This page creates a Markdown draft for you to keep on your device. Nothing is sent to the project editor or published.</p></aside><form id="contribution-form" class="contribution-form"><label>Contribution type<select name="type"><option>Article suggestion</option><option>Correction to an article</option><option>Personal or family history</option><option>Language or cultural knowledge</option><option>Image or media offer</option></select></label><label>Article or subject<input name="subject" id="contribution-subject" required maxlength="180" placeholder="A title, place, person or existing article"></label><label>Your name (optional)<input name="name" maxlength="120" autocomplete="name" placeholder="For future attribution or follow-up"></label><label>Contact email (optional, included in your local draft)<input name="email" type="email" maxlength="254" autocomplete="email" placeholder="Only if you want it included in the downloaded draft"></label><label>Your contribution<textarea name="body" rows="7" maxlength="10000" required placeholder="Describe the contribution, what can be checked and any uncertainties."></textarea></label><label>Sources or supporting records<textarea name="sources" rows="3" maxlength="5000" placeholder="Add URLs, publication details, object identifiers or document references."></textarea></label><label>Attribution and permissions<textarea name="permissions" rows="3" maxlength="3000" placeholder="Who owns any text or media? How would you like to be credited? Do not include sensitive personal details."></textarea></label><div class="contribution-actions"><button class="button solid" type="submit" id="download-draft">{icon('download')} Download Markdown draft</button></div><p class="muted" id="draft-status" role="status" aria-live="polite">Your draft remains in this browser until you download it or leave the page. No submission is sent.</p></form><div class="prose"><h2>What makes a useful contribution?</h2><p>Identify the place, time and community. Include sources another reader can check. For family material, confirm consent and ownership before offering it for publication. A personal recollection should be identified as testimony, and a proposed historical correction should explain the evidence behind it.</p><h2>Privacy and review</h2><p>For the <a href="/governance/">public correction policy and revision register</a>, read the editorial standards page. Filling this form is not a submitted complaint or an editor-approved correction.</p><p>All form entries are processed locally in your browser to create the downloadable Markdown file. Email delivery is on hold pending a project-specific, authorised sending arrangement. Do not assume that downloading a draft submits it for editorial review. No contribution is published automatically.</p><p>For interview planning, village histories and media permissions, use the <a href="/heritage/">heritage preservation room and blank worksheets</a>. Do not enter private family documents, addresses or sensitive third-party details into a public repository.</p></div></main>'''
    write('/contribute/index.html',shell('Prepare a contribution','Download a local Markdown contribution draft without sending personal data.','/contribute/',main))

def credits():
    main=f'<main id="main" class="wrap section narrow-page">{heading("CREDITS & REUSE","Heritage, with attribution.","Every displayed photograph has an identified source and reuse basis.")}<div class="prose"><h2>Photographs</h2><ul class="credit-list">{"".join(f"<li>{credit(n)}</li>" for n in ["lamassu","relief","khigga","folk-dance"])}</ul><h2>Biblical primary sources</h2><p>The complete public-domain World English Bible British Edition with Deuterocanon is retained by book. The <a href="/bible/">biblical collection</a> gives primary passage references, source hashes, the publisher notice and separately identified editorial guides. Quoted biblical wording and punctuation are preserved. Canonical status varies for the additional books.</p><h2>Content and sources</h2><p>Article introductions are original editorial summaries. The linked sources retain their own copyrights and terms. No complete copyrighted books, articles, songs or recipes are reproduced. Do not assume that an external image or translation is freely reusable because its subject is ancient. Approved image files are downloaded, optimised and retained in this repository before publication. Each has a local file, original Commons reference, credited creator, licence link and content hash. Article readers do not contact Wikimedia for image retrieval. Missing or unlicensed imagery is not substituted.</p><h2>Typography and ornament</h2><p>Cormorant Garamond, Inter and Noto Sans Syriac are distributed under the SIL Open Font License. Licence texts are included with the site. The rosette is an original decorative mark for this working design and is not presented as an ancient artefact.</p><h2>Institutional independence</h2><p>Museums, universities, churches, broadcasters and community organisations are cited as sources. Their inclusion does not imply endorsement, collaboration or affiliation.</p><a href="/sources/" class="text-link">Browse all source records {icon("arrow")}</a></div></main>'
    write('/credits/index.html',shell('Credits and reuse','Image attribution, reuse information and source independence.','/credits/',main))

if __name__=='__main__':
    if OUT.is_symlink():
        raise ValueError('The generated dist directory must not be a symbolic link')
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(STATIC, OUT)
    shutil.copytree(ROOT / 'archive', OUT / 'archive')
    if (ROOT/'archive/encyclopaedia-references.json').exists():
        shutil.copyfile(ROOT/'archive/encyclopaedia-references.json', OUT/'archive/references.json')
    assert len(AM)==len(ARTICLES)
    for a in ARTICLES:
        assert all(s in SM for s in a['sources']), a['slug']
        assert all(s in AM for s in a['related']), a['slug']
    growth = measure_growth(ARTICLES)
    write('/encyclopaedia-growth.json',json.dumps(growth,indent=2)+'\n')
    write('/about/expansion/index.html',shell('Encyclopaedia expansion','Comparable article and text growth, source preservation and review status.','/about/expansion/',render_growth(heading,H,growth)))
    write('/evidence-index.json',json.dumps(EVIDENCE,ensure_ascii=False,indent=2)+'\n')
    write('/project-roadmap.json',json.dumps(PROJECT_ROADMAP,ensure_ascii=False,indent=2)+'\n')
    write('/heritage-records.json',json.dumps(HERITAGE_DATA,ensure_ascii=False,indent=2)+'\n')
    write('/editorial-revisions.json',json.dumps(EDITORIAL_DATA,ensure_ascii=False,indent=2)+'\n')
    write('/object-case-files.json',json.dumps(CASEFILES,ensure_ascii=False,indent=2)+'\n')
    write('/text-comparisons.json',json.dumps(TEXT_DATA,ensure_ascii=False,indent=2)+'\n')
    write('/concordance.json',json.dumps(CONCORDANCE_DATA,ensure_ascii=False,indent=2)+'\n')
    write('/identity-cases.json',json.dumps(IDENTITY_DATA,ensure_ascii=False,indent=2)+'\n')
    write('/royal-witnesses.json',json.dumps(ROYAL_DATA,ensure_ascii=False,indent=2)+'\n')
    write('/samaria-succession.json',json.dumps(SAMARIA_DATA,ensure_ascii=False,indent=2)+'\n')
    write('/exile-provinces.json',json.dumps(EXILE_DATA,ensure_ascii=False,indent=2)+'\n')
    write('/source-integrity-index.json',json.dumps(SOURCE_AUDIT,ensure_ascii=False,indent=2)+'\n')
    write('/about/evidence/index.html',shell('Evidence register','Source relationships and outstanding review limitations for the editorial encyclopaedia.','/about/evidence/',render_evidence(heading,H,EVIDENCE),extra='<link rel="stylesheet" href="/claim.css">'))
    validate_passages(EDITORIAL_ARTICLES)
    validate_languages(EDITORIAL_ARTICLES, SOURCES)
    validate_heritage(EDITORIAL_ARTICLES, SOURCES)
    validate_governance()
    home();explore();articles();timeline();sources();about();reading_list();contribute();credits()
    write('/glossary/index.html',shell('Glossary','Definitions and sourced reading routes for Assyrian history, languages, Scripture and preservation.','/glossary/',render_glossary(heading,H)))
    write('/languages/index.html',shell('Language and script reference','Syriac Unicode letters, Akkadian and Aramaic research, manuscript traditions and named dialect recordings.','/languages/',render_languages(heading,EDITORIAL_ARTICLES,SOURCES),'languages','<link rel="stylesheet" href="/languages.css">'))
    write('/heritage/index.html',shell('Community heritage and testimony','A public catalogue of Assyrian oral histories, cultural practices, community records and private-first preservation guidance.','/heritage/',render_heritage(heading,EDITORIAL_ARTICLES,SOURCES),'heritage','<link rel="stylesheet" href="/heritage.css"><script defer src="/heritage.js"></script>'))
    write('/governance/index.html',shell('Editorial governance and revisions','Public correction policy, independent review disclosure and a curated ledger of merged editorial changes.','/governance/',render_governance(heading),'governance','<link rel="stylesheet" href="/governance.css">'))
    write('/stewardship/index.html',shell('Publication and long-term stewardship','Documented site integrity, reproducible exports, recovery steps and publication readiness limitations.','/stewardship/',render_stewardship(heading),'stewardship','<link rel="stylesheet" href="/stewardship.css">'))
    write('/audit/index.html',shell('Source integrity and accessibility audit','Offline source metadata, accessibility automation coverage, method limitations and outstanding manual checks.','/audit/',render_audit(heading),'audit','<link rel="stylesheet" href="/audit.css">'))
    write('/dossiers/index.html',shell('Biblical and historical evidence dossiers','Eight primary-text comparisons with accessioned Assyrian monuments and inscriptions.','/dossiers/',render_dossiers(heading),'dossiers','<link rel="stylesheet" href="/dossiers.css">'))
    write('/middle-assyrian/index.html',shell('The Middle Assyrian world and everyday life','Nine social history studies of Middle Assyrian families, law, administration, agriculture, work and belief.','/middle-assyrian/',render_middle_assyrian(heading),'middle-assyrian','<link rel="stylesheet" href="/middle-assyrian.css">'))
    write('/case-files/index.html',shell('Individual tablets and archaeological case files','Nine accessioned object studies with edition identifiers, dates, findspots and independently cited limitations.','/case-files/',render_case_files(heading),'case-files','<link rel="stylesheet" href="/case-files.css">'))
    write('/text-comparisons/index.html',shell('Ancient text transliteration and translation comparisons','Read short cited cuneiform sign sequences alongside editorial glosses and recorded textual uncertainty.','/text-comparisons/',render_text_comparisons(heading),'text-comparisons','<link rel="stylesheet" href="/text-comparisons.css">'))
    write('/concordance/index.html',shell('Ancient text concordance and cross-references','Explore curated names, sites, objects, commodities and biblical evidence with provenance-specific deep links.','/concordance/',render_concordance(heading,CONCORDANCE_VIEW,CONCORDANCE_REPORT),'concordance','<link rel="stylesheet" href="/concordance.css"><script defer src="/concordance.js"></script>'))
    write('/identity-register/index.html',shell('Name and identity evidence register','Eight source-scoped name and place cases with documented object and Scripture routes, uncertainties and pending specialist review.','/identity-register/',render_identity(heading, IDENTITY_VIEW, IDENTITY_COUNTS),'identity-register','<link rel="stylesheet" href="/identity-register.css">'))
    write('/royal-witnesses/index.html',shell('Royal inscriptions and biblical evidence','Six original source-scoped comparisons of named Assyrian royal inscriptions, a museum relief and biblical accounts.','/royal-witnesses/',render_royal(heading, ROYAL_VIEW, ROYAL_COUNTS),'royal-witnesses','<link rel="stylesheet" href="/royal-witnesses.css">'))
    write('/samaria-succession/index.html',shell('Fall of Samaria and Assyrian succession','Eight source-scoped biblical and Assyrian comparisons tracing Menahem, Pekah, Hoshea, Shalmaneser V and Sargon II.','/samaria-succession/',render_samaria(heading, SAMARIA_DATA['stages'], SAMARIA_VIEW, SAMARIA_COUNTS, SAMARIA_DATA['chronology_note']),'samaria-succession','<link rel="stylesheet" href="/samaria-succession.css"><script defer src="/samaria-succession.js"></script>'))
    write('/exile-provinces/index.html',shell('Exile, resettlement and Assyrian provincial life','Twelve source-typed studies with original Assyrian tax correspondence, biblical exile passages, museum objects and archaeological limits.','/exile-provinces/',render_exile(heading, EXILE_DATA['categories'], EXILE_VIEW, EXILE_COUNTS, EXILE_DATA['scope_note']),'exile-provinces','<link rel="stylesheet" href="/exile-provinces.css"><script defer src="/exile-provinces.js"></script>'))
    bible_paths = make_bible_pages(write, shell, heading, card, EDITORIAL_ARTICLES)
    write('/persecution/index.html', shell('Assyrian persecution', 'Explore source-attributed Assyrian persecution reports and historical events on an interactive, locally hosted country heat map.', '/persecution/', render_persecution(), 'persecution', '<link rel="stylesheet" href="/persecution.css"><script defer src="/persecution.js"></script>'))
    write('/map/index.html', shell('Interactive historical map', 'Explore the growth and contraction of ancient Assyria with eleven dated map sketches, a draggable timeline and locally preserved geographical data.', '/map/', render_atlas(), 'map', '<link rel="stylesheet" href="/map.css"><script defer src="/map.js"></script>'))
    payload={'edition':'Research and preservation edition 01','compiled':'2026-10-26','articles':[{k:v for k,v in a.items() if k not in ('html','record','headings')} for a in ARTICLES],'sources':SOURCES,'topics':CATS}
    write('/catalogue.json',json.dumps(payload,ensure_ascii=False))
    write('/media-audit.json',json.dumps(media_report(ARTICLES, MEDIA_LIBRARY),ensure_ascii=False,indent=2)+'\n')
    write('/media-triage.json',json.dumps(media_triage(ARTICLES, MEDIA_LIBRARY, REFERENCE_MEDIA, SM),ensure_ascii=False,indent=2)+'\n')
    write('/404.html',shell('Page not found','The requested page could not be found.','/404.html','<main id="main" class="wrap section empty-state"><h1>A path still to be written.</h1><p>This page is not in the archive.</p><a class="button outline" href="/explore/">Explore the articles</a></main>'))
    robots_text = 'User-agent: *\nAllow: /\n' if ALLOW_INDEXING else 'User-agent: *\nDisallow: /\n'
    if ALLOW_INDEXING:
        from xml.sax.saxutils import escape as xml_escape
        pages = ['/', '/explore/', '/timeline/', '/map/', '/persecution/', '/glossary/', '/languages/', '/heritage/', '/governance/', '/stewardship/', '/audit/', '/dossiers/', '/middle-assyrian/', '/case-files/', '/text-comparisons/', '/concordance/', '/identity-register/', '/royal-witnesses/', '/samaria-succession/', '/exile-provinces/', '/about/expansion/', '/about/evidence/', '/sources/', '/about/', '/credits/'] + bible_paths + [link(a['slug']) for a in ARTICLES]
        sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        sitemap += ''.join('<url><loc>' + xml_escape(public_url(path)) + '</loc></url>' for path in pages)
        write('/sitemap.xml', sitemap + '</urlset>\n')
        robots_text += 'Sitemap: ' + public_url('/sitemap.xml') + '\n'
    write('/expansion-metrics.json', json.dumps(METRICS, indent=2))
    write('/robots.txt', robots_text)
    write('/.nojekyll', '')
    from content_review import build as build_content_review
    write('/content-review.json', json.dumps(build_content_review(OUT, ARTICLES), ensure_ascii=False, indent=2))
    create_manifest(OUT, BASE_PATH, ALLOW_INDEXING)
    print(f'Generated {len(ARTICLES)} articles, {len(SOURCES)} source records and the Bible hub, verse index and chapter readers.')

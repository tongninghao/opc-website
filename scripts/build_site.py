"""Build the static brand site. Python standard library only; no runtime dependency."""
from pathlib import Path
from html import escape
import json
import re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

ROOT = Path(__file__).resolve().parents[1]
MEDIA = json.loads((ROOT / 'assets/media/manifest.json').read_text(encoding='utf-8'))
ARROW = '<span aria-hidden="true">↗</span>'
BUILD_ID = '20261009-film-01'

def versioned_url(url):
    """Keep navigation local and prevent cached V4 HTML from mixing into V5."""
    parsed = urlsplit(url)
    if parsed.scheme or parsed.netloc or not parsed.path.endswith(('.html', '.css', '.js')):
        return url
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query['v'] = BUILD_ID
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, urlencode(query), parsed.fragment))

def img(name, alt, prefix='', *, eager=False, sizes='(max-width: 700px) 100vw, 50vw', cls=''):
    data = MEDIA[name]
    variants = data['variants']
    default = next((v for v in variants if v['width'] >= 960), variants[-1])
    srcset = ', '.join(f'{prefix}{v["file"]} {v["width"]}w' for v in variants)
    loading = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img class="{cls}" src="{prefix}{default["file"]}" srcset="{srcset}" sizes="{sizes}" width="{default["width"]}" height="{default["height"]}" alt="{escape(alt)}" {loading} decoding="async">'

def link(url, text, cls='text-link'):
    return f'<a class="{cls}" href="{url}">{text} {ARROW}</a>'

def heading(kicker, title, desc='', *, level=2):
    return f'<div class="section-heading"><p class="eyebrow">{kicker}</p><h{level}>{title}</h{level}>' + (f'<p class="section-description">{desc}</p>' if desc else '') + '</div>'

def contact_band(p='', text='让一份心意，<br>有浙江的味道。'):
    return f'<section class="contact-band"><div class="container contact-band-inner"><div><p class="eyebrow">START A CONVERSATION</p><h2>{text}</h2></div><div><p>从礼赠灵感，到品牌共创。<br>欢迎与我们聊聊你的想法。</p>{link(p+"contact.html", "联系童寧號", "button button-gold")}</div></div></section>'

def page(file, title, description, active, body, *, hero='gift-hero'):
    p = '../' if '/' in file else ''
    def nav(url, label, key, cls=''):
        current = ' aria-current="page"' if key == active else ''
        return f'<a class="{cls}" href="{p}{url}"{current}>{label}</a>'
    canonical = 'https://tongninghao.com/' + ('' if file == 'index.html' else file)
    product_current = ' nav-current' if active in ('instant', 'cold-chain') else ''
    nav_html = nav('index.html','首页','home') + nav('pages/gift.html','礼赠系列','gift')
    nav_html += f'<details class="nav-group nav-products{product_current}" name="site-sections"><summary>风味系列 <span aria-hidden="true">⌄</span></summary><div class="nav-dropdown">{nav("pages/instant.html","日常热食","instant")}{nav("pages/cold-chain.html","冷链风味","cold-chain")}</div></details>'
    story_current = ' nav-current' if active in ('about', 'supply-chain') else ''
    nav_html += f'<details class="nav-group nav-story{story_current}" name="site-sections"><summary>品牌故事 <span aria-hidden="true">⌄</span></summary><div class="nav-dropdown">{nav("about.html","品牌理念","about")}{nav("about.html#founder","创始人","founder")}{nav("supply-chain.html","供应链构想","supply-chain")}{nav("index.html#brand-film","品牌纪录片","film")}</div></details>'
    nav_html += nav('flagship.html','空间构想','flagship') + nav('contact.html','联系交流','contact','nav-contact')
    film_script = '<script src="js/film.js" defer></script>' if active == 'home' else ''
    html = f'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#111113">
  <title>{title} · 童寧號</title>
  <meta name="description" content="{description}">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="zh_CN">
  <meta property="og:site_name" content="童寧號 TONGNINGHAO">
  <meta property="og:title" content="{title} · 童寧號">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="https://tongninghao.com/{MEDIA[hero]['variants'][-1]['file']}">
  <link rel="icon" type="image/png" href="{p}assets/media/favicon.png">
  <link rel="stylesheet" href="{p}css/site.css">
  <script>document.documentElement.classList.add('js');</script>
  <script src="{p}js/site.js" defer></script>
  {film_script}
</head>
<body data-page="{active}" data-build="{BUILD_ID}">
  <a class="skip-link" href="#main">跳转到主要内容</a>
  <header class="site-header">
    <div class="header-inner container">
      <a class="brand" href="{p}index.html" aria-label="童寧號首页"><img src="{p}assets/media/brand-mark.webp" width="56" height="56" alt=""><span class="brand-name">童寧號<small>TONGNINGHAO</small></span></a>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" hidden><span class="menu-lines" aria-hidden="true"></span><span data-menu-label>菜单</span></button>
      <nav id="site-nav" class="site-nav" aria-label="主导航">{nav_html}</nav>
    </div>
  </header>
  <main id="main" tabindex="-1">{body}</main>
  <footer class="site-footer"><div class="container">
    <div class="footer-top"><div><a class="footer-brand" href="{p}index.html">童寧號 <span>TONGNINGHAO</span></a><p>让浙江味道，走向世界。</p></div><nav aria-label="页脚导航">{link(p+'pages/gift.html','探索礼赠')}{link(p+'about.html','品牌故事')}{link(p+'contact.html','联系交流')}</nav></div>
    <p class="concept-note">童寧號为品牌概念项目。本站产品、包装与空间图像用于设计展示，包含 AI 辅助创作，不代表已开业门店或在售商品；暂未开放在线购买。</p>
    <div class="footer-bottom"><span>© 2026 童寧號 TONGNINGHAO</span><a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener noreferrer">浙ICP备2026051438号-1</a><a href="#main">返回顶部 ↑</a></div>
  </div></footer>
</body>
</html>
'''
    html = re.sub(r'(href|src)="([^"]+)"', lambda m: f'{m[1]}="{escape(versioned_url(m[2]), quote=True)}"', html)
    html = '\n'.join(line.rstrip() for line in html.splitlines()) + '\n'
    target = ROOT / file
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding='utf-8', newline='\n')

gift_themes = [
    ('01', 'gift-loquat', '时令鲜果', '枇杷的金黄，杨梅的绛红。<br>新鲜的季节感，装进一份心意。', 'seasonal'),
    ('02', 'gift-mooncake', '节日礼盒', '一粽一团圆，一饼一相逢。<br>让熟悉的节日，多一份仪式感。', 'festival'),
    ('03', 'gift-dendrobium', '地方风味', '从地方风味出发，探寻礼赠的新表达。<br>让一方水土，成为值得分享的故事。', 'local'),
]

home_cards = ''.join(f'<a class="theme-card" href="pages/gift.html#{anchor}"><div class="card-image">{img(asset, title+"礼盒概念图", sizes="(max-width: 700px) 100vw, 33vw")}<span class="image-label">礼盒概念</span></div><div class="card-title"><span class="number">{n}</span><h3>{title}</h3>{ARROW}</div><p>{desc}</p></a>' for n,asset,title,desc,anchor in gift_themes)
home = f'''
<section class="home-hero">
  <div class="hero-art">{img('gift-hero','黑金粽子礼盒、朱红月饼礼盒与枇杷的概念陈列',eager=True,sizes='100vw')}</div>
  <div class="container hero-content"><p class="eyebrow">TONGNINGHAO · 浙江风味礼赠</p><h1>浙江味道。<br>有礼，有新意。</h1><p class="hero-description">从浙江风味，到礼赠新体验。<br>让每次分享，都多一点心意。</p><div class="hero-actions">{link('pages/gift.html','探索礼赠系列','button button-gold')}{link('about.html','读懂童寧號','hero-story')}</div></div>
  <div class="hero-bottom container"><span>浙江好味道 · 礼赠新体验</span><a href="#brand-film">品牌纪录片 <span aria-hidden="true">↓</span></a><span>礼赠概念系列 / 01</span></div>
</section>
<section id="brand-film" class="section film-section" aria-labelledby="film-title"><div class="container">
  <div class="section-top"><div><p class="eyebrow">THE TONGNINGHAO FILM</p><h2 id="film-title">让味道，有故事可看。</h2></div><p class="film-intro">品牌纪录片，设计中。<br>关于浙江味道的下一种表达。</p></div>
  <figure class="film-player">
    <video id="brand-film-video" width="1920" height="1080" autoplay muted loop playsinline controls preload="metadata" poster="assets/video/brand-film-poster-v1.webp" aria-label="童寧號品牌纪录片设计中，八秒无声循环预告占位" aria-describedby="film-caption"><source src="assets/video/brand-film-placeholder-v1.mp4" type="video/mp4"><p>品牌纪录片正在设计中。<a href="assets/video/brand-film-placeholder-v1.mp4">打开占位短片</a></p></video>
    <figcaption id="film-caption" class="film-caption"><div><span class="film-badge">COMING SOON</span><span>品牌纪录片 · 设计中</span></div><button class="film-toggle" type="button" aria-controls="brand-film-video" hidden><span data-film-icon aria-hidden="true">▶</span><span data-film-label>播放预告</span></button></figcaption>
  </figure><p class="film-status" role="status" aria-live="polite"></p>
</div></section>
<section class="brand-intro container"><p class="eyebrow">A TASTE OF HOME. A GIFT OF CARE.</p><div><h2>熟悉的浙江味道。<br>全新的品牌表达。</h2><p>从一餐热食、一份冷链风味，到一盒有心意的礼物。童寧號通过数字化品牌体验，连接浙江美食与现代生活。</p></div></section>
<section id="gifts" class="section section-tinted"><div class="container"><div class="section-top">{heading('THE GIFT COLLECTION','选一份好味道。<br>送给重要的人。','从时令鲜果到节日食礼，寻找适合不同心意的礼赠灵感。')}{link('pages/gift.html','查看礼赠系列')}</div><div class="theme-grid">{home_cards}</div></div></section>
<section class="section container"><div class="editorial-row"><div class="editorial-image editorial-image--wide">{img('gift-homecoming','将礼盒递给亲人的团聚场景概念图')}<span class="image-label">礼赠场景构想</span></div><div class="editorial-copy"><p class="eyebrow">FOR EVERY MEANINGFUL MOMENT</p><h2>礼物的分量，<br>在心意里。</h2><p>一份家人间的惦念，一次节日里的问候，一段合作中的感谢。不同的相逢，值得不同的表达。</p><ul class="occasion-list"><li><span>亲友相聚</span><span>把熟悉的味道带回家</span></li><li><span>节日问候</span><span>让岁时心意有形可见</span></li><li><span>商务致意</span><span>以地方风物表达感谢</span></li></ul>{link('contact.html?interest=gift','聊聊你的礼赠想法')}</div></div></section>
<section class="section flavors-section"><div class="container"><div class="section-top">{heading('ONE ORIGIN. MANY EXPRESSIONS.','浙江味道，不止于礼。','热食、鲜藏与礼赠，是童寧號对同一份地方味道的三种构想。')}</div><div class="flavor-grid"><a class="flavor-card" href="pages/instant.html">{img('noodles','三鲜面概念图')}<div><p class="eyebrow">DAILY COMFORT</p><h3>日常热食</h3><p>人间烟火，落在一碗一筷间。</p><span>探索堂食与外带 {ARROW}</span></div></a><a class="flavor-card" href="pages/cold-chain.html">{img('fish-balls','温州鱼丸概念图')}<div><p class="eyebrow">LOCAL FLAVOURS</p><h3>冷链风味</h3><p>把地方风味，带向更多餐桌。</p><span>探索冷链产品构想 {ARROW}</span></div></a></div></div></section>
<section class="section container"><div class="story-strip"><div><p class="eyebrow">THE STORY OF TONGNINGHAO</p><h2>传统味道。<br>用新的方式表达。</h2></div><div><p>一个品牌，三份坚持。<br>以初心回应需求，以专注积累品质，<br>让浙江味道持续传递。</p>{link('about.html','了解品牌故事')}</div></div></section>
{contact_band()}
'''
page('index.html','浙江风味 · 礼赠系列','童寧號，从浙江风味出发，探索时令鲜果、节日食礼与礼赠系列的当代表达。浏览礼盒概念、品牌故事与合作交流入口。','home',home)

def subhero(kicker,title,description,asset,alt,p='../'):
    return f'<section class="sub-hero"><div class="container sub-hero-inner"><div><p class="eyebrow">{kicker}</p><h1>{title}</h1><p>{description}</p><span class="status-label">品牌概念 · 持续探索</span></div><div class="sub-hero-image">{img(asset,alt,p,eager=True)}</div></div></section>'

gift = subhero('THE ART OF GIVING','好味道。<br>更好的心意。','从时令鲜果到节日食礼，让浙江好味成为一份好礼。<br>不同场合，不同选择，同样用心。','gift-hero','童寧號黑金与朱红礼盒概念陈列')
gift += '<nav class="collection-nav container" aria-label="礼赠系列"><a href="#seasonal">01 时令鲜果</a><a href="#festival">02 节日礼盒</a><a href="#local">03 地方风味</a></nav>'
collections = [
 ('seasonal','01 / SEASONAL GIFTS','时令鲜果','新鲜的季节感，装进一份心意。',[
  ('gift-loquat','枇杷礼盒','金黄入礼，初夏有信。以枇杷为主角，表达时令与分享的心意。','时令鲜果 · 亲友分享'),
  ('gift-bayberry','杨梅礼盒','一抹绛红，一份江南记忆。用鲜明的风物个性，传递季节问候。','时令鲜果 · 季节问候')]),
 ('festival','02 / FESTIVAL GIFTS','节日礼盒','在熟悉的节日里，郑重表达一次。',[
  ('gift-zongzi','粽子礼盒','粽叶裹住风味，也裹住相聚的期待。以传统节物，回应端午心意。','端午食礼 · 节日问候'),
  ('gift-mooncake','月饼礼盒','一轮圆满，一份惦念。以月饼承载中秋的团圆与祝福。','中秋食礼 · 团圆致意')]),
 ('local','03 / REGIONAL GIFTS','地方风味','让有个性的地方风味，成为礼物。',[
  ('gift-dendrobium','石斛礼盒','从地方物产中寻找灵感，以克制的包装语言，表达珍视。','地方物产 · 包装探索'),
  ('gift-pork','猪油渣礼盒','熟悉的地方小食，也可以拥有一份郑重的礼赠表达。','地方小食 · 风味记忆')]),
]
for anchor,kicker,title,desc,items in collections:
    gift += f'<section id="{anchor}" class="section collection-section"><div class="container">{heading(kicker,title,desc)}<div class="product-grid">'
    for asset,name,copy,tags in items:
        gift += f'<article class="product-card"><div class="card-image">{img(asset,name+"包装概念图","../")}<span class="image-label">包装概念</span></div><div class="product-copy"><p class="eyebrow">{tags}</p><h3>{name}</h3><p>{copy}</p>{link("../contact.html?interest="+asset,"交流这份礼赠灵感")}</div></article>'
    gift += '</div></div></section>'
gift += '<section class="section container"><div class="note-panel"><p class="eyebrow">BEFORE WE BEGIN</p><h2>从一份清楚的想法开始。</h2><p>以上为礼盒设计与产品方向展示，尚未形成在售商品。规格、配方、价格、定制方式及交付安排均未确定。欢迎围绕使用场景、数量设想、预算方向和时间安排交流，我们将其作为后续产品探索的参考。</p>'+link('../contact.html?interest=gift','整理你的礼赠想法')+'</div></section>'
gift += contact_band('../')
page('pages/gift.html','礼赠系列','探索童寧號时令鲜果、节日礼盒与地方风味三组礼赠概念，了解枇杷、杨梅、粽子、月饼等礼盒设计灵感。','gift',gift)

instant = subhero('DAILY COMFORT','熟悉的热食。<br>每天的新期待。','在热气与鲜香之间，探索浙江风味的日常表达。<br>堂食与外带，是同一份烟火气的不同去处。','noodles','三鲜面与品牌餐具概念图')
instant += f'<section class="section container">{heading("TASTES OF EVERYDAY LIFE","一碗一筷，皆有滋味。","从熟悉的面食与年糕出发，构想简单、温暖的日常餐桌。")}<div class="food-grid">'
for asset,name,desc in [('noodles','三鲜面','鲜味相逢，一碗热汤里的慰藉。'),('fried-noodles','炒面','把烟火气，留在每一口之间。'),('rice-cake','年糕','熟悉的口感，日常的地方滋味。')]:
    instant += f'<article>{img(asset,name+"概念图","../",sizes="(max-width: 700px) 100vw, 33vw")}<h3>{name}</h3><p>{desc}</p></article>'
instant += f'</div></section><section class="section section-tinted"><div class="container editorial-row"><div class="editorial-image editorial-image--wide">{img("takeaway","童寧號餐食外带包装概念图","../")}</div><div class="editorial-copy">{heading("FROM TABLE TO EVERYDAY","让烟火气，<br>走进日常。","堂食感受温度，外带延续心意。我们希望用统一的餐具与包装语言，把地方风味与现代生活连接起来。")}<p class="small-note">当前为餐食与包装构想，暂无实际门店、外卖入口或可下单菜单。</p>{link("../flagship.html","看看空间构想")}</div></div></section>' + contact_band('../','从一餐一味，<br>聊聊更多可能。')
page('pages/instant.html','日常热食','童寧號堂食与外带概念：从三鲜面、炒面与年糕出发，探索浙江风味的日常表达。当前为品牌设计展示。','instant',instant,hero='noodles')

cold = subhero('LOCAL FLAVOURS, SHARED','浙江鲜味。<br>向更多餐桌出发。','从鱼丸到燕皮馄饨，探索地方风味的产品化表达。<br>把熟悉的浙江味道，想象到更远的餐桌。','fish-balls','温州鱼丸包装与烹饪呈现概念图')
cold += '<section class="section container">'+heading('A CLOSER LOOK','从两种风味开始。','让产品有辨识度，也让地方风味有可讲述的来处。')+'<div class="product-grid">'
for asset,name,desc in [('fish-balls','温州鱼丸','以地方鱼丸为灵感，探索从食材、包装到餐桌呈现的完整表达。'),('wonton','燕皮馄饨','以薄皮与内馅的层次感为起点，构想适合家庭餐桌的地方风味。')]:
    cold += f'<article class="product-card"><div class="card-image">{img(asset,name+"概念图","../")}</div><div class="product-copy"><h3>{name}</h3><p>{desc}</p></div></article>'
cold += '</div></section><section class="section section-tinted"><div class="container">'+heading('THE NEXT CHAPTER','好味道，需要完整的准备。','冷链是未来产品探索方向。真正走向餐桌前，还有这些需要认真完成的工作。')+'<ol class="principle-grid"><li><span>01</span><h3>产品定义</h3><p>明确配方、规格、烹饪方式与标签信息。</p></li><li><span>02</span><h3>品质验证</h3><p>在实际开发中验证口感、储存条件与保质期。</p></li><li><span>03</span><h3>交付设计</h3><p>结合真实供应条件，确定包装与配送方案。</p></li></ol><p class="small-note">以上为未来规划。当前为产品构想，尚未投产，也未开放购买。</p></div></section>' + contact_band('../','一起探索，<br>地方风味的新表达。')
page('pages/cold-chain.html','冷链风味','童寧號冷链产品构想：以温州鱼丸与燕皮馄饨为起点，探索地方风味、包装与餐桌表达。当前未投产或销售。','cold-chain',cold,hero='fish-balls')

about = f'<section class="page-intro container">{heading("OUR STORY","让浙江味道，<br>走向世界。","童寧號，以地方风味为起点，探索传统美食与现代生活之间的连接。",level=1)}</section>'
about += f'<section class="section section-tinted"><div class="container editorial-row"><div class="brand-portrait">{img("brand","童寧號黑金品牌标识",sizes="(max-width: 700px) 90vw, 40vw",eager=True)}</div><div class="editorial-copy"><p class="eyebrow">A NAME. THREE COMMITMENTS.</p><h2>一个品牌，<br>三份坚持。</h2><div class="brand-values"><div><strong>童</strong><div><h3>初心</h3><p>从市场需求出发，创造被消费者认可的浙江味道。</p></div></div><div><strong>寧</strong><div><h3>专注</h3><p>一心一意做好每一个产品，用坚持建立品质信任。</p></div></div><div><strong>號</strong><div><h3>传承</h3><p>让浙江味道持续传递，走向更远的未来。</p></div></div></div></div></div></section>'
about += f'<section class="section container"><div class="founder-row"><div class="founder-portrait">{img("founder","童寧號创始人周斌",sizes="(max-width: 700px) 90vw, 40vw")}</div><div class="founder-copy"><p class="eyebrow">A NOTE FROM THE FOUNDER</p><blockquote>“希望通过数字化方式，<br>连接传统浙江美食<br>与现代生活。”</blockquote><p>从产品出发，以品质为基础，打造具有长期生命力的中国美食品牌。</p><div class="founder-signature"><strong>周斌</strong><span>Boobi · 童寧號创始人</span></div></div></div></section>'
about += '<section class="section section-tinted"><div class="container">'+heading('FROM AN IDEA TO A BRAND','从数字品牌空间开始。','现在，童寧號是一项品牌概念探索。我们从视觉、产品与体验的表达开始，逐步思考更长远的可能。')+'<ol class="journey-list"><li><span>当前阶段</span><h3>数字品牌空间</h3><p>探索品牌叙事、产品概念与交流方式。</p></li><li><span>未来构想</span><h3>门店与产品体验</h3><p>让地方风味与空间体验形成完整表达。</p></li><li><span>长期愿景</span><h3>更远的餐桌</h3><p>持续探索供应体系与跨地域的风味分享。</p></li></ol></div></section>'+contact_band()
about = about.replace('<div class="founder-row">', '<div id="founder" class="founder-row">')
about = about.replace(contact_band(), '')
about += f'<section class="section container"><div class="editorial-row"><div class="editorial-image editorial-image--wide">{img("supply-home","冷链配送到家的未来场景构想")}</div><div class="editorial-copy">{heading("BEHIND EVERY DELIVERY","好味道的背后，<br>每一步都算数。","从食材处理、包装出库，到门店与家庭餐桌。一起看看童寧號对完整供应链的构想。")}{link("supply-chain.html","探索供应链构想")}</div></div></section>'
about += f'<section class="section section-tinted"><div class="container story-strip"><div><p class="eyebrow">THE TONGNINGHAO FILM</p><h2>让味道，<br>有故事可看。</h2></div><div><p>品牌纪录片正在设计中。<br>下一次，用影像讲述浙江味道。</p>{link("index.html#brand-film","前往纪录片专区")}</div></div></section>' + contact_band()
page('about.html','品牌故事','童寧號的初心、专注与传承。了解创始人周斌 Boobi 的品牌主张，以及连接浙江传统美食与现代生活的长期愿景。','about',about,hero='brand')

supply = '<section class="page-intro container">'+heading('BEHIND EVERY DELIVERY','好味道的背后，<br>每一步都算数。','从一份食材，到一次送达。我们希望把制作、包装与配送，连接成完整的品牌体验。',level=1)+'<p class="supply-note">以下为供应链与配送的概念场景，尚未运营。图中顺丰等物流标识用于场景示意，不代表已建立合作。</p></section>'
supply += '<nav class="collection-nav container" aria-label="供应链构想"><a href="#making">01 制作</a><a href="#packing">02 仓配</a><a href="#delivery">03 送达</a></nav>'
supply_chapters = [
 ('making','01 / THE MAKING','从食材，到风味。','把地方风味做成产品，需要从最初的处理与制作认真思考。',[
   ('supply-prep','食材处理','探索原料选择与处理流程，让产品的每一步都有清楚的起点。'),
   ('supply-production','产品制作','连接风味与制作方式，构想稳定、可重复的产品体验。')]),
 ('packing','02 / READY TO TRAVEL','为下一程，做好准备。','包装与仓配，也是味道体验的一部分。',[
   ('supply-warehouse','低温仓配','围绕未来产品的实际需要，规划储存、出库与运输衔接。'),
   ('supply-packing','包装出库','把产品保护、包装识别与开箱体验，放在同一份设计里思考。')]),
 ('delivery','03 / THE LAST MILE','让相逢，发生在餐桌。','去往门店，或送到家门口，都是风味与生活相遇的方式。',[
   ('supply-store','门店供给','构想门店与供应端的连接，让日常餐桌拥有连贯的品牌体验。'),
   ('supply-home','到家送达','探索电商与到家配送，让更多人有机会分享浙江的地方味道。')]),
]
for anchor,kicker,title,desc,items in supply_chapters:
    supply += f'<section id="{anchor}" class="section collection-section"><div class="container">{heading(kicker,title,desc)}<div class="supply-grid">'
    for asset,title,copy in items:
        supply += f'<figure class="supply-card"><div class="supply-image">{img(asset,title+"概念场景图",eager=asset=="supply-prep",sizes="(max-width: 700px) 100vw, 50vw")}<span class="image-label">未来场景构想</span></div><figcaption><h3>{title}</h3><p>{copy}</p></figcaption></figure>'
    supply += '</div></div></section>'
supply += f'<section class="section container"><div class="story-strip"><div><p class="eyebrow">BACK TO THE TASTE</p><h2>所有准备，<br>为了这一口。</h2></div><div><p>从地方风味的产品构想出发，<br>逐步思考通往更多餐桌的可能。</p>{link("pages/cold-chain.html","回到冷链风味")}</div></div></section>'+contact_band(text='一起想象，<br>味道的下一程。')
page('supply-chain.html','供应链构想','从食材处理、产品制作、冷链仓配与包装出库，到门店与家庭配送。了解童寧號未来供应链的概念设计，当前尚未运营。','supply-chain',supply,hero='supply-home')

space = subhero('A PLACE TO FEEL THE BRAND','好味道，<br>也有好空间。','温暖的木色，克制的金色，与熟悉的烟火气。<br>这是童寧號对未来品牌空间的想象。','space','童寧號木色与暖灯的室内空间概念图',p='')
space += '<section class="section container">'+heading('THE SPATIAL LANGUAGE','让风味，也有空间的温度。','以下图像为未来门店的设计构想，尚无实际开业门店或到店地址。')
for i,(asset,title,desc) in enumerate([('store','街巷里的第一眼','以黑金门头建立品牌识别，用温暖的光线迎接每一次相逢。'),('dining','一席之间的日常','让动线、座席与材质共同服务于自在的用餐感受。'),('detail','细节里的品牌心意','从餐具、包装到空间陈设，让视觉语言在每一个接触点保持一致。')]):
    space += f'<figure class="space-feature"><div>{img(asset,title+"概念图",sizes="100vw")}</div><figcaption><span class="number">0{i+1}</span><h3>{title}</h3><p>{desc}</p></figcaption></figure>'
space += '</section>'+contact_band(text='一起想象，<br>下一处相逢。')
page('flagship.html','空间构想','探索童寧號未来门店的空间概念，以黑金标识、温暖木色和东方细节连接地方风味与日常体验。当前暂无实际门店。','flagship',space,hero='space')

contact = '<section class="page-intro container">'+heading('LET’S START WITH AN IDEA','一份心意，<br>从一次交流开始。','无论是礼赠灵感，还是品牌与设计合作，欢迎把你的想法告诉童寧號。',level=1)+'</section>'
contact += '''<section class="section contact-section container"><div class="contact-layout"><div class="contact-methods"><article class="contact-method"><p class="eyebrow">01 / EMAIL</p><h2>写信给我们</h2><a class="contact-address" href="mailto:tongninghao@gmail.com">tongninghao@gmail.com <span aria-hidden="true">↗</span></a><p>适合分享完整想法、参考资料或合作提议。</p><a id="email-brief" class="text-link" href="mailto:tongninghao@gmail.com?subject=%E7%AB%A5%E5%AF%A7%E8%99%9F%20%7C%20%E7%A4%BC%E8%B5%A0%E6%83%B3%E6%B3%95">打开邮件，聊聊想法 <span aria-hidden="true">↗</span></a></article><article class="contact-method"><p class="eyebrow">02 / WECHAT</p><h2>添加微信交流</h2><div class="wechat-row"><img src="assets/media/wechat-qr.png" width="180" height="180" alt="微信 Boobe_bb 的联系二维码" loading="lazy"><div><p class="wechat-id">Boobe_bb</p><button class="button button-outline" type="button" data-copy="Boobe_bb" hidden>复制微信号</button><p class="small-note">可用微信扫描二维码，<br>或搜索上方微信号。</p></div></div><p class="copy-status" role="status" aria-live="polite"></p></article></div><aside class="brief-card"><p class="eyebrow">A THOUGHTFUL START</p><h2>聊之前，可以想想这些。</h2><p id="interest-note" class="interest-note" hidden></p><ol><li><h3>为谁准备？</h3><p>亲友、同事、客户，或是一次特别的相聚。</p></li><li><h3>想表达什么？</h3><p>节日祝福、感谢、纪念，或地方风味的分享。</p></li><li><h3>有什么设想？</h3><p>喜欢的系列、数量设想、预算方向与时间安排。</p></li></ol><p class="small-note">当前处于品牌概念阶段，交流用于探讨想法与合作可能，不构成报价、接单或交付承诺。</p></aside></div></section>'''
page('contact.html','联系交流','通过邮箱 tongninghao@gmail.com 或微信 Boobe_bb，与童寧號交流礼赠灵感、品牌设计及合作想法。当前处于品牌概念阶段。','contact',contact)

pages = ['index.html','pages/gift.html','pages/instant.html','pages/cold-chain.html','about.html','supply-chain.html','flagship.html','contact.html']
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(f'  <url><loc>https://tongninghao.com/{"" if f == "index.html" else f}</loc></url>' for f in pages) + '\n</urlset>\n'
(ROOT / 'sitemap.xml').write_text(sitemap, encoding='utf-8', newline='\n')
(ROOT / 'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://tongninghao.com/sitemap.xml\n', encoding='utf-8', newline='\n')
print(f'Built {len(pages)} static pages, sitemap and robots.txt.')

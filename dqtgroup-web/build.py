import pathlib,json
R=pathlib.Path(__file__).parent/'www'
CSS='''*{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#f6f9f6;--panel:#e4ece5;--ink:#1d3540;--body:#43565e;--green:#2f6b46;--line:#cbd8ce}
body{font:17px/1.6 "Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;background:var(--bg);color:var(--body)}
a{color:var(--green);text-underline-offset:3px}a:focus-visible{outline:3px solid var(--green);outline-offset:3px;border-radius:3px}
.w{max-width:1040px;margin:0 auto;padding:0 24px}
header .w{display:flex;justify-content:space-between;align-items:center;padding-top:22px;padding-bottom:22px}
.brand{display:flex;align-items:center;gap:12px;color:var(--ink);font-weight:600;font-size:21px;text-decoration:none}
.brand img{height:38px;width:auto}
.brand,.lang a{white-space:nowrap}.lang a{padding:8px 4px;margin-left:12px;font-size:15px}.lang [aria-current]{color:var(--ink);text-decoration:none;font-weight:600}
h1,h2,h3{color:var(--ink);font-weight:600;line-height:1.25;text-wrap:balance}
.hero{padding:72px 0 80px}.hero h1{font-size:clamp(32px,5vw,50px);max-width:17em;letter-spacing:-.015em}
.hero p{font-size:19px;max-width:38em;margin-top:22px}
h2{font-size:26px;margin-bottom:8px}
.fields{list-style:none;border-top:1px solid var(--line)}
.fields li{display:grid;grid-template-columns:5fr 7fr;gap:8px 40px;padding:30px 0;border-bottom:1px solid var(--line)}
.fields h3{font-size:20px}.fields a{display:inline-block;margin-top:12px;font-weight:600}
.small{font-size:15px;margin-top:8px}
.co{background:var(--panel);margin-top:80px;padding:56px 0 64px}
dl{display:grid;grid-template-columns:5fr 7fr;gap:14px 40px;margin-top:22px}dt{color:var(--ink);font-weight:600}dd{overflow-wrap:anywhere}
footer{padding:26px 0;font-size:15px}
@media(max-width:640px){.lang a{margin-left:6px;font-size:14px}.w{padding:0 20px}.hero{padding:40px 0 56px}.fields li,dl{grid-template-columns:1fr;gap:6px}dd{margin-bottom:12px}.co{margin-top:56px}}'''
L={
'vi':dict(path='/',title='DQT Group | Công ty Cổ phần DQT Group',desc='Công ty Cổ phần DQT Group: tìm nguồn hàng Việt Nam, quản trị và tự động hóa doanh nghiệp, điều phối dịch vụ chăm sóc sức khỏe.',
 h1='Chúng tôi kết nối khách hàng với đúng đơn vị tại Việt Nam',
 p='DQT Group là công ty cổ phần Việt Nam hoạt động trong nhiều lĩnh vực. Mỗi lĩnh vực có trang riêng, để Quý khách tìm đúng dịch vụ và liên hệ đúng người.',
 f='Lĩnh vực hoạt động',
 items=[('Tìm nguồn hàng Việt Nam','Giúp người mua nước ngoài tìm xưởng sản xuất, hỏi giá và so sánh điều kiện đặt hàng tại Việt Nam.','','Xem dịch vụ tìm nguồn hàng','https://sourcing.dqtgroup.vn/'),
 ('Quản trị và tự động hóa doanh nghiệp','Đối chiếu số liệu, lập báo cáo và tự động hóa việc lặp lại cho doanh nghiệp, dưới thương hiệu Bank & Corp.','Bank & Corp không phải ngân hàng, không nhận tiền gửi, không cho vay và không môi giới khoản vay.','Xem trang Bank & Corp','https://ai.bankandcorp.com/'),
 ('Chăm sóc sức khỏe','Đặt lịch và điều phối dịch vụ với các đơn vị y tế đối tác.','DQT Group là đơn vị điều phối, không phải cơ sở khám chữa bệnh.','Xem dịch vụ sức khỏe','https://care.dqtgroup.vn/vi/')],
 c='Thông tin công ty',
 dl=[('Tên pháp lý','Công ty Cổ phần DQT Group'),('Tên tiếng Anh','DQT Group Joint Stock Company'),('Mã số thuế','5702209273'),('Trụ sở đăng ký','Tổ 10, Khu phố Yết Kiêu 5, Phường Hồng Gai, Tỉnh Quảng Ninh, Việt Nam'),('Địa chỉ liên lạc tại Hà Nội','Park 12, Vinhomes Times City, Phường Vĩnh Tuy, Hà Nội'),('Hợp tác và doanh nghiệp','<a href="mailto:office@dqtgroup.vn">office@dqtgroup.vn</a>'),('Chăm sóc khách hàng','<a href="mailto:vipcare@dqtgroup.vn">vipcare@dqtgroup.vn</a>'),('Điện thoại','<a href="tel:+84389081091">0389 081 091</a>')]),
'en':dict(path='/en/',title='DQT Group | DQT Group Joint Stock Company, Vietnam',desc='DQT Group Joint Stock Company, Vietnam: Vietnam sourcing, business management and automation, and healthcare service coordination.',
 h1='We connect clients with the right partners in Vietnam',
 p='DQT Group is a Vietnamese joint stock company working in several fields. Each field has its own site, so you can find the right service and reach the right people.',
 f='What we do',
 items=[('Vietnam sourcing','We help overseas buyers find factories in Vietnam, request quotes and compare order terms.','','Visit the sourcing site','https://sourcing.dqtgroup.vn/'),
 ('Business management and automation','Data reconciliation, reporting and automation of repetitive work for companies, under the Bank & Corp brand.','Bank & Corp is not a bank. It does not take deposits, lend money or broker loans.','Visit Bank & Corp (in Vietnamese)','https://ai.bankandcorp.com/'),
 ('Healthcare services','Booking and coordination with partner medical providers in Vietnam.','DQT Group coordinates services and is not a medical facility.','Visit the healthcare site','https://care.dqtgroup.vn/')],
 c='Company details',
 dl=[('Legal name','DQT Group Joint Stock Company'),('Vietnamese name','Công ty Cổ phần DQT Group'),('Tax code','5702209273'),('Registered office','To 10, Khu pho Yet Kieu 5, Hong Gai Ward, Quang Ninh Province, Viet Nam'),('Contact address in Hanoi','Park 12, Vinhomes Times City, Vinh Tuy Ward, Hanoi, Viet Nam'),('Partnerships and business','<a href="mailto:office@dqtgroup.vn">office@dqtgroup.vn</a>'),('Customer care','<a href="mailto:vipcare@dqtgroup.vn">vipcare@dqtgroup.vn</a>'),('Phone','<a href="tel:+84389081091">+84 389 081 091</a>')])}
B='https://www.dqtgroup.vn'
e=lambda s:s.replace('&','&amp;') if '<' not in s else s
for k,d in L.items():
    ld=json.dumps({"@context":"https://schema.org","@type":"Organization","name":"DQT Group","legalName":"DQT Group Joint Stock Company","url":B+"/","logo":B+"/logo.svg","taxID":"5702209273","email":"office@dqtgroup.vn","telephone":"+84389081091"})
    items=''.join(f'<li><h3>{e(a)}</h3><div><p>{e(b)}</p>'+(f'<p class="small">{e(n)}</p>' if n else '')+f'<a href="{u}">{e(t)}</a></div></li>\n' for a,b,n,t,u in d['items'])
    dl=''.join(f'<dt>{a}</dt><dd>{b}</dd>\n' for a,b in d['dl'])
    lang=''.join(f'<a href="{p}" lang="{c}" hreflang="{c}"'+(' aria-current="page"' if c==k else '')+f'>{t}</a>' for c,p,t in (('vi','/','Tiếng Việt'),('en','/en/','English')))
    h=f'''<!DOCTYPE html>
<html lang="{k}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(d['title'])}</title><meta name="description" content="{d['desc']}">
<link rel="canonical" href="{B}{d['path']}"><link rel="alternate" hreflang="vi" href="{B}/"><link rel="alternate" hreflang="en" href="{B}/en/"><link rel="alternate" hreflang="x-default" href="{B}/">
<meta property="og:title" content="DQT Group"><meta property="og:description" content="{d['desc']}"><meta property="og:type" content="website"><meta property="og:url" content="{B}{d['path']}">
<link rel="icon" type="image/svg+xml" href="/logo.svg">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600&amp;display=swap">
<style>{CSS}</style><script type="application/ld+json">{ld}</script></head>
<body><header><div class="w"><a class="brand" href="{d['path']}"><img src="/logo.svg" alt="" width="42" height="38">DQT Group</a><nav class="lang" aria-label="Language">{lang}</nav></div></header>
<main><div class="hero"><div class="w"><h1>{d['h1']}</h1><p>{d['p']}</p></div></div>
<section class="w"><h2 style="margin-bottom:22px">{d['f']}</h2><ul class="fields">{items}</ul></section>
<section class="co"><div class="w"><h2>{d['c']}</h2><dl>{dl}</dl></div></section></main>
<footer><div class="w">© 2027 DQT Group JSC</div></footer></body></html>
'''
    f=R/('index.html' if k=='vi' else 'en/index.html'); f.write_text(h,encoding='utf-8')
(R/'404.html').write_text('<!DOCTYPE html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Không tìm thấy trang | DQT Group</title><body style="font:17px/1.6 system-ui,sans-serif;background:#f6f9f6;color:#1d3540;padding:12vh 24px;max-width:640px;margin:auto"><h1>Không tìm thấy trang này</h1><p>Page not found.</p><p><a style="color:#2f6b46" href="/">Về trang chủ DQT Group</a> · <a style="color:#2f6b46" href="https://care.dqtgroup.vn/vi/">Dịch vụ sức khỏe</a></p></body></html>\n',encoding='utf-8')
(R/'_redirects').write_text('/tu-kiem-tra https://care.dqtgroup.vn/tu-kiem-tra 301\n/tu-kiem-tra/ https://care.dqtgroup.vn/tu-kiem-tra 301\n')
(R/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {B}/sitemap.xml\n')
sm=lambda us:'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{u}</loc></url>\n' for u in us)+'</urlset>\n'
(R/'sitemap.xml').write_text(sm([B+'/',B+'/en/']))
C=R.parent/'care';H='https://care.dqtgroup.vn'
(C/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {H}/sitemap.xml\n')
(C/'sitemap.xml').write_text(sm([H+p for p in ('/','/vi/','/ko/','/ja/','/tu-kiem-tra')]))

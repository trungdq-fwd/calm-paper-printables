import pathlib,json
R=pathlib.Path(__file__).parent/'www'
CSS='''*{box-sizing:border-box;margin:0;padding:0}
:root{--son:#a62a20;--then:#1b100d;--trung:#eceae3;--ink:#241512;--body:#4b3a35}
body{font:17px/1.6 "Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;background:var(--trung);color:var(--body)}
a{color:var(--son);text-underline-offset:4px;text-decoration-thickness:1px}a:hover{text-decoration-thickness:3px}
a:focus-visible{outline:3px solid currentColor;outline-offset:4px}
.w{max-width:1360px;margin:0 auto;padding:0 40px}
.top{background:var(--son);color:#fff}.top a{color:#fff}
.bar{display:flex;justify-content:space-between;align-items:center;padding-top:24px;padding-bottom:24px}
.brand{display:flex;align-items:center;gap:12px;font:600 23px/1 Phudu,"Be Vietnam Pro",sans-serif;text-decoration:none;white-space:nowrap}
.brand img{height:36px;width:auto;filter:brightness(0) invert(1)}
.lang a{display:inline-block;padding:10px 4px;margin-left:16px;font-size:15px;white-space:nowrap}.lang [aria-current]{text-decoration:none;font-weight:600}
h1,h2,h3{font-family:Phudu,"Be Vietnam Pro",sans-serif;text-wrap:balance}
.hero{display:grid;grid-template-columns:8fr 4fr;gap:24px 64px;align-items:end;padding-top:40px;padding-bottom:48px}
h1{font-weight:700;font-size:clamp(36px,5.4vw,80px);line-height:1.12}
.hero p{font-size:18px;max-width:34em;padding-bottom:10px}
.pano{display:block;width:100%;height:auto;background:var(--son)}
.fields{list-style:none;display:grid;grid-template-columns:5fr 4fr 4fr;gap:0 48px;padding-top:44px;padding-bottom:88px}
.fields img{display:none}
h3{font-weight:700;font-size:28px;line-height:1.2;color:var(--ink);margin-bottom:12px}
.fields p{max-width:32em}.fields a{display:inline-block;margin-top:16px;font-weight:600}
.small{font-size:15px;margin-top:10px}
.co{background:var(--then);color:#d9cfc8;padding:72px 0 40px}.co a{color:#fff}
.co .g{display:grid;grid-template-columns:5fr 8fr;gap:32px 48px}
h2{font-weight:700;font-size:40px;line-height:1.15;color:#fff}
dl{display:grid;grid-template-columns:1fr 1fr;gap:26px 48px}dt{font-size:15px;color:#b3a29a}dd{color:#fff;overflow-wrap:anywhere}
.end{margin-top:64px;font-size:15px;color:#b3a29a}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
@media(max-width:800px){.w{padding-left:20px;padding-right:20px}.bar{padding-top:16px;padding-bottom:16px}.brand{font-size:20px}.lang a{margin-left:8px;font-size:14px}
.hero{grid-template-columns:1fr;padding-top:28px;padding-bottom:36px}.pano{display:none}
.fields{grid-template-columns:1fr;gap:48px;padding:0 0 64px}.fields li>div{padding:22px 20px 0}.fields img{display:block;width:100%;height:auto}h3{font-size:26px}
.co{padding-top:52px}.co .g,dl{grid-template-columns:1fr}dl{gap:18px}h2{font-size:32px}}'''
L={
'vi':dict(path='/',title='DQT Group | Công ty Cổ phần DQT Group',desc='Công ty Cổ phần DQT Group: tìm nguồn hàng Việt Nam, quản trị và tự động hóa doanh nghiệp, điều phối dịch vụ chăm sóc sức khỏe.',
 h1='Chúng tôi kết nối khách hàng với đúng đơn vị tại Việt Nam',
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
ALT={'vi':('Tranh sơn mài: bến sông chở hàng, người ghi sổ bên bàn tính và người bắt mạch cho cụ bà trước hiên nhà',['Thuyền chở vải, gốm và mây tre','Hai người ghi sổ bên bàn tính','Người bắt mạch cho cụ bà']),
'en':('Lacquer painting: cargo boats on a river, two people keeping accounts with an abacus, and a woman taking an elder\'s pulse',['Boats carrying cloth, pottery and baskets','Two people keeping accounts with an abacus','A woman taking an elder\'s pulse'])}
SZ=[(960,720),(800,600),(800,600)]
e=lambda s:s.replace('&','&amp;') if '<' not in s else s
for k,d in L.items():
    ld=json.dumps({"@context":"https://schema.org","@type":"Organization","name":"DQT Group","legalName":"DQT Group Joint Stock Company","url":B+"/","logo":B+"/logo.svg","taxID":"5702209273","email":"office@dqtgroup.vn","telephone":"+84389081091"})
    items=''.join(f'<li><img src="/tranh-{i+1}.webp" alt="{ALT[k][1][i]}" width="{SZ[i][0]}" height="{SZ[i][1]}" loading="lazy"><div><h3>{e(a)}</h3><p>{e(b)}</p>'+(f'<p class="small">{e(n)}</p>' if n else '')+f'<a href="{u}">{e(t)}</a></div></li>\n' for i,(a,b,n,t,u) in enumerate(d['items']))
    dl=''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>\n' for a,b in d['dl'])
    lang=''.join(f'<a href="{p}" lang="{c}" hreflang="{c}"'+(' aria-current="page"' if c==k else '')+f'>{t}</a>' for c,p,t in (('vi','/','Tiếng Việt'),('en','/en/','English')))
    h=f'''<!DOCTYPE html>
<html lang="{k}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(d['title'])}</title><meta name="description" content="{d['desc']}">
<link rel="canonical" href="{B}{d['path']}"><link rel="alternate" hreflang="vi" href="{B}/"><link rel="alternate" hreflang="en" href="{B}/en/"><link rel="alternate" hreflang="x-default" href="{B}/">
<meta property="og:title" content="DQT Group"><meta property="og:description" content="{d['desc']}"><meta property="og:image" content="{B}/chia-se.jpg"><meta property="og:type" content="website"><meta property="og:url" content="{B}{d['path']}">
<link rel="icon" type="image/svg+xml" href="/logo.svg">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600&amp;family=Phudu:wght@600;700&amp;display=swap">
<style>{CSS}</style><script type="application/ld+json">{ld}</script></head>
<body><div class="top"><header class="w bar"><a class="brand" href="{d['path']}"><img src="/logo.svg" alt="" width="40" height="36">DQT Group</a><nav class="lang" aria-label="Language">{lang}</nav></header>
<div class="w hero"><h1>{d['h1']}</h1><p>{d['p']}</p></div></div>
<main><img class="pano" src="/tranh.webp" alt="{ALT[k][0]}" width="2000" height="921">
<section><h2 class="vh">{d['f']}</h2><ul class="fields w">{items}</ul></section></main>
<footer class="co"><div class="w"><div class="g"><h2>{d['c']}</h2><dl>{dl}</dl></div><p class="end">© 2027 DQT Group JSC</p></div></footer></body></html>
'''
    f=R/('index.html' if k=='vi' else 'en/index.html'); f.write_text(h,encoding='utf-8')
(R/'404.html').write_text('<!DOCTYPE html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Không tìm thấy trang | DQT Group</title><body style="font:17px/1.6 system-ui,sans-serif;background:#eceae3;color:#241512;padding:12vh 24px;max-width:640px;margin:auto"><h1>Không tìm thấy trang này</h1><p>Page not found.</p><p><a style="color:#a62a20" href="/">Về trang chủ DQT Group</a> · <a style="color:#a62a20" href="https://care.dqtgroup.vn/vi/">Dịch vụ sức khỏe</a></p></body></html>\n',encoding='utf-8')
(R/'_redirects').write_text('/tu-kiem-tra https://care.dqtgroup.vn/tu-kiem-tra 301\n/tu-kiem-tra/ https://care.dqtgroup.vn/tu-kiem-tra 301\n')
(R/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {B}/sitemap.xml\n')
sm=lambda us:'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{u}</loc></url>\n' for u in us)+'</urlset>\n'
(R/'sitemap.xml').write_text(sm([B+'/',B+'/en/']))
C=R.parent/'care';H='https://care.dqtgroup.vn'
(C/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {H}/sitemap.xml\n')
(C/'sitemap.xml').write_text(sm([H+p for p in ('/','/vi/','/ko/','/ja/','/tu-kiem-tra')]))

import pathlib
C=pathlib.Path(__file__).parent/'care';S=pathlib.Path('/mnt/project-files/sr03/care')
H='<link rel="alternate" hreflang="vi" href="https://care.dqtgroup.vn/vi/">\n'
for p,old,new in (('index.html','Hanoi office:','Contact address in Hanoi:'),('ko/index.html','하노이 사무소:','하노이 연락 주소:'),('ja/index.html','ハノイ事務所：','ハノイ連絡先住所：')):
    t=(S/p).read_text(encoding='utf-8')
    for a,b in ((old,new),('<link rel="alternate" hreflang="ko"',H+'<link rel="alternate" hreflang="ko"'),('<div class="lang">','<div class="lang"><a href="/vi/">VI</a>')):
        assert t.count(a)==1,(p,a); t=t.replace(a,b)
    (C/p).write_text(t,encoding='utf-8')
t=(C/'index.html').read_text(encoding='utf-8')
head,rest=t.split('<header>',1); foot='<footer>'+rest.split('<footer>',1)[1]
def sub(s,prs):
    for a,b in prs:
        assert a in s,a; s=s.replace(a,b)
    return s
import re
T='Xét nghiệm tại nhà và chăm sóc sức khỏe riêng tư | DQT Group'
D='Đặt lịch lấy mẫu xét nghiệm tại nhà, tầm soát, kiểm tra dinh dưỡng, sức khỏe tâm lý và chăm sóc sức khỏe cá nhân hóa tại Hà Nội và TP.HCM qua đơn vị y tế đối tác.'
head=re.sub(r'<title>.*?</title>',f'<title>{T}</title>',head)
head=re.sub(r'(<meta name="description" content=").*?"',lambda m:m[1]+D+'"',head)
head=re.sub(r'(og:title" content=").*?"',lambda m:m[1]+'DQT Group: chăm sóc sức khỏe"',head)
head=re.sub(r'(og:description" content=").*?"',lambda m:m[1]+D+'"',head)
head=sub(head,[('<html lang="en">','<html lang="vi">'),('rel="canonical" href="https://care.dqtgroup.vn/"','rel="canonical" href="https://care.dqtgroup.vn/vi/"'),('<h'+'ead>','<head>')])
svc=['Xét nghiệm bệnh lây truyền qua đường tình dục','Kiểm tra sức khỏe tổng quát','Kiểm tra dinh dưỡng tại nhà','Khám vi chất cho trẻ em','Tầm soát ung thư tại nhà (trên 40 tuổi)','Tầm soát ung thư tại nhà (dưới 40 tuổi)','Sức khỏe tâm lý','Dịch vụ Y tế cá nhân hóa (VVIP)']
Q='Báo giá theo yêu cầu'
def card(img,h,price,lis,s):
    pic=f'<a class="pic" href="/img/{img}.webp"><img src="/img/{img}.webp" alt="Ảnh giới thiệu: {h}" loading="lazy" width="900" height="900"></a>' if img else ''
    ul='<ul>'+''.join(f'<li>{x}</li>' for x in lis)+'</ul>' if lis else ''
    return f'<div class="card svc">{pic}<h3>{h}</h3><div class="price">{price}</div>{ul}<a class="btn ghost" href="#book" data-svc="{s}">Đặt lịch</a></div>\n'
cards=(card('xet-nghiem-sti','Xét nghiệm bệnh lây truyền qua đường tình dục','1.256.000 ₫',['HIV, viêm gan B, giang mai','Real-time PCR 4 tác nhân','Kết quả trong 24–48 giờ'],svc[0])
 +card('ung-thu-tren-40','Tầm soát ung thư từ 40 tuổi',Q,[],svc[4])
 +card('ung-thu-duoi-40','Tầm soát ung thư dưới 40 tuổi',Q,[],svc[5])
 +card('dinh-duong','Kiểm tra dinh dưỡng tại nhà',Q,[],svc[2])
 +card('vi-chat-tre-em','Khám vi chất cho trẻ em',Q,[],svc[3])
 +card('suc-khoe-tinh-than','Khám và điều trị sức khỏe tinh thần',Q,[],svc[6])
 +card('sang-loc-tam-ly','Đánh giá và sàng lọc sức khỏe tâm lý',Q,[],svc[6])
 +card('tam-ly-thanh-thieu-nien','Đánh giá sức khỏe tâm lý thanh thiếu niên',Q,[],svc[6])
 +card('','Kiểm tra sức khỏe tổng quát','818.000 ₫',['Gan, thận, đường huyết và HbA1c','Mỡ máu, axit uric','Thêm H. pylori: 526.000 ₫','Lấy mẫu tại nhà','Kết quả do đơn vị y tế đối tác phát hành'],svc[1]))
opts=''.join(f'<option>{x}</option>' for x in svc)
body=f'''<header><div class="wrap">
<a class="logo" href="#top">DQT HEALTH CONCIERGE</a>
<nav><a href="#dich-vu">Dịch vụ</a><a href="#the">Thẻ The V-Standard</a><a href="#bespoke">Cá nhân hóa</a><a href="/tu-kiem-tra?lang=vi">Tự kiểm tra</a><a class="cta" href="#book">Đặt lịch</a></nav><div class="lang"><a class="on" href="/vi/">VI</a><a href="/">EN</a><a href="/ko/">한국어</a><a href="/ja/">日本語</a></div>
</div></header>
<main id="top">
<div class="hero"><div class="wrap">
<div class="eyebrow">Hà Nội · TP.HCM</div>
<h1>Đặt lịch y tế kín đáo, lấy mẫu ngay tại nhà.</h1>
<p>DQT Group nhận yêu cầu và đặt lịch với đơn vị y tế đối tác. Đối tác lấy mẫu, xét nghiệm và trả kết quả. Giá xét nghiệm đúng bằng giá niêm yết của đối tác.</p>
<div class="btns"><a class="btn gold" href="#book">Đặt lịch</a><a class="btn ghost" href="/tu-kiem-tra?lang=vi">Tôi nên xét nghiệm gì?</a></div>
</div></div>
<section id="dich-vu"><div class="wrap">
<h2>Dịch vụ đặt lịch</h2>
<p class="lead">Chưa rõ nên chọn gói nào, Quý khách trả lời 6 câu trong trang <a href="/tu-kiem-tra?lang=vi">tự kiểm tra</a>, hoặc nhắn Zalo để được hướng dẫn đặt lịch.</p>
<div class="grid">{cards}</div>
</div></section>
<section id="the"><div class="wrap">
<h2>Thẻ The V-Standard</h2>
<p class="lead">Ba hạng thẻ Prime, Love và Travel Love, có bản điện tử và bản vật lý. Thông tin thẻ và đăng ký nằm ở trang riêng của The V-Standard.</p>
<a class="btn gold" href="https://thevstandard.dqtgroup.vn/">Xem thẻ The V-Standard</a>
</div></section>
<section id="bespoke"><div class="wrap">
<div class="card feature two">
<a class="pic" href="/img/y-te-ca-nhan-hoa.webp"><img src="/img/y-te-ca-nhan-hoa.webp" alt="Ảnh giới thiệu: Y tế cá nhân hóa" loading="lazy" width="900" height="900"></a>
<div><h3 style="font-size:32px">Y tế cá nhân hóa</h3>
<p style="color:#cfd5e6;margin:10px 0 6px">Lộ trình chăm sóc sức khỏe thiết kế theo yêu cầu của từng cá nhân hoặc gia đình, do một chuyên viên của DQT Group điều phối với các đơn vị y tế đối tác.</p>
<div class="price">Phí dịch vụ báo riêng <small>chi phí y tế theo giá niêm yết của đối tác</small></div>
<a class="btn gold" href="#book" data-svc="{svc[7]}">Trao đổi với chuyên viên</a>
</div></div></div></section>
<section id="faq"><div class="wrap" style="max-width:820px">
<h2>Câu hỏi thường gặp</h2>
<details><summary>Ai thực hiện xét nghiệm?</summary><p>Đơn vị y tế đối tác được cấp phép lấy mẫu, xét nghiệm và tư vấn chuyên môn. DQT Group chỉ nhận yêu cầu và đặt lịch, không phải cơ sở khám chữa bệnh.</p></details>
<details><summary>Ai xem được kết quả của tôi?</summary><p>Kết quả chỉ gửi cho Quý khách. Thông tin về HIV được pháp luật bảo vệ và không được chia sẻ khi chưa có sự đồng ý của Quý khách.</p></details>
<details><summary>Thanh toán thế nào?</summary><p>Thanh toán sau khi lấy mẫu, bằng chuyển khoản hoặc tiền mặt. Dịch vụ cá nhân hóa và thẻ được báo giá riêng.</p></details>
</div></section>
<section id="book"><div class="wrap two">
<div><h2>Đặt lịch</h2>
<p class="lead">Chuyên viên sẽ liên hệ lại qua Zalo, điện thoại hoặc email. Cần trao đổi ngay, Quý khách <a href="https://zalo.me/637301281860226839" rel="noopener">nhắn Zalo DQT Group</a> hoặc gọi <a href="tel:+84389081091">0389 081 091</a>.</p>
<p class="note">Thông tin chỉ dùng để sắp xếp lịch hẹn. Vui lòng không ghi thông tin bệnh án vào biểu mẫu này.</p></div>
<form id="f">
<div class="row2"><div><label for="n">Họ và tên</label><input id="n" name="name" required autocomplete="name"></div>
<div><label for="p">Số điện thoại / Zalo</label><input id="p" name="phone" type="tel" required autocomplete="tel"></div></div>
<div><label for="e">Email</label><input id="e" name="email" type="email" autocomplete="email"></div>
<div class="row2"><div><label for="s">Dịch vụ</label><select id="s" name="goi_dich_vu">{opts}</select></div>
<div><label for="k">Khu vực</label><select id="k" name="khu_vuc"><option>Hà Nội</option><option>TP.HCM</option><option>Khác</option></select></div></div>
<div><label for="g">Thời gian thuận tiện và ghi chú</label><textarea id="g" name="ghi_chu"></textarea></div>
<label class="check"><input type="checkbox" id="a" required> Tôi từ đủ 18 tuổi và đồng ý để DQT Group liên hệ về lịch hẹn này.</label>
<button class="btn gold" type="submit">Gửi yêu cầu</button>
<div class="ok" id="ok">Cảm ơn Quý khách. Yêu cầu đã được gửi, chuyên viên sẽ liên hệ lại.</div>
</form></div></section>
</main>

'''
foot=sub(foot,[('Tax code','Mã số thuế'),('Contact address in Hanoi: Park 12, Vinhomes Times City, Vinh Tuy Ward, Hanoi','Địa chỉ liên lạc tại Hà Nội: Park 12, Vinhomes Times City, Phường Vĩnh Tuy, Hà Nội'),('DQT Group coordinates services; testing is performed by licensed partner laboratories.','DQT Group điều phối dịch vụ; xét nghiệm do đơn vị y tế đối tác được cấp phép thực hiện.'),('+84 389 081 091 ·','0389 081 091 ·'),('<div>© 2026 DQT Group JSC</div>','<div>© 2026 DQT Group JSC · <a href="https://www.dqtgroup.vn/">Trang công ty</a></div>'),('href="https://wa.me/84389081091" rel="noopener">WhatsApp</a>','href="https://zalo.me/637301281860226839" rel="noopener">Zalo</a>'),('[EN care','[VI care'),('Sending…','Đang gửi…'),('Send private request','Gửi yêu cầu'),('Network error. Please message us on WhatsApp.','Lỗi kết nối. Quý khách vui lòng nhắn Zalo DQT Group.'),("var svc=f.goi_dich_vu.value,isCard=svc==='Travel Love card';","var svc=f.goi_dich_vu.value,isCard=false;")])
(C/'vi').mkdir(exist_ok=True);(C/'vi/index.html').write_text(head+body+foot,encoding='utf-8')

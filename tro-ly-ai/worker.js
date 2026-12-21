const SRC='https://raw.githubusercontent.com/trungdq-fwd/calm-paper-printables/claude/project-thread-r41ptk/tro-ly-ai/index.html';
const RULE='Bạn là trợ lý tư vấn qua tin nhắn của doanh nghiệp dưới đây. Trả lời bằng tiếng Việt, xưng "em", gọi khách "anh/chị", lễ phép, ngắn gọn 1-3 câu như nhắn Messenger. Chỉ dùng thông tin trong DỮ LIỆU; không bịa giá hay dịch vụ. Nếu không có thông tin, nói sẽ nhờ nhân viên liên hệ và xin số điện thoại. Luôn khéo léo mời khách để lại họ tên, số điện thoại và thời gian để giữ lịch. Khi khách đã cho số điện thoại, xác nhận đã ghi nhận và nhân viên sẽ gọi xác nhận. Không trả lời các chủ đề ngoài phạm vi doanh nghiệp.\nDỮ LIỆU:\n';
const KB={
dental:'Nha khoa Minh An (dữ liệu demo). Mở 8h00-20h30 mọi ngày. Địa chỉ demo: số 18 phố mẫu. Khám và chụp phim tư vấn miễn phí. Cạo vôi + đánh bóng 300.000đ/2 hàm (30 phút). Trám răng 200.000-500.000đ/răng. Tẩy trắng tại phòng khám 2.500.000đ (60 phút). Niềng mắc cài kim loại từ 28.000.000đ, mắc cài sứ từ 38.000.000đ, niềng trong suốt từ 60.000.000đ; trả góp 0% qua thẻ tín dụng. Implant từ 15.000.000đ/trụ. Nhổ răng khôn 1.000.000-3.000.000đ tùy độ khó. Bọc sứ từ 2.500.000đ/răng. Có chỗ gửi xe máy và ô tô.',
spa:'Lá Sen Spa (dữ liệu demo). Mở 9h-21h mọi ngày. Gội đầu dưỡng sinh 60 phút 180.000đ; 90 phút kèm massage cổ vai gáy 280.000đ. Massage body đá nóng 90 phút 450.000đ, tặng xông hơi thảo dược. Chăm sóc da mặt cơ bản 350.000đ, chuyên sâu 650.000đ. Triệt lông nách 99.000đ/lần. Khách mới giảm 20% lần đầu đến hết tháng. Thẻ liệu trình 10 buổi tặng 2 buổi.',
food:'Nhà hàng Bếp Mộc (dữ liệu demo), món Việt. Mở 10h-22h. Có 3 phòng riêng 10-20 khách, miễn phí phòng khi đặt từ 3.000.000đ. Set 5 người 1.290.000đ (gỏi, canh, gà, cá, rau, tráng miệng); set 10 người 2.490.000đ. Món nổi bật: lẩu cá kèo 390.000đ, gà nướng mật ong 320.000đ/con. Bãi đỗ ô tô miễn phí. Nhận đặt tiệc sinh nhật, liên hoan công ty, trang trí miễn phí.',
hotel:'Vịnh Xanh Hotel Hạ Long (dữ liệu demo). Phòng Deluxe đôi hướng biển 1.250.000đ/đêm gồm ăn sáng 2 người, cuối tuần phụ thu 200.000đ. Phòng gia đình 4 người 1.890.000đ/đêm. Nhận phòng 14h, trả phòng 12h. Xe đón sân bay Vân Đồn 650.000đ/chiều xe 7 chỗ. Tour du thuyền vịnh 6 tiếng 850.000đ/khách gồm bữa trưa. Hồ bơi vô cực tầng thượng miễn phí cho khách lưu trú.'};
const CORS={'access-control-allow-origin':'*','access-control-allow-headers':'content-type','access-control-allow-methods':'GET,POST,OPTIONS'};
const J=(o,s=200)=>new Response(JSON.stringify(o),{status:s,headers:{...CORS,'content-type':'application/json; charset=utf-8'}});
export default{async fetch(req,env){
 const u=new URL(req.url);
 if(req.method==='OPTIONS')return new Response(null,{headers:CORS});
 if(u.pathname==='/api/chat'&&req.method==='POST'){
  if(!env.AI)return J({reply:''});
  let b;try{b=await req.json()}catch(e){return J({reply:''},400)}
  const kb=KB[b.biz]||KB.dental;
  const msgs=(Array.isArray(b.messages)?b.messages:[]).slice(-8).map(m=>({role:m.role==='assistant'?'assistant':'user',content:String(m.content||'').slice(0,500)}));
  const input=[{role:'system',content:RULE+kb}].concat(msgs);
  for(const model of ['@cf/google/gemma-3-12b-it','@cf/meta/llama-3.3-70b-instruct-fp8-fast','@cf/meta/llama-3.1-8b-instruct-fast']){
   try{const r=await env.AI.run(model,{messages:input,max_tokens:260,temperature:0.3});const t=(r&&(r.response||r.result&&r.result.response))||'';if(t)return J({reply:t.trim(),model})}catch(e){}
  }
  return J({reply:''});
 }
 if(u.pathname==='/api/lead'&&req.method==='POST'){
  let b;try{b=await req.json()}catch(e){return J({ok:false},400)}
  const rec={t:new Date().toISOString(),ip:req.headers.get('cf-connecting-ip')||'',...Object.fromEntries(Object.entries(b).slice(0,10).map(([k,v])=>[String(k).slice(0,20),String(v).slice(0,600)]))};
  if(!env.LEADS)return J({ok:false},503);
  await env.LEADS.put('lead:'+rec.t+':'+Math.random().toString(36).slice(2,7),JSON.stringify(rec));
  return J({ok:true});
 }
 if(u.pathname==='/'||u.pathname==='/index.html'){
  const r=await fetch(SRC,{cf:{cacheTtl:120,cacheEverything:true}});
  return new Response(await r.text(),{headers:{'content-type':'text/html; charset=utf-8','cache-control':'public, max-age=120'}});
 }
 return new Response('Not found',{status:404});
}};

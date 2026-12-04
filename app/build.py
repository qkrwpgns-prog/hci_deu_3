# design/prototype.html 에서 "처음 설치한 앱" 버전(app/index.html)을 만든다.
# 프로토타입을 고친 뒤 다시 실행: python3 app/build.py
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(ROOT, 'design/prototype.html'), encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit('바꿀 곳을 못 찾음 (%d/%d): %s' % (n, count, old[:90]))
    s = s.replace(old, new)

# ── 페이지: 안내판 없이 휴대폰 화면 하나, 파일 고르기 입력 ──
rep('<title>어디까지 했어? 프로토타입</title>', '<title>어디까지 했어?</title>')
rep('<aside class="guide" id="guide" aria-label="시나리오 안내"></aside>',
    '<input type="file" id="filepick" hidden>')
rep('body{min-height:100vh;display:flex;flex-wrap:wrap;gap:32px;justify-content:center;align-items:flex-start;padding:32px 16px}',
    'body{min-height:100vh;display:flex;flex-wrap:wrap;gap:32px;justify-content:center;align-items:center;padding:32px 16px}')

# ── 날짜: 실제 오늘 기준. 예시 팀 날짜는 오늘에 맞춰 옮김 ──
rep('var TODAY = new Date(2026, 10, 15);',
    'var NOW = new Date(), TODAY = new Date(NOW.getFullYear(), NOW.getMonth(), NOW.getDate());\nvar BASE = new Date(2026, 10, 15);')
rep('function D(m, d){ return new Date(2026, m-1, d); }',
    'function D(m, d){ return addDays(TODAY, Math.round((new Date(2026, m-1, d) - BASE)/86400000)); }')

# ── 예시 팀(받은 링크로 들어가는 팀): 이수아 자리를 비우고 날짜 문구를 계산 ──
rep("{k:'help', text:'이수아님이 ‘자료조사’에서 도움을 요청했어요. “가격 자료 출처를 어디까지 넣을지 모르겠어요”', when:'어제 22:40'},\n", '')
rep("text:'정예린님의 ‘자료조사’ 기한(11/12)이 지났어요. 아직 결과물도 연장도 없어요.', when:'11/13 09:00'",
    "text:'정예린님의 ‘자료조사’ 기한(' + md(D(11,12)) + ')이 지났어요. 아직 결과물도 연장도 없어요.', when:md(D(11,13)) + ' 09:00'")
rep("by:'김민수', at:'11/15 21:40'", "by:'김민수', at:'어제 21:40'")
rep("cap:[{k:'ext', text:'윤지민님이 ‘설계’ 칸을 3일 연장했어요. 새 기한은 11/16이에요.'", "cap:[{k:'ext', text:'윤지민님이 ‘설계’ 칸을 3일 연장했어요. 새 기한은 ' + md(D(11,16)) + '이에요.'")
rep("  mkt.openParts = [];", "  mkt.openParts = ['4P 분석'];")

# ── 상태: 저장된 기록에서 시작, 없으면 처음 설치한 상태 ──
rep("var S = null;\nfunction reset(scen){", r"""var S = null;
var STORE = 'eodi-app-v1';
function dateRevive(k, v){ return (typeof v === 'string' && /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}/.test(v)) ? new Date(v) : v; }
function save(){ try { localStorage.setItem(STORE, JSON.stringify({me:S.me, teams:S.teams, teamAlerts:S.teamAlerts, mine:S.mine, onboarded:S.onboarded, day:iso(TODAY)})); } catch(e){} }
function load(){ try { var raw = localStorage.getItem(STORE); return raw ? JSON.parse(raw, dateRevive) : null; } catch(e){ return null; } }
function fresh(){ S = {scen:null, me:'', teams:[], teamAlerts:{}, mine:{}, onboarded:false, stack:[], step:0, flags:{}}; }
function callName(n){ return n && n.length === 3 ? n.slice(1) : (n || ''); }
var JOIN_POOL = ['박서준','최하은','윤지민','강예준','오유나'];
function appJoin(name){
  var d = seed(), mkt = d.teams[0];
  mkt.members = mkt.members.filter(function(m){ return m.name !== '이수아'; });
  mkt.members.forEach(function(m){ m.cells.forEach(function(c){ if (c.checks) c.checks = c.checks.filter(function(n){ return n !== '이수아'; }); }); });
  mkt.final.checks = [];
  mkt.members.push({name:name, part:'', roleNote:'', cells:mkt.stages.map(function(st){ return st.due < TODAY ? {s:'pre'} : {s:'todo'}; })});
  S.teams.push(mkt);
  S.teamAlerts.mkt = d.teamAlerts.mkt.filter(function(a){ return !a.hidden; });
  var nx = mkt.stages[1].due;
  S.mine.mkt = [{k:'me', text:'내일(' + mdw(nx) + ')이 ‘' + mkt.stages[1].label + '’ 기한이에요.', sub:'올렸거나 늦어질 것 같으면 지금 알려 주세요. 놓치면 기한 6시간 전에 한 번 더 알려 드려요.', when:'오늘 09:00', stage:1}];
  return mkt;
}
function simulateJoins(tid){
  var t = team(tid); if (!t || t.simJoin) return; t.simJoin = true;
  var need = t.size - t.members.length, used = t.members.map(function(m){ return m.name; });
  var names = JOIN_POOL.filter(function(n){ return used.indexOf(n) < 0; }).slice(0, need);
  names.forEach(function(n, k){ setTimeout(function(){
    var tt = team(tid); if (!tt || tt.members.length >= tt.size) return;
    var part = (tt.openParts || []).shift() || '';
    tt.members.push({name:n, part:part, roleNote:'', cells:tt.stages.map(function(){ return {s:'todo'}; })});
    save(); if (S.cur && S.cur.name !== 'stages' && S.cur.name !== 'upload') render(); toast(n + '님이 팀에 들어왔어요');
  }, 5000 + k * 6000); });
}
function reset(scen){""")

# ── 홈: 이름이 없을 때, 내 정보 버튼 ──
rep("  var ts = S.flags.emptyHome ? [] : S.flags.firstRun ? myTeams().filter(function(t){ return t.id.indexOf('new') === 0; }) : myTeams();",
    "  var ts = myTeams();")
rep("<h1 style=\"font-size:16px\">어디까지 했어?</h1></div>' + av(S.me, PERSONA_COL[S.me]) + '</header>';",
    "<h1 style=\"font-size:16px\">어디까지 했어?</h1></div><button class=\"iconbtn\" data-a=\"me\" aria-label=\"내 정보\">' + (S.me ? av(S.me, '#EEEEEE') : '<span class=\"av\" aria-hidden=\"true\">?</span>') + '</button></header>';")
rep("<h1><b>' + esc(S.me.slice(1)) + '님,</b><br>'", "<h1><b>' + (S.me ? esc(callName(S.me)) + '님,' : '안녕하세요,') + '</b><br>'")
rep("팀원에게 받은 링크가 있으면 새로 만들지 말고 그 링크로 들어가세요.</p><button class=\"btn primary\" style=\"margin-top:20px;width:100%\" data-a=\"create\">새 팀 만들기</button></div>';",
    "팀원에게 받은 링크가 있으면 새로 만들지 말고 그 링크로 들어가세요.</p><button class=\"btn primary\" style=\"margin-top:20px;width:100%\" data-a=\"create\">새 팀 만들기</button><button class=\"btn\" style=\"margin-top:10px;width:100%\" data-a=\"tojoin\">받은 링크로 들어가기</button></div>';")

# ── 내 정보 화면 ──
rep("V.onboard = function(p){", r"""V.me = function(){
  var h = top('내 정보');
  h += '<div class="scroll"><div class="sheet"><div class="pad"><span class="label">팀에서 부르는 이름</span><p style="margin:0;font-size:18px;font-weight:700">' + (S.me ? esc(S.me) : '아직 없어요') + '</p><p class="hint">팀을 만들거나 링크로 들어갈 때 정해요.</p></div></div>';
  h += '<div class="sheet"><button class="line" data-a="replayonb"><div class="grow"><div class="t">앱 소개 다시 보기</div></div>' + IC.chev + '</button></div>';
  h += '<div class="sheet"><div class="pad"><span class="label">처음부터 다시</span><p class="hint" style="margin:0 0 12px">이 기기에 저장된 팀과 기록을 모두 지우고 앱을 처음 설치한 상태로 돌아가요.</p>' + (S.flags.wipeAsk ? '<p style="margin:0 0 10px;font-weight:600">정말 모두 지울까요? 되돌릴 수 없어요.</p><div class="grid2"><button class="btn" data-a="wipeno">취소</button><button class="btn primary" data-a="wipeyes">모두 지우기</button></div>' : '<button class="btn" style="width:100%" data-a="wipeask">모든 기록 지우기</button>') + '</div></div></div>';
  return h;
};
V.onboard = function(p){""")

# ── 팀 만들기: 처음이면 내 이름도 받기, 예시 값 비우기 ──
rep("var f = S.flags.create || (S.flags.create = {name:'광고기획론 캠페인 PT', due:'2026-12-04', type:'발표'});",
    "var f = S.flags.create || (S.flags.create = {name:'', due:iso(addDays(TODAY, 19)), type:'발표', me:''});")
rep("<label class=\"label\" for=\"c-name\">과제 이름</label><input class=\"field\" id=\"c-name\" value=\"' + esc(f.name) + '\">",
    "' + (S.me ? '' : '<label class=\"label\" for=\"c-me\">팀에서 부를 내 이름</label><input class=\"field\" id=\"c-me\" placeholder=\"예: 김민수\" value=\"' + esc(f.me) + '\"><p class=\"err\" id=\"c-me-err\" hidden>내 이름을 적어 주세요.</p><div style=\"height:18px\"></div>') + '<label class=\"label\" for=\"c-name\">과제 이름</label><input class=\"field\" id=\"c-name\" placeholder=\"예: 광고기획론 캠페인 PT\" value=\"' + esc(f.name) + '\">")
rep("case 'ctype': S.flags.create.type = d.v; S.flags.create.name = document.getElementById('c-name').value; S.flags.create.due = document.getElementById('c-due').value; render(); break;",
    "case 'ctype': S.flags.create.type = d.v; S.flags.create.name = document.getElementById('c-name').value; S.flags.create.due = document.getElementById('c-due').value; var cme = document.getElementById('c-me'); if (cme) S.flags.create.me = cme.value; render(); break;")
rep("      var name = document.getElementById('c-name').value.trim(), due = document.getElementById('c-due').value;\n",
    "      var name = document.getElementById('c-name').value.trim(), due = document.getElementById('c-due').value, cmeEl = document.getElementById('c-me');\n      if (cmeEl){ var cmv = cmeEl.value.trim(); if (!cmv){ document.getElementById('c-me-err').hidden = false; cmeEl.focus(); return; } S.me = cmv; }\n")
rep("members:[{name:S.me, part:'기획 총괄',", "members:[{name:S.me, part:'',")

# ── 링크로 들어오기: 빈 이름, 같은 이름 막기 ──
rep('<input class="field" id="j-name" placeholder="예: 이수아" value="\' + (S.scen && S.scen.id===\'H\' ? \'\' : \'이수아\') + \'"><p class="err" id="j-err" hidden>이름을 적어 주세요.</p>',
    '<input class="field" id="j-name" placeholder="예: 이수아" value="\' + esc(S.me) + \'"><p class="err" id="j-err" hidden>이름을 적어 주세요.</p>')
rep("""      if (nm !== '이수아'){ var mk = team('mkt'), mm = mk.members.filter(function(x){ return x.name===nm; })[0], su = mk.members.filter(function(x){ return x.name==='이수아'; })[0];
        if (mm && S.scen && (S.scen.id==='B' || S.scen.id==='H')){ var je = document.getElementById('j-err'); je.textContent = '같은 이름의 팀원이 이미 있어요. 성을 붙이거나 다른 이름으로 적어 주세요.'; je.hidden = false; return; }
        if (mm) S.me = nm;
        else if (S.scen && (S.scen.id==='B' || S.scen.id==='H') && su){ su.name = nm; S.me = nm; }
        else { S.me = nm; mk.members.push({name:nm, part:'', cells:mk.stages.map(function(s){ return s.due < TODAY ? {s:'pre'} : {s:'todo'}; })}); } }""",
    """      if (['김민수','한도윤','정예린'].indexOf(nm) >= 0){ var je = document.getElementById('j-err'); je.textContent = '같은 이름의 팀원이 이미 있어요. 성을 붙이거나 다른 이름으로 적어 주세요.'; je.hidden = false; return; }
      S.me = nm; appJoin(nm);""")
rep("      resetTo([['home'], ['team', {team:'mkt'}]]); toast('들어왔어요! 이 기기에서는 다음부터 바로 열려요.'); break; }",
    "      S.onboarded = true; resetTo([['home'], ['team', {team:'mkt'}]]); toast('들어왔어요! 이 기기에서는 다음부터 바로 열려요.'); break; }")
rep("    case 'tojoin': resetTo([['join']]); break;",
    "    case 'tojoin': S.onboarded = true; if (team('mkt')){ resetTo([['home'], ['team', {team:'mkt'}]]); toast('이미 들어와 있는 팀이에요'); } else if (S.cur.name === 'onboard') resetTo([['join']]); else go('join'); break;\n    case 'me': S.flags.wipeAsk = false; go('me'); break;\n    case 'replayonb': resetTo([['onboard', {i:0}]]); break;\n    case 'wipeask': S.flags.wipeAsk = true; render(); break;\n    case 'wipeno': S.flags.wipeAsk = false; render(); break;\n    case 'wipeyes': try { localStorage.removeItem(STORE); } catch(e){} fresh(); S.cur = {name:'onboard', p:{i:0}}; render(); break;")
rep('<div class="sheet"><div class="pad"><div class="label">먼저 들어온 팀원 3명</div>',
    '<div class="sheet"><div class="pad"><div class="label">먼저 들어온 팀원 3명</div>')

# ── 온보딩 버튼 ──
rep("    case 'onbskip': S.flags.firstRun = true; resetTo([['home']]); break;",
    "    case 'onbskip': S.onboarded = true; resetTo([['home']]); break;")
rep("    case 'onbcreate': S.flags.firstRun = true; S.flags.create = null; resetTo([['home'], ['create']]);",
    "    case 'onbcreate': S.onboarded = true; S.flags.create = null; resetTo([['home'], ['create']]);")

# ── 링크 보내면 팀원이 하나씩 들어옴 ──
rep("      toast('단톡방에 팀 링크를 보냈어요. 시연이라 카톡은 열리지 않아요.');",
    "      toast('단톡방에 팀 링크를 보냈어요. 프로토타입이라 카톡은 열리지 않아요.'); simulateJoins(tid);")

# ── 진짜 파일 고르기 ──
rep("""      var big = (S.scen && S.scen.id==='E') || !!S.flags.bigFile;
      var names = {'이수아':'4P_분석_초안.docx', '한도윤':'발표자료_초안.pptx', '김민수':'시장조사_최종.docx'};
      f.file = big ? '발표자료_최종_영상포함.pptx (82MB)' : (names[S.me] || '결과물.pdf') ; f.big = big;
      if (S.scen && S.scen.id==='B') { if (!f.memo) f.memo = '4P 중 가격·유통까지 썼어요. 촉진은 내일 보강할게요.'; }
      render(); break; }""",
    """      var fp = document.getElementById('filepick'); fp.value = ''; fp.click(); break; }""")
rep("function saveUpload(){", """document.getElementById('filepick').addEventListener('change', function(e){
  var fl = e.target.files && e.target.files[0], f = S.flags.upload; if (!fl || !f) return;
  var mb = fl.size / 1048576; f.big = mb > 50; f.file = fl.name + (f.big ? ' (' + Math.round(mb) + 'MB)' : ''); render();
});
function saveUpload(){""")

# ── 남은 '시연' 문구 ──
rep("data-msg=\"단톡방에 보냈어요. 시연이라 카톡은 열리지 않아요.\"", "data-msg=\"단톡방에 보냈어요. 프로토타입이라 카톡은 열리지 않아요.\"", 2)
rep("toast('팀원별 기록을 표로 정리했어요. 시연이라 파일은 안 만들어요.');", "toast('팀원별 기록을 표로 정리했어요. 프로토타입이라 파일은 안 만들어요.');")
s = s.replace('시연용 미리보기예요. 실서비스에서는 원본 파일이나 링크가 열려요.', '프로토타입이라 파일 내용은 보이지 않아요. 실제 앱에서는 원본 파일이나 링크가 열려요.')

# ── 시연용 버튼·안내판 끄기, 뒤로 가기 ──
rep("function demoBar(items){ if (UT) return '';", "function demoBar(items){ return '';")
rep("h += (UT ? '' : '<div class=\"demo\"><span>다른 모습 보기 (시연용)</span><button data-a=\"toerrlink\">링크가 잘못됐을 때</button></div>') + '</div>';", "h += '</div>';")
rep("function renderGuide(){\n", "function renderGuide(){ return;\n")
rep("  else if (UT && S.cur.name !== 'start') { return; }\n  else { S.cur = {name:'start', p:{}}; render(); }",
    "  else if (S.cur.name !== 'home' && S.cur.name !== 'onboard' && S.cur.name !== 'join') { S.cur = {name:'home', p:{}}; render(); }")

# ── 매 화면마다 저장 ──
rep("  trackStep();\n  if (UT) utTrack();\n  renderGuide();\n}", "  save();\n}")

# ── 시작 ──
rep("reset(null); S.cur = {name:'start', p:{}}; render();\n})();",
    """var saved = load();
fresh();
if (saved){ S.me = saved.me || ''; S.teams = saved.teams || []; S.teamAlerts = saved.teamAlerts || {}; S.mine = saved.mine || {}; S.onboarded = !!saved.onboarded; }
S.cur = S.onboarded ? {name:'home', p:{}} : {name:'onboard', p:{i:0}};
render();
})();""")

open(os.path.join(ROOT, 'app/index.html'), 'w', encoding='utf-8').write(s)
print('만들었어요: app/index.html')

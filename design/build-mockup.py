# design/prototype.html 에서 최종 목업 design/mockup.html 을 만들어요.
# prototype.html 은 건드리지 않아요. prototype.html 을 고친 뒤 다시 돌리면 목업도 새로 만들어져요.
# 사용: python3 design/build-mockup.py
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'design', 'prototype.html'), encoding='utf-8').read()
s = src
missing = []

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        missing.append((n, old[:80]))
        return
    s = s.replace(old, new)

# ── 0. 문서 제목 ──
rep('<title>Baton 프로토타입</title>', '<title>Baton</title>')

# ── 1. 작업용 표시 빼기 ──
# 시나리오 안내판(화면 ID, 화면 이름표, 시나리오 설명, 인터뷰 메모)
rep('<aside class="guide" id="guide" aria-label="시나리오 안내"></aside>\n', '')
rep('function renderGuide(){\n', 'function renderGuide(){\n  if (!document.getElementById(\'guide\')) return;\n')
# "다른 모습 보기 (시연용)" 버튼 줄
rep("function demoBar(items){ if (UT) return '';", "function demoBar(items){ return '';")
rep("""h += (UT ? '' : '<div class="demo"><span>다른 모습 보기 (시연용)</span><button data-a="toerrlink">링크가 잘못됐을 때</button></div>') + '</div>';""",
    """h += '</div>';""")
rep("""h += '<div class="demo"><span>다른 모습 보기 (시연용)</span><button data-a="tojoin">새 링크를 받아 다시 들어가기</button></div></div>';""",
    """h += '</div>';""")
# "시연이라 …" 안내 문구
rep(' 시연이라 카톡은 열리지 않아요.', '', 3)
rep(' 시연이라 파일은 안 만들어요.', '')

# ── 2. 휴대폰 화면 하나만, 첫 화면(00 온보딩)에서 시작 ──
rep("reset(null); S.cur = {name:'start', p:{}}; render();\n})();",
    "reset(null); S.cur = {name:'onboard', p:{i:0}}; render();\n})();")
# 건너뛰기: 이미 쓰고 있는 사람(김민수)의 홈으로. 받은 링크로 들어가기: 처음 들어오는 팀원으로
rep("case 'onbskip': S.flags.firstRun = true; resetTo([['home']]); break;",
    "case 'onbskip': reset(null); resetTo([['home']]); break;")
# 소개에서 새 팀 만들기: 새 팀을 만들어도 기존 팀이 홈에 다 보이게 (12/04 팀 요청). 새 팀은 맨 앞에 붙음
rep("case 'onbcreate': S.flags.firstRun = true; S.flags.create = null;",
    "case 'onbcreate': S.flags.create = null;")
rep("case 'tojoin': resetTo([['join']]); break;",
    "case 'tojoin': reset(SCEN.filter(function(x){ return x.id === 'H'; })[0]); resetTo([['join']]); break;")

MOCK_CSS = '''
/* ───────── 최종 목업: 휴대폰 화면 하나만 꽉 차게 ───────── */
html,body{background:var(--bg-grad);min-height:100%}
body{display:block;padding:0;margin:0}
.phone{width:100%;max-width:430px;height:100vh;height:100dvh;margin:0 auto;border-radius:0;box-shadow:0 0 48px rgba(23,43,77,.14)}
@media (max-width:460px){.phone{max-width:none;box-shadow:none}}
.doc h3{margin:0 0 6px;font-size:18px;font-weight:800;line-height:1.4}
.doc .meta{margin:0 0 18px;font-size:12px;color:var(--text-2)}
.doc h4{margin:18px 0 6px;font-size:15px;font-weight:700}
.doc p{margin:0 0 8px;font-size:14px;line-height:1.65}
.doc ul{margin:0 0 8px;padding-left:18px}
.doc li{font-size:14px;line-height:1.65;margin:2px 0}
.doc table{width:100%;border-collapse:collapse;margin:6px 0 10px;font-size:13px}
.doc th,.doc td{border-bottom:1px solid #EBEDF3;padding:7px 4px;text-align:left;vertical-align:top}
.doc th{font-weight:700;color:var(--text-2);font-size:12px}
.doc mark{background:#FFF3B0;padding:0 2px}
'''
rep('</style>', MOCK_CSS + '</style>')

# ── 3. 자리만 잡아 둔 문서 미리보기를 실제 내용으로 ──
DOCS_JS = r'''
/* ───────── 문서 미리보기 내용 (목업용) ─────────
   마케팅원론 팀 주제: 캠퍼스 텀블러 리필 구독 서비스 '리필로' 기획서 */
var DOCS = {
  'mkt|김민수|0': {h:'리필로 시장조사 자료모음', meta:'시트 3개 · 경쟁 서비스, 가격, 교내 설문', b:[
    '# 경쟁 서비스 3곳',
    'T|서비스|가격|채널|특징',
    'T|교내 카페 A|아메리카노 2,500원|매장|텀블러 할인 300원',
    'T|프랜차이즈 B 구독|월 29,900원|앱|하루 1잔, 주말 제외',
    'T|편의점 C 커피|1,500원|매장·앱|24시간, 캠퍼스 안 2곳',
    '# 교내 설문 (응답 126명)',
    '- 하루 커피 1잔 이상: 71%',
    '- 텀블러를 갖고 있지만 잘 안 씀: 58%',
    '- 월 2만 원대 구독이면 써 볼 의향: 44%',
    '출처와 원자료는 두 번째 시트에 정리했어요.']},
  'mkt|김민수|1': {h:'리필로 기획서 초안 — 1. 시장 분석', meta:'2장까지 · 4P와 이어지는 부분 표시', b:[
    '# 1.1 왜 지금인가',
    '캠퍼스 일회용 컵 사용을 줄이려는 학교 정책과, 매일 커피를 사 마시는 학생들의 지출 부담이 겹치는 시점이다.',
    '# 1.2 목표 고객',
    '- 하루 1잔 이상 마시는 재학생, 특히 오전 수업이 많은 1~2학년',
    '- 텀블러가 있지만 세척·휴대가 번거로워 안 쓰는 사람',
    '# 1.3 경쟁 구도',
    '가격은 편의점 커피가 가장 싸지만, 정기 이용 혜택은 프랜차이즈 구독만 있다. 리필로는 그 사이, 월 19,900원 교내 리필로 자리 잡는다.',
    '<mark>→ 가격 근거는 4P 분석(이수아) 2.2와 이어서 씀</mark>']},
  'mkt|이수아|0': {h:'리필로 4P 자료모음', meta:'PDF 4쪽 · 출처 표는 2쪽', b:[
    '# Product',
    '- 교내 3곳에서 텀블러를 맡기고 세척된 텀블러로 바로 리필',
    '# Price',
    'T|안|월 가격|하루 기준',
    'T|기본|19,900원|약 950원',
    'T|무제한|29,900원|하루 2잔까지',
    '# Place',
    '- 중앙도서관, 학생회관, 공학관 1층 카페와 제휴',
    '# Promotion',
    '- 개강 첫 2주 무료 체험, 학과 단톡방 추천 코드']},
  'mkt|한도윤|0': {h:'발표 참고 슬라이드 모음', meta:'구글 프레젠테이션 링크 · 7장', b:[
    '- 표지와 목차 구성 예시 2개',
    '- 설문 결과를 큰 숫자 하나로 보여 주는 장',
    '- 4P를 한 장에 2×2로 정리한 장',
    '- 마지막 장: 기대 효과 숫자 3개 (컵 절감, 학생 절약액, 제휴 카페 매출)',
    '발표는 10분, 슬라이드는 12장 안쪽으로 맞출 예정이에요.']},
  'cap|김민수|0': {h:'스터디룸 예약 시스템 설계서 v1', meta:'PDF 9쪽 · ERD 포함', b:[
    '# 1. 기능 범위',
    '- 학생증 로그인, 스터디룸 검색·예약, 노쇼 자동 취소',
    '# 2. 데이터 구조',
    'T|테이블|주요 항목',
    'T|users|학번, 이름, 노쇼 횟수',
    'T|rooms|건물, 층, 인원, 사용 가능 시간',
    'T|reservations|방, 사용자, 시작·끝 시간, 상태',
    '# 3. API',
    '- GET /rooms?date= · POST /reservations · PATCH /reservations/{id}/checkin']},
  'cap|박서준|0': {h:'스터디룸 예약 앱 화면설계', meta:'피그마 링크 · 화면 14개', b:[
    '- 홈: 지금 빈 방 목록, 내 예약 카드',
    '- 예약: 날짜 → 시간 → 인원 → 확인 4단계',
    '- 입실 확인: 방 문의 QR을 찍으면 체크인',
    '- 마이: 예약 기록, 노쇼 경고']},
  'cap|최하은|0': {h:'테스트용 데이터 준비', meta:'메모', b:[
    '- 스터디룸 24개, 예약 데이터 200건 (11월 한 달 분량)',
    '- 노쇼·연장·취소가 섞이도록 비율을 맞췄어요 (노쇼 8%)']}
};
var FINAL_DOCS = {
  mkt: {h:'리필로: 캠퍼스 텀블러 리필 구독 서비스 기획서', meta:'최종본 v1 · 11/15 21:40 김민수 취합', b:[
    '# 1. 시장 분석',
    '교내 설문(126명) 기준, 하루 1잔 이상 마시는 학생이 71%이고 그중 절반 이상이 텀블러를 갖고도 쓰지 않는다.',
    '# 2. 4P 전략',
    '<mark>이수아님 4P 분석 초안이 들어올 자리예요.</mark>',
    '# 3. SWOT',
    '<mark>정예린님 SWOT 분석이 들어올 자리예요.</mark>',
    '# 4. 실행 계획',
    '- 1단계 (3월): 중앙도서관 카페 1곳 시범 운영, 체험 300명',
    '- 2단계 (4월): 학생회관·공학관 추가, 유료 전환 목표 30%',
    '# 5. 기대 효과',
    '- 학기당 일회용 컵 약 4만 개 절감',
    '- 학생 1인당 월 커피 지출 약 2만 원 절약']}
};
function docHTML(D){
  var h = '<h3>' + esc(D.h) + '</h3>' + (D.meta ? '<p class="meta">' + esc(D.meta) + '</p>' : ''), list = false, table = false;
  D.b.forEach(function(line){
    var isLi = line.indexOf('- ') === 0, isT = line.indexOf('T|') === 0;
    if (list && !isLi){ h += '</ul>'; list = false; }
    if (table && !isT){ h += '</table>'; table = false; }
    if (line.indexOf('# ') === 0) h += '<h4>' + esc(line.slice(2)) + '</h4>';
    else if (isLi){ if (!list){ h += '<ul>'; list = true; } h += '<li>' + esc(line.slice(2)) + '</li>'; }
    else if (isT){ var c = line.slice(2).split('|'); if (!table){ h += '<table><tr>' + c.map(function(x){ return '<th>' + esc(x) + '</th>'; }).join('') + '</tr>'; table = true; } else h += '<tr>' + c.map(function(x){ return '<td>' + esc(x) + '</td>'; }).join('') + '</tr>'; }
    else if (line.indexOf('<mark>') === 0) h += '<p>' + line + '</p>';
    else h += '<p>' + esc(line) + '</p>';
  });
  if (list) h += '</ul>'; if (table) h += '</table>';
  return h;
}
function cellDoc(t, m, i){
  var c = m.cells[i], D = DOCS[t.id + '|' + m.name + '|' + i];
  if (D) return docHTML(D);
  var b = []; if (c.memo) b.push(c.memo); if (c.link) b.push('- ' + c.link); if (c.file) b.push('- 파일: ' + c.file);
  return docHTML({h:m.part + ' ' + t.stages[i].label, meta:esc(m.name) + ' · ' + (c.at ? md(c.at) : ''), b:b.length ? b : ['올린 내용이 여기에 보여요.']});
}
function finalDoc(t){
  var D = FINAL_DOCS[t.id];
  return D ? docHTML(D) : docHTML({h:t.name + ' 최종본', meta:t.final.by + ' · ' + t.final.at, b:[t.final.memo || '']});
}
'''
rep('V.preview = function(p){', DOCS_JS + '\nV.preview = function(p){')
rep("""<div class="doc" aria-label="문서 미리보기"><div style="font-weight:600;font-size:17px;margin-bottom:14px">' + esc(m.part) + ' ' + esc(t.stages[p.i].label) + '</div><div class="lnx"></div><div class="lnx"></div><div class="lnx s"></div><div style="height:18px"></div><div class="lnx"></div><div class="lnx s"></div><p class="hint" style="margin-top:28px">시연용 미리보기</p></div>""",
    """<div class="doc" aria-label="문서 미리보기">' + cellDoc(t, m, p.i) + '</div>""")
rep("""<div class="doc" aria-label="최종본 미리보기"><div style="font-weight:600;font-size:17px;margin-bottom:14px">' + esc(t.name) + ' 최종본</div><div class="lnx"></div><div class="lnx"></div><div class="lnx s"></div><div style="height:18px"></div><div class="lnx" style="background:var(--violet-wash)"></div><div class="lnx s"></div><p class="hint" style="margin-top:28px">시연용 미리보기</p></div>""",
    """<div class="doc" aria-label="최종본 미리보기">' + finalDoc(t) + '</div>""")

if missing:
    print('바꾸지 못한 곳이 있어요 (prototype.html 이 바뀌었는지 확인):')
    for n, o in missing:
        print('  찾은 수', n, ':', o)
    sys.exit(1)
open(os.path.join(ROOT, 'design', 'mockup.html'), 'w', encoding='utf-8').write(s)
print('만들었어요: design/mockup.html')

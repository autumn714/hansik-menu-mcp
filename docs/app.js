/* 시연 화면. data.js(실행 기록)만 읽고 바깥으로 아무것도 보내지 않는다. */
(function () {
  'use strict';
  var D = window.DEMO;
  var app = document.getElementById('app');
  var LANGS = [['en', 'English'], ['ja', '日本語'], ['zhCN', '简体中文'], ['zhTW', '繁體中文'], ['ko', '한국어']];
  var LANG_OF = { 'English': 'en', '日本語': 'ja', '简体中文': 'zhCN', '繁體中文': 'zhTW', '한국어': 'ko' };
  var BCP = { en: 'en', ja: 'ja', zhCN: 'zh-CN', zhTW: 'zh-TW', ko: 'ko' };
  var CATS = ['전체', '고기', '찌개', '밥', '전·볶음', '분식'];
  var GROUP_TXT = { avoid: '피할 메뉴', ask: '직원에게 확인', none: '걸리는 재료 못 찾음' };
  var GROUP_IC = { avoid: 'ban', ask: 'help', none: 'info' };  // '못 찾음'은 먹어도 된다는 뜻이 아니라서 체크 표시를 쓰지 않는다
  var S = { view: 'tablet', lang: 'en', cat: '전체', sc: 'halal', owner: 'check', done: {}, ans: '' };
  var menuByKo = {};
  D.menu.forEach(function (m) { menuByKo[m.ko] = m; });

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function ic(n) { return '<svg class="ic" aria-hidden="true"><use href="#i-' + n + '"/></svg>'; }
  function won(n) { return Number(n).toLocaleString('ko-KR') + '원'; }
  function byId(arr, id) { for (var i = 0; i < arr.length; i++) if (arr[i].id === id) return arr[i]; return arr[0]; }
  function pressed(on) { return ' aria-pressed="' + (on ? 'true' : 'false') + '"'; }
  function copyText(t, b) {
    function ok() { var s = b.querySelector('span'); if (s) s.textContent = '복사함'; }
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(t).then(ok); return; }
    var ta = document.createElement('textarea'); ta.value = t; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    try { if (document.execCommand('copy')) ok(); } catch (e) { /* 복사를 못 하면 그대로 둔다 */ }
    document.body.removeChild(ta);
  }
  function list(x) { return Array.isArray(x) ? x.join(', ') : x; }
  function who(w) { return /^\d+$/.test(w) ? w + '번' : w; }
  function mname(m, lang) {
    if (lang === 'ko') return m.ko;
    var v = m[lang];
    return (!v || v.indexOf('800선') >= 0) ? null : v;
  }

  // 답 글 → HTML. 표 줄(| … |)은 표로, 나머지는 글자 그대로 줄마다.
  function fmt(text) {
    var out = [], tbl = null;
    function flush() {
      if (!tbl) return;
      var rows = tbl.filter(function (r) { return !/^\|\s*-{3}/.test(r); }).map(function (r) {
        return r.replace(/^\|\s?/, '').replace(/\s?\|$/, '').split(' | ');
      });
      var h = '<div class="tw"><table><thead><tr>' + rows[0].map(function (c) { return '<th>' + esc(c) + '</th>'; }).join('') + '</tr></thead><tbody>';
      rows.slice(1).forEach(function (r) { h += '<tr>' + r.map(function (c) { return '<td>' + esc(c) + '</td>'; }).join('') + '</tr>'; });
      out.push(h + '</tbody></table></div>');
      tbl = null;
    }
    var L = String(text).split('\n');
    L.forEach(function (l, i) {
      var t = l.trim();
      if (/^\|.*\|$/.test(t)) { (tbl = tbl || []).push(t); return; }
      flush();
      if (!t) { out.push('<div class="gap"></div>'); return; }
      if (/^[（(].*[)）]$/.test(t)) { out.push('<p class="demo">' + esc(l) + '</p>'); return; }
      // 글자는 그대로 두고 모양만 바꾼다: 짧은 번호 줄과, '항목: 설명' 줄이 뒤따르는 머리 줄은 굵게, 줄 앞 '항목:' 도 굵게.
      var nx = '';
      for (var j = i + 1; j < L.length; j++) { if (L[j].trim()) { nx = L[j].trim(); break; } }
      var numbered = /^\d+\.\s+\S/.test(t) && t.length <= 40 && !/\d,\d{3}|\d\s*(원|won|韩元|円)/.test(t);
      var pv = i === 0 || !L[i - 1].trim();
      var lead = pv && t.length <= 110 && !/[:：.。!?！？]$/.test(t) && !/:\s|：/.test(t) && /^[^:：]{1,40}(:\s|：)\S/.test(nx);
      if (numbered || lead) { out.push('<p class="hd">' + esc(t) + '</p>'); return; }
      var m = t.match(/^([^:：]{1,32}?)(:\s|：\s?)(.*)$/);
      if (m && bal(m[1])) { out.push('<p><b class="lb">' + esc(m[1] + m[2].trim()) + '</b> ' + esc(m[3]) + '</p>'); return; }
      out.push('<p>' + esc(l) + '</p>');
    });
    flush();
    return '<div class="txt">' + out.join('').replace(/(<div class="gap"><\/div>)+/g, '<div class="gap"></div>') + '</div>';
  }
  function bal(s) { return (s.match(/[(（]/g) || []).length === (s.match(/[)）]/g) || []).length; }
  function fmtInput(text) {
    return String(text).split('\n').map(function (l) {
      var m = l.match(/^(\[[^\]]+\])(.*)$/);
      if (m) return '<p><span class="tag">' + esc(m[1]) + '</span>' + esc(m[2]) + '</p>';
      return l.trim() ? '<p>' + esc(l) + '</p>' : '<div class="gap"></div>';
    }).join('');
  }
  function meta(runId, compact) {
    var r = D.runs[runId];
    var url = D.repo + '/blob/main/docs/runs/' + r.file + '#' + r.sec;
    return '<div class="meta"' + (compact ? ' title="' + esc(r.save) + '"' : '') + '>' + ic('clock') + '<span>실제 실행 ' + esc(r.time) + ' · ' + r.secs + '초</span><span class="dot">·</span>' +
      '<a href="' + url + '" target="_blank" rel="noopener">실행 기록 ' + esc(r.sec) + '</a>' + (compact ? '' : '<span class="dot">·</span><span>' + esc(r.save) + '</span>') +
      '<button class="cp" data-copyjson="' + esc(runId) + '" title="운영 주소에 같은 입력을 보낼 수 있게 요청 본문을 복사합니다">' + ic('copy') + '<span>이 입력 JSON 복사</span></button></div>';
  }

  // ---------------------------------------------------------------- 손님 태블릿
  function orderBox(sc) {
    var d = sc.data, lang = LANG_OF[sc.lang] || 'en';
    var items = d.items.map(function (it) {
      var m = menuByKo[it.menu_ko], nm = m ? (mname(m, lang) || m.ko) : it.menu_ko;
      return '<li><span class="q">' + it.qty + 'x</span><span class="n">' + esc(nm) + '<small>' + esc(it.menu_ko) + '</small></span><span class="a">' + won(it.amount) + '</span></li>';
    }).join('');
    var split = d.split ? '<div class="split">' + ic('users') + '<span>나눠 내기 · ' + d.split.map(function (s) { return esc(who(s.who)) + ' ' + won(s.amount); }).join(' · ') + '</span></div>' : '';
    var chk = d.check_ko ? '<div class="chk" style="margin-top:8px">' + ic('alert') + '<span>' + esc(list(d.check_ko)) + '</span></div>' : '';
    return '<div class="box cart"><div class="bh">' + ic('receipt') + '주문 확인' + (d.table ? '<span class="tno">테이블 ' + esc(d.table) + '</span>' : '') + '</div>' +
      '<ul>' + items + '</ul><div class="tot"><span>합계</span><b>' + won(d.total) + '</b></div>' + split + chk +
      '<p class="hint">' + ic('send') + '<span>도우미 답에 함께 온 연동 데이터(JSON)로 만든 상자입니다. 실제 주문 접수나 결제는 하지 않습니다.</span></p>' +
      '<button class="btn" data-go="staff">직원 화면에서 보기 ' + ic('arrow') + '</button></div>';
  }
  function callBox(sc) {
    var d = sc.data;
    var items = d.items.map(function (it) { return '<li><span class="n">' + esc(it.item_ko) + '</span><span class="a">×' + it.qty + '</span></li>'; }).join('');
    var self = (d.self_serve_ko && d.self_serve_ko.length) ? '<p class="self">' + ic('info') + '<span>셀프 코너로 안내: ' + esc(list(d.self_serve_ko)) + ' (가게 정보에 셀프라고 적혀 있음)</span></p>' : '';
    var other = d.other_ko ? '<p class="self">' + ic('message') + '<span>기타 요청: ' + esc(d.other_ko) + '</span></p>' : '';
    return '<div class="box call"><div class="bh">' + ic('bell') + '직원 호출' + (d.table ? '<span class="tno">테이블 ' + esc(d.table) + '</span>' : '') + '</div>' +
      '<ul>' + items + '</ul>' + self + other +
      '<p class="hint">' + ic('send') + '<span>직원 화면에는 한국어 호출표로, 손님에게는 미리 정해 둔 문장으로 보입니다.</span></p>' +
      '<button class="btn" data-go="staff">직원 화면에서 보기 ' + ic('arrow') + '</button></div>';
  }
  function dietBox(sc) {
    var g = sc.groups;
    return '<div class="box legend"><div class="bh">' + ic('utensils') + '메뉴 카드 표시</div><p>' +
      ['avoid', 'ask', 'none'].map(function (k) { return '<span class="badge b-' + k + '">' + ic(GROUP_IC[k]) + GROUP_TXT[k] + ' ' + g[k].length + '</span>'; }).join('') +
      '</p><p class="hint">' + ic('info') + '<span>도우미 답에서 나눈 세 가지 구분을 메뉴 카드에 표시했습니다. \'걸리는 재료 못 찾음\'은 먹어도 된다는 뜻이 아닙니다. 답에도 직원에게 확인하라고 적혀 있습니다.</span></p></div>';
  }

  var CARE = '주문 뒤 한상 케어';
  function careBox() {
    return '<div class="box care"><div class="bh">' + ic('utensils') + '한상 케어: 주문한 뒤에도 돕는 일</div><ul>' +
      '<li>식탁 요청: 물·수저·앞접시·휴지·반찬·불 조절. 표에 없는 요청은 \'기타 요청\'으로 넘깁니다.</li>' +
      '<li>먹는 법: 800선 설명 문장 그대로. 가게가 적지 않은 것은 직원에게 묻도록 안내합니다.</li>' +
      '<li>늦어짐·품절·대체: 직원이 한 말을 손님 언어로 옮기고, 바꿀지는 손님이 정합니다(직원 화면의 통역 칸).</li>' +
      '<li>빠진 메뉴: 손님 말을 \'기타 요청\'으로 직원 화면에 넘깁니다.</li></ul>' +
      '<p class="hint">' + ic('info') + '<span>주문 접수·조리·제공 상태는 직원이 가게 POS 에서 바꾸는 값입니다. 도우미는 직원에게 알렸고 직원이 온다는 정해 둔 문장만 보여 주고, 주문이 접수됐다거나 음식이 곧 나온다고 짐작해 말하지 않습니다. 기다리는 시간은 직원이 말한 시간만 옮깁니다.</span></p></div>';
  }
  function guideBox(sc) {
    return '<div class="box legend"><div class="bh">' + ic('utensils') + '먹는 법 안내</div>' +
      '<p class="hint">' + ic('info') + '<span>먹는 법은 800선 설명의 문장을 그대로 옮깁니다. 이 가게가 적지 않은 것(예: 돌솥비빔밥의 고기 종류)은 직원에게 묻도록 안내하고, 직원용 메모에도 남깁니다.</span></p></div>';
  }
  function shopInfo() {
    return '<details class="shopinfo"><summary>' + ic('store') + '도우미가 읽은 가게 정보 (' + esc(D.shop) + ', 시연용 가상 가게)</summary><pre>' + esc(D.shopInfo) + '</pre>' +
      '<p class="hint">' + ic('info') + '<span>요청에 [가게 정보]를 붙이지 않으면 도구가 이 글로 답하고, 답 첫 줄에 그 사실을 적습니다.</span></p></details>';
  }
  function tablet() {
    var sc = byId(D.tablet, S.sc);
    var marks = {};
    if (sc.kind === 'diet') ['avoid', 'ask', 'none'].forEach(function (g) { sc.groups[g].forEach(function (k) { marks[k] = g; }); });
    var counts = {};
    D.menu.forEach(function (m) { counts[m.cat] = (counts[m.cat] || 0) + 1; });
    var cats = '<aside class="cats"><h4>분류</h4>' + CATS.map(function (c) {
      return '<button class="' + (c === S.cat ? 'on' : '') + '"' + pressed(c === S.cat) + ' data-cat="' + c + '">' + c + '<span>' + (c === '전체' ? D.menu.length : (counts[c] || 0)) + '</span></button>';
    }).join('') + '</aside>';
    var cards = D.menu.filter(function (m) { return S.cat === '전체' || m.cat === S.cat; }).map(function (m) {
      var nm = mname(m, S.lang), g = marks[m.ko];
      var badge = g ? '<span class="badge b-' + g + '">' + ic(GROUP_IC[g]) + GROUP_TXT[g] + '</span>' : '';
      return '<article class="card' + (g === 'avoid' ? ' dim' : '') + '"><div class="ph"><span class="nm">' + esc(m.ko) + '</span>' + badge + '</div>' +
        '<div class="cb"><h3' + (nm ? ' lang="' + BCP[S.lang] + '"' : '') + '>' + esc(nm || m.ko) + (nm ? '' : '<span class="note">800선 표기 없음</span>') + '</h3>' +
        '<p class="ko">' + (S.lang === 'ko' ? '&nbsp;' : esc(m.ko)) + '</p>' +
        '<div class="row"><b class="price">' + won(m.price) + '</b><span class="chip">' + esc(m.cat) + '</span></div></div></article>';
    }).join('');
    var groups = [];
    D.tablet.forEach(function (t) { if (groups.indexOf(t.group) < 0) groups.push(t.group); });
    var chips = groups.map(function (gname) {
      return '<div class="cg"><h4>' + esc(gname) + '</h4><div class="chips">' + D.tablet.filter(function (t) { return t.group === gname; }).map(function (t) {
        return '<button class="qchip' + (t.id === sc.id ? ' on' : '') + '"' + pressed(t.id === sc.id) + ' data-sc="' + t.id + '">' + esc(t.label) + '<small>' + esc(t.lang) + '</small></button>';
      }).join('') + '</div></div>';
    }).join('');
    var r = D.runs[sc.run];
    var box = sc.kind === 'order' ? orderBox(sc) : sc.kind === 'call' ? callBox(sc) : sc.kind === 'guide' ? guideBox(sc) : dietBox(sc);
    if (sc.group === CARE) box = careBox() + box;
    var assist = '<aside class="assist" aria-label="도우미"><div class="ah">' + ic('message') + '도우미 대화<small>' + esc(sc.label) + ' · ' + esc(sc.lang) + '</small></div>' +
      '<div class="conv" id="conv">' +
      '<div class="bub me">' + fmtInput(r.input) + '</div>' +
      '<div class="bub ai" lang="' + (BCP[LANG_OF[sc.lang]] || 'en') + '"><div class="who">' + ic('utensils') + '도우미 답</div>' + fmt(sc.guest) + '</div>' + box + meta(sc.run) + '</div></aside>';
    var langs = '<div class="lang-row" role="group" aria-label="메뉴 이름 언어"><span class="lr">메뉴 이름</span>' + LANGS.map(function (l) {
      return '<button class="' + (l[0] === S.lang ? 'on' : '') + '"' + pressed(l[0] === S.lang) + ' data-lang="' + l[0] + '">' + ic('globe') + l[1] + '</button>';
    }).join('') + '</div>';
    return '<div class="h1row"><div><h1>메뉴</h1><p class="sub">손님이 가게 태블릿에서 메뉴를 보고, 도우미에게 묻고, 주문하고, 직원을 부르는 화면입니다. 주문한 뒤에도 먹는 법, 식탁 요청, 직원 말 통역으로 식사를 돕습니다(한상 케어). 메뉴 이름은 MCP 도구 menu_names 의 결과(800선 표기)입니다.</p></div>' + langs + '</div>' +
      '<div class="picker"><div class="pk">' + ic('message') + '손님이 도우미에게 묻는 예</div>' + chips + shopInfo() + '</div>' +
      '<div class="tablet">' + cats + '<section class="grid" aria-label="메뉴">' + cards + '</section>' + assist + '</div>';
  }

  // ---------------------------------------------------------------- 직원 화면
  function kcard(id, head, body, sc, extra) {
    var done = !!S.done[id];
    return '<article class="kc' + (done ? ' done' : '') + '"><div class="kh">' + head + '</div>' + body + (extra || '') +
      (sc.data ? '<details><summary>연동 데이터(JSON)</summary><pre>' + esc(JSON.stringify(sc.data, null, 1)) + '</pre></details>' : '') +
      '<button class="btn sm line' + (done ? ' ghost' : '') + '"' + pressed(done) + ' data-done="' + id + '">' + ic('check') + (done ? '처리함 · 되돌리기' : '처리 완료') + '</button>' + meta(sc.run, true) + '</article>';
  }
  function head(sc, title) {
    var r = D.runs[sc.run];
    return '<span class="tbl">' + esc(title) + '</span><span class="lang">' + esc(sc.lang || '') + '</span><span class="time">' + esc(r.time.slice(0, 5)) + '</span>';
  }
  function col(title, cls, cards) {
    return '<section class="col"><div class="colh ' + cls + '"><span>' + title + '</span><b>' + cards.length + '</b></div><div class="colb">' + cards.join('') + '</div></section>';
  }
  function staff() {
    var orders = D.tablet.filter(function (t) { return t.kind === 'order'; }).map(function (sc) {
      var d = sc.data;
      var body = '<ul class="ki">' + d.items.map(function (it) { return '<li><b>' + it.qty + 'x</b>' + esc(it.menu_ko) + '</li>'; }).join('') + '</ul>' +
        (d.requests_ko ? '<div class="req">' + ic('message') + '<span>요청: ' + esc(list(d.requests_ko)) + '</span></div>' : '') +
        (d.check_ko ? '<div class="chk">' + ic('alert') + '<span>확인할 것: ' + esc(list(d.check_ko)) + '</span></div>' : '') +
        '<p class="sp">합계 <b>' + won(d.total) + '</b>' + (d.people ? ' · ' + d.people + '명' : '') + '</p>' +
        (d.split ? '<p class="sp">나눠 내기: ' + d.split.map(function (s) { return esc(who(s.who)) + ' ' + won(s.amount); }).join(' · ') + '</p>' : '');
      var extra = '<details><summary>직원용 주문표 원문</summary>' + fmt(sc.staff) + '</details>';
      return kcard(sc.id, head(sc, d.table ? '테이블 ' + d.table : '테이블 번호 없음'), body, sc, extra);
    });
    var calls = D.tablet.filter(function (t) { return t.kind === 'call'; }).map(function (sc) {
      var d = sc.data;
      var body = '<ul class="ki">' + d.items.map(function (it) { return '<li><b>' + it.qty + 'x</b>' + esc(it.item_ko) + '</li>'; }).join('') + '</ul>' +
        (d.other_ko ? '<div class="req">' + ic('message') + '<span>기타: ' + esc(d.other_ko) + '</span></div>' : '') +
        (d.self_serve_ko && d.self_serve_ko.length ? '<p class="sp">셀프 코너로 안내함: ' + esc(list(d.self_serve_ko)) + '</p>' : '');
      return kcard(sc.id, head(sc, d.table ? '테이블 ' + d.table : '테이블 번호 없음'), body, sc);
    });
    var checks = D.tablet.filter(function (t) { return t.kind === 'diet'; }).map(function (sc) {
      var line = sc.staff.replace(/^STAFF 직원용:\s*/, '');
      var body = '<div class="chk">' + ic('alert') + '<span>' + esc(line) + '</span></div>' +
        '<p class="sp">' + ['avoid', 'ask', 'none'].map(function (k) { return GROUP_TXT[k] + ' ' + sc.groups[k].length; }).join(' · ') + '</p>';
      return kcard(sc.id, head(sc, sc.label), body, sc);
    });
    var talks = D.talk.map(function (t) {
      var said = D.runs[t.run].input.split('\n').slice(1).join(' ');
      var body = '<p class="said"><b>직원이 한 말</b><br>' + esc(said) + '</p>' + fmt(t.guest);
      return kcard(t.id, head({ run: t.run, lang: t.lang || '日本語' }, '직원 말 통역'), body, t);
    });
    return '<div class="h1row"><div><h1>직원 화면</h1><p class="sub">손님 태블릿에서 넘어온 주문·호출과 도우미가 남긴 한국어 메모를 모은 화면입니다. \'처리 완료\'를 누른 카드는 흐려지고 맨 아래로 내려갑니다.</p></div></div>' +
      '<div class="kds">' + col('주문', 'c-order', orders) + col('직원 호출', 'c-call', calls) + col('확인 요청', 'c-check', checks) + col('통역', 'c-talk', talks) + '</div>';
  }

  // ---------------------------------------------------------------- 사장님 화면
  function owner() {
    var cur = byId(D.owner, S.owner);
    var nav = D.owner.map(function (o) {
      return '<button class="nv' + (o.id === cur.id ? ' on' : '') + '"' + pressed(o.id === cur.id) + ' data-owner="' + o.id + '">' + ic(o.icon) + esc(o.label) + '</button>';
    }).join('');
    var r = D.runs[cur.run];
    var ans = cur.guest + (cur.staff ? '\n\n' + cur.staff : '');
    S.ans = ans;
    return '<div class="h1row"><div><h1>사장님 화면</h1><p class="sub">가게 정보를 넣고 가게 점검, 외국어 메뉴판, 리뷰 답글, 공지, 단골 소식 초안을 받는 화면입니다. 실제로 보내고 올리는 일은 사장님이 합니다.</p></div></div>' +
      '<div class="admin"><aside class="side"><div class="sh">' + ic('store') + '할 일</div>' + nav + '</aside>' +
      '<section class="amain"><h2>' + esc(cur.label) + '</h2><p class="lead">' + esc(cur.about) + '</p>' +
      '<div class="two"><div class="panel"><div class="ph2">' + ic('file') + '보낸 글</div><div class="inp">' + fmtInput(r.input) + '</div></div>' +
      '<div class="panel"><div class="ph2">' + ic('utensils') + '도우미 답<button class="cp" data-copyans="1">' + ic('copy') + '<span>답 복사</span></button></div><div class="ans">' + fmt(ans) + '</div></div></div>' + meta(cur.run) + '</section></div>';
  }

  // ---------------------------------------------------------------- 심사용 호출
  function judge() {
    var ep = D.endpoint;
    var c1 = 'curl -X POST "' + ep + '" \\\n  -H "Content-Type: application/json" \\\n  -H "x-api-key: <심사 키>" \\\n' +
      '  -d \'{"input_value": "[손님 질문] I\\u0027m Muslim. What can I eat here?"}\'';
    var c2 = 'import requests  # Windows·macOS·Linux 어디서나 같게 돌아갑니다\n' +
      'URL = "' + ep + '"\n' +
      'H = {"x-api-key": "<심사 키>"}\n' +
      'def ask(text, sid=None):\n' +
      '    body = {"input_value": text}\n' +
      '    if sid: body["session_id"] = sid\n' +
      '    r = requests.post(URL, headers=H, json=body, timeout=120).json()\n' +
      '    print(r["outputs"][0]["outputs"][0]["results"]["message"]["text"])\n' +
      '    return r.get("session_id")\n\n' +
      'sid = ask("[테이블] 7\\n[주문]\\nTwo bulgogi and two rice, please.")\n' +
      'ask("[주문 추가]\\nOne more rice, please.", sid)\n' +
      'ask("[계산]\\nWe will split the bill equally, 2 people.", sid)';
    var shopFmt = '[가게 정보]\n가게: 골목 국밥\n영업: 매일 07:00-22:00, 설날·추석 당일 쉼\n메뉴:\n돼지국밥 9,000\n소머리국밥 11,000\n물냉면 9,000\n' +
      '원산지: 돼지고기 국내산, 쇠고기 미국산, 쌀 국내산, 배추김치(배추 국내산, 고춧가루 국내산)\n재료: 물냉면 소고기 육수\n안내: 깍두기와 부추는 셀프입니다. 포장 됩니다.\n' +
      '[손님 질문]\nIs the cold noodle soup made with beef broth?';
    var tags = [
      ['[손님 질문]', '손님 질문에 손님의 언어로 답함. 식단 조건을 말하면 [먹을 수 있는 메뉴]처럼 메뉴를 나눔', '손님 태블릿(무슬림 손님, 땅콩·새우 알레르기), 사장님 화면(다른 가게 정보로 묻기, 주문 단위·먹는 법)'],
      ['[먹을 수 있는 메뉴]', '할랄·비건·채식·알레르기·안 매운 것 조건으로 메뉴를 세 가지로 나눔(표에 없는 조건만 물으면 \'확인하지 않은 메뉴\')', '손님 태블릿(비건 손님)'],
      ['[주문] [주문 추가] [계산]', '주문 확인표, 직원용 주문표, 나눠 내기, 연동 JSON', '손님 태블릿, 직원 화면'],
      ['[직원 호출]', '직원 호출표(정해 둔 14가지)와 손님 안내', '손님 태블릿, 직원 화면'],
      ['[직원 말]', '직원 말을 손님의 언어로 옮김', '직원 화면 \'통역\''],
      ['[가게 점검]', '원산지·가격 표시·알레르기 점검과 표시판 문안', '사장님 화면'],
      ['[메뉴판]', '외국어 메뉴판(글이나 사진)', '사장님 화면'],
      ['[리뷰]', '외국어 리뷰 요약과 답글 초안', '사장님 화면'],
      ['[임시 공지]', '공지를 다섯 개 언어로', '사장님 화면'],
      ['[단골 소식]', '단골마다 그 사람의 언어로 소식 초안', '사장님 화면'],
      ['[테이블] [가게 정보] [사장님 메모] [단골]', '보조 줄. 가게 정보가 없으면 시연용 가게 정보로 답하고, 답 첫 줄에 그 사실을 적음', '']
    ];
    var tools = [
      ['translate_menu', '한식 메뉴판 언어 바꾸기'], ['check_shop_info', '가게 정보 점검(사장님용)'], ['shop_facts', '가게 사실(손님 응대용)'],
      ['order_slip', '주문표(주방용 한국어 + 손님 확인표)'], ['diet_check', '식단 조건으로 메뉴 나누기'], ['staff_call', '직원 호출표'], ['menu_names', '메뉴 이름 다섯 언어']
    ];
    return '<div class="h1row"><div><h1>심사용 호출</h1><p class="sub">운영 주소를 직접 호출하는 방법입니다. 키 자리에는 빌더가 발급한 심사용 키를 넣습니다.</p></div></div>' +
      '<div class="jgrid">' +
      '<section class="jcard"><h2>' + ic('terminal') + '운영 엔드포인트 (Agent ' + esc(D.agent) + ')</h2>' +
      '<div class="ep"><code id="ep">' + esc(ep) + '</code><button data-copy="ep">' + ic('copy') + '복사</button></div>' +
      '<p>POST, 헤더 <code>x-api-key</code>, 본문 <code>{"input_value": "..."}</code>. 대화를 이어 갈 때만 앞 응답에 온 <code>"session_id"</code> 를 함께 보냅니다.</p>' +
      '<p>답 글 위치: <code>outputs[0].outputs[0].results.message.text</code></p>' +
      '<pre class="cmd">' + esc(c1) + '</pre>' +
      '<p class="hint">' + ic('info') + '<span>기획서 시나리오 1) 의 입력입니다. 셸에서 따옴표가 겹치지 않게 I\'m 의 작은따옴표를 <code>\\u0027</code> 로 적었습니다. 같은 입력의 실제 답은 손님 태블릿의 \'무슬림 손님\'에 있고, 장면마다 \'이 입력 JSON 복사\' 단추로 요청 본문을 그대로 복사할 수 있습니다.</span></p></section>' +
      '<section class="jcard"><h2>' + ic('receipt') + '같은 테이블의 대화 잇기 (파이썬)</h2>' +
      '<p>첫 응답에 온 <code>session_id</code> 를 다음 요청에 그대로 넣으면 최근 메시지 10개를 기억해, 앞 대화의 테이블 번호와 주문을 이어서 쓰도록 설정했습니다(빌더 안내서의 \'대화 이어 가기\' 방식). 빌더 Playground 에서는 세션이 동작하지 않아 이 부분의 실행 기록은 없습니다. 세션 없이도 요청마다 <code>[가게 정보]</code>와 <code>[테이블]</code>을 붙이면 같은 답을 받습니다.</p>' +
      '<pre class="cmd">' + esc(c2) + '</pre></section>' +
      '<section class="jcard span2"><h2>' + ic('file') + '내 가게 정보로 시험하기</h2>' +
      '<p><code>가게:</code>, <code>영업:</code>, <code>메뉴:</code>(다음 줄부터 한 줄에 메뉴 이름과 가격), <code>원산지:</code>, <code>재료:</code>(메뉴 이름 + 메모, / 로 나눔), <code>안내:</code>처럼 쌍점을 붙여 적고, 가격은 9,000 처럼 숫자로 적습니다. 가게 정보를 붙이면 데모 가게 대신 이 정보로 답합니다.</p>' +
      '<pre class="cmd">' + esc(shopFmt) + '</pre></section>' +
      '<section class="jcard span2"><h2>' + ic('clipboard') + '말머리로 할 일 고르기</h2><div class="tw"><table><thead><tr><th>말머리</th><th>하는 일</th><th>이 화면</th></tr></thead><tbody>' +
      tags.map(function (t) { return '<tr><td><code>' + esc(t[0]) + '</code></td><td>' + esc(t[1]) + '</td><td>' + esc(t[2]) + '</td></tr>'; }).join('') + '</tbody></table></div></section>' +
      '<section class="jcard"><h2>' + ic('utensils') + 'MCP 도구 (hansik-menu ' + esc(D.mcp) + ')</h2><div class="tw"><table><tbody>' +
      tools.map(function (t) { return '<tr><td><code>' + t[0] + '</code></td><td>' + esc(t[1]) + '</td></tr>'; }).join('') + '</tbody></table></div>' +
      '<p class="hint">' + ic('info') + '<span>도구는 외부 API나 웹사이트를 쓰지 않고, 같은 입력에는 늘 같은 결과를 냅니다. 주문 접수, 결제, 메시지 발송은 하지 않습니다.</span></p></section>' +
      '<section class="jcard"><h2>' + ic('file') + '이 화면의 자료</h2>' +
      '<p>답 글은 <a href="' + D.repo + '/tree/main/docs/runs" target="_blank" rel="noopener">docs/runs</a> 의 Playground 기록 두 개(2026-12-12 09:12~09:25, v2.2.0 구성)에서 글자 그대로 가져왔습니다. 운영 판 ' + esc(D.agent) + ' 는 그 뒤 직원 표 머리 줄의 테이블 번호, 표에 없는 식단 조건 안내 같은 문구를 다듬고, 정해 둔 요청에 맞는 것이 없는 직원 호출(예: 밥 한 공기가 덜 나옴)이 오류로 끝나던 것을 고친 판입니다. v2.2.2 로 다시 돌린 답 열한 가지는 같은 폴더의 <code>playground_20261212_1221.md</code> 에 있습니다. 운영 판 ' + esc(D.agent) + ' 로 돌린 주문 뒤 한상 케어 여섯 가지와 되돌림 확인 두 가지는 <code>playground_20261212_1302.md</code> 에 있고, 태블릿의 \'주문 뒤 한상 케어\' 칸과 직원 화면의 통역 두 장은 이 기록에서 가져왔습니다. 09:09 저장본은 릴리즈 v2.2.0 보다 지시문 한 문장(가게 정보가 있을 때 데모 안내를 쓰지 않는다는 말을 답에 적지 않게 하는 문장)이 적은 판입니다. <code>tools/build_web_data.py</code> 가 기록을 읽어 <code>data.js</code> 를 만들 때, 주문 JSON 의 금액·나눠 내기 합이 맞는지, 메뉴 카드 표시가 답 글의 구분과 맞는지 함께 검사합니다.</p>' + shopInfo() +
      '<p><a href="' + D.repo + '" target="_blank" rel="noopener">' + ic('github') + ' 소스 코드</a></p></section>' +
      '</div>';
  }

  // ---------------------------------------------------------------- 그리기와 클릭
  var VIEWS = { tablet: tablet, staff: staff, owner: owner, judge: judge };
  function render() {
    app.innerHTML = VIEWS[S.view]();
    document.querySelectorAll('.tabs a').forEach(function (a) {
      var on = a.getAttribute('data-view') === S.view;
      a.classList.toggle('on', on);
      if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
    document.getElementById('ver').textContent = D.agent;
  }
  function fromHash(e) {
    var h = (location.hash || '#tablet').slice(1);
    S.view = VIEWS[h] ? h : 'tablet';
    render();
    if (e) window.scrollTo(0, 0);
  }
  function refocus(b) {
    var k = ['sc', 'lang', 'cat', 'owner', 'done'].filter(function (x) { return b.dataset[x]; })[0];
    if (!k || document.body.contains(b)) return;
    var nb = app.querySelector('[data-' + k + '="' + (window.CSS && CSS.escape ? CSS.escape(b.dataset[k]) : b.dataset[k]) + '"]');
    if (nb) nb.focus({ preventScroll: true });
  }
  app.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.sc) {
      S.sc = b.dataset.sc;
      var sc = byId(D.tablet, S.sc);
      S.lang = LANG_OF[sc.lang] || S.lang;
      S.cat = '전체';
      render();
      var conv = document.getElementById('conv');
      if (conv) conv.scrollTop = 0;
    } else if (b.dataset.lang) { S.lang = b.dataset.lang; render(); }
    else if (b.dataset.cat) { S.cat = b.dataset.cat; render(); }
    else if (b.dataset.owner) { S.owner = b.dataset.owner; render(); }
    else if (b.dataset.done) { S.done[b.dataset.done] = !S.done[b.dataset.done]; render(); }
    else if (b.dataset.copyans) { copyText(S.ans, b); }
    else if (b.dataset.copyjson) { copyText(JSON.stringify({ input_value: D.runs[b.dataset.copyjson].input }), b); }
    else if (b.dataset.go) { location.hash = '#' + b.dataset.go; window.scrollTo(0, 0); }
    else if (b.dataset.copy) {
      var t = document.getElementById(b.dataset.copy).textContent;
      if (navigator.clipboard) navigator.clipboard.writeText(t).then(function () { b.lastChild.textContent = '복사함'; });
    }
    refocus(b);
  });
  window.addEventListener('hashchange', fromHash);
  fromHash();
})();

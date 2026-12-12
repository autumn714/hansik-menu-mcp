/* 시연 화면. data.js(실행 기록)만 읽고 바깥으로 아무것도 보내지 않는다. */
(function () {
  'use strict';
  var D = window.DEMO;
  var app = document.getElementById('app');
  var LANGS = [['en', 'English'], ['ja', '日本語'], ['zhCN', '简体中文'], ['zhTW', '繁體中文'], ['ko', '한국어']];
  var LANG_OF = { 'English': 'en', '日本語': 'ja', '简体中文': 'zhCN', '繁體中文': 'zhTW', '한국어': 'ko' };
  var CATS = ['전체', '고기', '찌개', '밥', '전·볶음', '분식'];
  var GROUP_TXT = { avoid: '피할 메뉴', ask: '직원 확인', none: '걸리는 재료 못 찾음' };
  var GROUP_IC = { avoid: 'ban', ask: 'help', none: 'check' };
  var S = { view: 'tablet', lang: 'en', cat: '전체', sc: 'halal', owner: 'check', done: {} };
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
    String(text).split('\n').forEach(function (l) {
      var t = l.trim();
      if (/^\|.*\|$/.test(t)) { (tbl = tbl || []).push(t); return; }
      flush();
      if (!t) { out.push('<div class="gap"></div>'); return; }
      var demo = /^[（(].*[)）]$/.test(t) ? ' class="demo"' : '';
      out.push('<p' + demo + '>' + esc(l) + '</p>');
    });
    flush();
    return '<div class="txt">' + out.join('').replace(/(<div class="gap"><\/div>)+/g, '<div class="gap"></div>') + '</div>';
  }
  function fmtInput(text) {
    return String(text).split('\n').map(function (l) {
      var m = l.match(/^(\[[^\]]+\])(.*)$/);
      if (m) return '<p><span class="tag">' + esc(m[1]) + '</span>' + esc(m[2]) + '</p>';
      return l.trim() ? '<p>' + esc(l) + '</p>' : '<div class="gap"></div>';
    }).join('');
  }
  function meta(runId) {
    var r = D.runs[runId];
    var url = D.repo + '/blob/main/docs/runs/' + r.file + '#' + r.sec;
    return '<div class="meta">' + ic('clock') + '<span>' + esc(r.time) + ' 완료 · ' + r.secs + '초</span><span class="dot">·</span>' +
      '<a href="' + url + '" target="_blank" rel="noopener">기록 ' + esc(r.sec) + '</a><span class="dot">·</span><span>' + esc(r.save) + '</span></div>';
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
      '<p class="hint">' + ic('send') + '<span>도우미 답에 붙은 연동 데이터(JSON)로 그린 상자입니다. 주문을 받거나 결제하지 않습니다.</span></p>' +
      '<button class="btn" data-go="staff">직원 화면에서 보기 ' + ic('arrow') + '</button></div>';
  }
  function callBox(sc) {
    var d = sc.data;
    var items = d.items.map(function (it) { return '<li><span class="n">' + esc(it.item_ko) + '</span><span class="a">' + it.qty + '</span></li>'; }).join('');
    var self = (d.self_serve_ko && d.self_serve_ko.length) ? '<p class="self">' + ic('info') + '<span>셀프로 안내: ' + esc(list(d.self_serve_ko)) + ' (가게 안내 글에 셀프라고 적혀 있음)</span></p>' : '';
    var other = d.other_ko ? '<p class="self">' + ic('message') + '<span>기타 요청: ' + esc(d.other_ko) + '</span></p>' : '';
    return '<div class="box call"><div class="bh">' + ic('bell') + '직원 호출' + (d.table ? '<span class="tno">테이블 ' + esc(d.table) + '</span>' : '') + '</div>' +
      '<ul>' + items + '</ul>' + self + other +
      '<p class="hint">' + ic('send') + '<span>직원 화면에는 한국어 호출표로, 손님에게는 정해 둔 문장으로 보입니다.</span></p>' +
      '<button class="btn" data-go="staff">직원 화면에서 보기 ' + ic('arrow') + '</button></div>';
  }
  function dietBox(sc) {
    var g = sc.groups;
    return '<div class="box legend"><div class="bh">' + ic('utensils') + '메뉴 카드 표시</div><p>' +
      ['avoid', 'ask', 'none'].map(function (k) { return '<span class="badge b-' + k + '">' + ic(GROUP_IC[k]) + GROUP_TXT[k] + ' ' + g[k].length + '</span>'; }).join('') +
      '</p><p class="hint">' + ic('info') + '<span>도우미 답의 세 무리를 왼쪽 메뉴 카드에 옮겨 표시했습니다. \'걸리는 재료 못 찾음\'은 먹어도 된다는 뜻이 아니고, 답에도 직원에게 확인하라고 적혀 있습니다.</span></p></div>';
  }

  function tablet() {
    var sc = byId(D.tablet, S.sc);
    var marks = {};
    if (sc.kind === 'diet') ['avoid', 'ask', 'none'].forEach(function (g) { sc.groups[g].forEach(function (k) { marks[k] = g; }); });
    var counts = {};
    D.menu.forEach(function (m) { counts[m.cat] = (counts[m.cat] || 0) + 1; });
    var cats = '<aside class="cats"><h4>분류</h4>' + CATS.map(function (c) {
      return '<button class="' + (c === S.cat ? 'on' : '') + '" data-cat="' + c + '">' + c + '<span>' + (c === '전체' ? D.menu.length : (counts[c] || 0)) + '</span></button>';
    }).join('') + '</aside>';
    var cards = D.menu.filter(function (m) { return S.cat === '전체' || m.cat === S.cat; }).map(function (m) {
      var nm = mname(m, S.lang), g = marks[m.ko];
      var badge = g ? '<span class="badge b-' + g + '">' + ic(GROUP_IC[g]) + GROUP_TXT[g] + '</span>' : '';
      return '<article class="card' + (g === 'avoid' ? ' dim' : '') + '"><div class="ph"><span class="nm">' + esc(m.ko) + '</span>' + badge + '</div>' +
        '<div class="cb"><h3>' + esc(nm || m.ko) + (nm ? '' : '<span class="note">800선 공식 표기 없음</span>') + '</h3>' +
        '<p class="ko">' + (S.lang === 'ko' ? '&nbsp;' : esc(m.ko)) + '</p>' +
        '<div class="row"><b class="price">' + won(m.price) + '</b><span class="chip">' + esc(m.cat) + '</span></div></div></article>';
    }).join('');
    var groups = [];
    D.tablet.forEach(function (t) { if (groups.indexOf(t.group) < 0) groups.push(t.group); });
    var chips = groups.map(function (gname) {
      return '<div class="cg"><h4>' + esc(gname) + '</h4><div class="chips">' + D.tablet.filter(function (t) { return t.group === gname; }).map(function (t) {
        return '<button class="qchip' + (t.id === sc.id ? ' on' : '') + '" data-sc="' + t.id + '">' + esc(t.label) + '<small>' + esc(t.lang) + '</small></button>';
      }).join('') + '</div></div>';
    }).join('');
    var r = D.runs[sc.run];
    var box = sc.kind === 'order' ? orderBox(sc) : sc.kind === 'call' ? callBox(sc) : dietBox(sc);
    var assist = '<aside class="assist" aria-label="도우미"><div class="ah">' + ic('message') + '도우미 대화<small>' + esc(sc.label) + ' · ' + esc(sc.lang) + '</small></div>' +
      '<div class="conv" id="conv">' +
      '<div class="bub me">' + fmtInput(r.input) + '</div>' +
      '<div class="bub ai"><div class="who">' + ic('utensils') + '도우미 답</div>' + fmt(sc.guest) + '</div>' + box + meta(sc.run) + '</div></aside>';
    var langs = '<div class="lang-row" role="group" aria-label="메뉴 언어">' + LANGS.map(function (l) {
      return '<button class="' + (l[0] === S.lang ? 'on' : '') + '" data-lang="' + l[0] + '">' + ic('globe') + l[1] + '</button>';
    }).join('') + '</div>';
    return '<div class="h1row"><div><h1>메뉴</h1><p class="sub">손님이 가게 태블릿에서 메뉴를 보고, 도우미에게 묻고, 주문하고, 직원을 부르는 화면입니다. 메뉴 이름은 MCP 도구 menu_names 의 결과(800선 표기)입니다.</p></div>' + langs + '</div>' +
      '<div class="picker"><div class="pk">' + ic('message') + '손님이 도우미에게 묻는 예</div>' + chips + '</div>' +
      '<div class="tablet">' + cats + '<section class="grid" aria-label="메뉴">' + cards + '</section>' + assist + '</div>';
  }

  // ---------------------------------------------------------------- 직원 화면
  function kcard(id, head, body, sc, extra) {
    var done = !!S.done[id];
    return '<article class="kc' + (done ? ' done' : '') + '"><div class="kh">' + head + '</div>' + body + (extra || '') +
      (sc.data ? '<details><summary>연동 데이터(JSON)</summary><pre>' + esc(JSON.stringify(sc.data, null, 1)) + '</pre></details>' : '') +
      '<button class="btn sm' + (done ? ' ghost' : '') + '" data-done="' + id + '">' + (done ? ic('check') + '확인함' : '확인') + '</button>' + meta(sc.run) + '</article>';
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
      var extra = '<details><summary>직원용 주문표 글</summary>' + fmt(sc.staff) + '</details>';
      return kcard(sc.id, head(sc, d.table ? '테이블 ' + d.table : '테이블 번호 없음'), body, sc, extra);
    });
    var calls = D.tablet.filter(function (t) { return t.kind === 'call'; }).map(function (sc) {
      var d = sc.data;
      var body = '<ul class="ki">' + d.items.map(function (it) { return '<li><b>' + it.qty + '</b>' + esc(it.item_ko) + '</li>'; }).join('') + '</ul>' +
        (d.other_ko ? '<div class="req">' + ic('message') + '<span>기타: ' + esc(d.other_ko) + '</span></div>' : '') +
        (d.self_serve_ko && d.self_serve_ko.length ? '<p class="sp">셀프로 안내함: ' + esc(list(d.self_serve_ko)) + '</p>' : '');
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
      return kcard(t.id, head({ run: t.run, lang: '日本語' }, '직원 말 통역'), body, t);
    });
    return '<div class="h1row"><div><h1>직원 화면</h1><p class="sub">손님 태블릿에서 넘어온 주문·호출의 연동 데이터(JSON)와, 도우미가 직원에게 남긴 한국어 줄을 모은 화면입니다. \'확인\' 단추는 이 화면 안에서만 바뀝니다.</p></div></div>' +
      '<div class="kds">' + col('주문', 'c-order', orders) + col('직원 호출', 'c-call', calls) + col('확인 요청', 'c-check', checks) + col('통역', 'c-talk', talks) + '</div>';
  }

  // ---------------------------------------------------------------- 사장님 화면
  function owner() {
    var cur = byId(D.owner, S.owner);
    var nav = D.owner.map(function (o) {
      return '<button class="nv' + (o.id === cur.id ? ' on' : '') + '" data-owner="' + o.id + '">' + ic(o.icon) + esc(o.label) + '</button>';
    }).join('');
    var r = D.runs[cur.run];
    var ans = cur.guest + (cur.staff ? '\n\n' + cur.staff : '');
    return '<div class="h1row"><div><h1>사장님 화면</h1><p class="sub">가게 글을 넣고 점검·외국어 메뉴판·리뷰 답글·공지·단골 소식을 받는 화면입니다. 보내기와 올리기는 사장님이 합니다.</p></div></div>' +
      '<div class="admin"><aside class="side"><div class="sh">' + ic('store') + '할 일</div>' + nav + '</aside>' +
      '<section class="amain"><h2>' + esc(cur.label) + '</h2><p class="lead">' + esc(cur.about) + '</p>' +
      '<div class="two"><div class="panel"><div class="ph2">' + ic('file') + '넣은 글</div><div class="inp">' + fmtInput(r.input) + '</div></div>' +
      '<div class="panel"><div class="ph2">' + ic('utensils') + '도우미 답</div><div class="ans">' + fmt(ans) + '</div></div></div>' + meta(cur.run) + '</section></div>';
  }

  // ---------------------------------------------------------------- 심사용 호출
  function judge() {
    var ep = D.endpoint;
    var c1 = 'curl -X POST "' + ep + '" \\\n  -H "Content-Type: application/json" \\\n  -H "x-api-key: <심사 키>" \\\n' +
      '  -d \'{"input_value": "[먹을 수 있는 메뉴]\\nI am Muslim. What can I eat here?"}\'';
    var c2 = 'curl -X POST "' + ep + '" \\\n  -H "Content-Type: application/json" \\\n  -H "x-api-key: <심사 키>" \\\n' +
      '  -d \'{"input_value": "[테이블] 7\\n[주문]\\nTwo bulgogi and two rice, please.", "session_id": "table-7"}\'\n\n' +
      '# 같은 session_id 로 이어서\n' +
      '  -d \'{"input_value": "[주문 추가]\\nOne more rice, please.", "session_id": "table-7"}\'\n' +
      '  -d \'{"input_value": "[계산]\\nWe will split the bill equally, 2 people.", "session_id": "table-7"}\'';
    var tags = [
      ['[손님 질문]', '가. 손님 질문에 손님 언어로 답', '사장님 화면 \'주문 단위·먹는 법\''],
      ['[먹을 수 있는 메뉴]', '자. 할랄·비건·채식·알레르기·안 매운 것 조건으로 메뉴를 세 무리로', '손님 태블릿'],
      ['[주문] [주문 추가] [계산]', '마. 주문 확인표·직원용 주문표·나눠 내기·연동 JSON', '손님 태블릿, 직원 화면'],
      ['[직원 호출]', '차. 직원 호출표(정해 둔 14가지)와 손님 안내', '손님 태블릿, 직원 화면'],
      ['[직원 말]', '바. 직원 말을 손님 언어로', '직원 화면 \'통역\''],
      ['[가게 점검]', '나. 원산지·가격 표시·알레르기 점검, 표시판 문안', '사장님 화면'],
      ['[메뉴판]', '다. 외국어 메뉴판(글이나 사진)', '사장님 화면'],
      ['[리뷰]', '사. 외국어 리뷰 요약과 답글 초안', '사장님 화면'],
      ['[임시 공지]', '아. 공지를 다섯 언어로', '사장님 화면'],
      ['[단골 소식]', '라. 단골마다 그 언어로 소식 초안', '사장님 화면'],
      ['[테이블] [가게 정보] [사장님 메모] [단골]', '보조 줄. 가게 정보가 없으면 데모 가게로 답하고 첫 줄에 그렇게 밝힘', '']
    ];
    var tools = [
      ['translate_menu', '한식 메뉴판 언어 바꾸기'], ['check_shop_info', '가게 정보 점검(사장님용)'], ['shop_facts', '가게 사실(손님 응대용)'],
      ['order_slip', '주문표(주방용 한국어 + 손님 확인표)'], ['diet_check', '식단 조건으로 메뉴 나누기'], ['staff_call', '직원 호출표'], ['menu_names', '메뉴 이름 다섯 언어']
    ];
    return '<div class="h1row"><div><h1>심사용 호출</h1><p class="sub">운영 엔드포인트를 직접 불러 보는 법입니다. 키는 빌더가 발급한 심사용 키를 넣습니다.</p></div></div>' +
      '<div class="jgrid">' +
      '<section class="jcard"><h2>' + ic('terminal') + '운영 엔드포인트 (Agent ' + esc(D.agent) + ')</h2>' +
      '<div class="ep"><code id="ep">' + esc(ep) + '</code><button data-copy="ep">' + ic('copy') + '복사</button></div>' +
      '<p>POST, 머리글 <code>x-api-key</code>, 본문 <code>{"input_value": "...", "session_id": "선택"}</code></p>' +
      '<p>답 글 위치: <code>outputs[0].outputs[0].results.message.text</code></p>' +
      '<pre class="cmd">' + esc(c1) + '</pre></section>' +
      '<section class="jcard"><h2>' + ic('receipt') + '같은 테이블의 대화 잇기</h2>' +
      '<p>같은 <code>session_id</code> 로 부르면 세션 컨텍스트(최근 10개)로 앞 대화의 테이블 번호·주문을 이어 받도록 만들었습니다. 빌더 Playground 에서는 세션이 동작하지 않아, 이 화면에는 이 부분의 실행 기록이 없습니다.</p>' +
      '<pre class="cmd">' + esc(c2) + '</pre></section>' +
      '<section class="jcard span2"><h2>' + ic('clipboard') + '줄머리로 할 일 고르기</h2><div class="tw"><table><thead><tr><th>줄머리</th><th>하는 일</th><th>이 화면</th></tr></thead><tbody>' +
      tags.map(function (t) { return '<tr><td><code>' + esc(t[0]) + '</code></td><td>' + esc(t[1]) + '</td><td>' + esc(t[2]) + '</td></tr>'; }).join('') + '</tbody></table></div></section>' +
      '<section class="jcard"><h2>' + ic('utensils') + 'MCP 도구 (hansik-menu ' + esc(D.mcp) + ')</h2><div class="tw"><table><tbody>' +
      tools.map(function (t) { return '<tr><td><code>' + t[0] + '</code></td><td>' + esc(t[1]) + '</td></tr>'; }).join('') + '</tbody></table></div>' +
      '<p class="hint">' + ic('info') + '<span>도구는 바깥 API·주소를 부르지 않고, 같은 입력에 같은 결과를 냅니다. 주문 접수·결제·메시지 발송은 하지 않습니다.</span></p></section>' +
      '<section class="jcard"><h2>' + ic('file') + '이 화면의 자료</h2>' +
      '<p>답 글은 <a href="' + D.repo + '/tree/main/docs/runs" target="_blank" rel="noopener">docs/runs</a> 의 Playground 기록 두 개(2026-12-12 09:12~09:25)에서 글자 그대로 가져왔습니다. <code>tools/build_web_data.py</code> 가 기록을 읽어 <code>data.js</code> 를 만들면서 주문 금액과 나눠 내기 합, 메뉴 카드 표시가 답 글과 맞는지 검사합니다.</p>' +
      '<p><a href="' + D.repo + '" target="_blank" rel="noopener">' + ic('github') + ' 소스 코드</a></p></section>' +
      '</div>';
  }

  // ---------------------------------------------------------------- 그리기와 클릭
  var VIEWS = { tablet: tablet, staff: staff, owner: owner, judge: judge };
  function render() {
    app.innerHTML = VIEWS[S.view]();
    document.querySelectorAll('.tabs a').forEach(function (a) { a.classList.toggle('on', a.getAttribute('data-view') === S.view); });
    document.getElementById('ver').textContent = D.agent;
  }
  function fromHash() {
    var h = (location.hash || '#tablet').slice(1);
    S.view = VIEWS[h] ? h : 'tablet';
    render();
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
    else if (b.dataset.go) { location.hash = '#' + b.dataset.go; window.scrollTo(0, 0); }
    else if (b.dataset.copy) {
      var t = document.getElementById(b.dataset.copy).textContent;
      if (navigator.clipboard) navigator.clipboard.writeText(t).then(function () { b.lastChild.textContent = '복사함'; });
    }
  });
  window.addEventListener('hashchange', fromHash);
  fromHash();
})();

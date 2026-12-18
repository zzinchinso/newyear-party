/**
 * Mysterious New Year Party — 대기 신청서 받는 곳
 *
 * 하는 일
 *   1. 홈페이지가 보낸 신청서를 '홈페이지 응답' 시트에 한 줄 덧붙입니다.
 *      시트가 비어 있으면 첫 줄에 제목부터 깔아줍니다.
 *   2. 사진(최대 5장)을 드라이브 폴더에 올리고, 링크를 '개인 사진/셀카' 칸에
 *      줄바꿈으로 이어 붙입니다.
 *
 * 배포하는 법
 *   배포 → 새 배포 → 유형 '웹 앱'
 *   실행 계정: 나,  액세스 권한: 모든 사용자
 *   만들어진 /exec 주소를 index.html 의 endpoint 에 넣으면 끝입니다.
 *   코드를 고친 뒤에는 '배포 관리 → 수정 → 새 버전'으로 올려야 반영됩니다.
 *
 * 처음 한 번은 함수 목록에서 setup 을 골라 실행하세요. 내 드라이브에
 * '신년회 파티 대기 신청(응답)' 스프레드시트를 만들고, 실행 로그에 주소를 남깁니다.
 * 이미 쓰던 스프레드시트에 받고 싶으면 SHEET_ID 에 그 ID 를 넣으면 됩니다.
 */

var SHEET_ID    = '';   // 비워 두면 setup 이 만든 스프레드시트를 씁니다
var BOOK_TITLE  = '신년회 파티 대기 신청(응답)';
var SHEET_NAME  = '홈페이지 응답';
var PHOTO_FOLDER = '신년회 파티 대기 신청 사진';

function setup() {
  var b = book();
  writeHeaderIfEmpty(getSheet());
  Logger.log('스프레드시트: ' + b.getUrl());
}

/**
 * A~N 열 순서. 구글 폼이 쓰는 '설문지 응답 시트1'과 순서가 같아서
 * 두 시트 사이에 줄을 복사해도 칸이 어긋나지 않습니다.
 * 문항을 더하거나 빼려면 여기와 index.html, app.js 를 같이 고쳐주세요.
 */
var COLUMNS = [
  ['타임스탬프',       function (d, stamp) { return stamp; }],
  ['성함',             function (d) { return d.name; }],
  ['성별',             function (d) { return d.gender; }],
  ['키',               function (d) { return d.height; }],
  ['나이',             function (d) { return d.age; }],
  ['하시는 일',        function (d) { return d.job; }],
  ['최종 학력',        function (d) { return d.edu; }],
  ['자기소개 및 이상형', function (d) { return d.about; }],
  ['MBTI',             function (d) { return d.mbti; }],
  ['핸드폰 번호',      function (d) { return d.phone; }],
  ['인스타그램 아이디', function (d) { return d.insta; }],
  ['개인 사진/셀카',   function (d, s, photoUrl) { return photoUrl; }],
  ['추천인 핸드폰 번호', function (d) { return d.referrer; }],
  ['알게 된 경로',     function (d) { return d.source; }],
  ['입금여부',         function () { return ''; }],
  ['확정 문자',        function () { return ''; }]
];

function doGet() {
  return json({ ok: true, service: '신년회 파티 대기 신청서', sheet: SHEET_NAME });
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  try {
    lock.waitLock(25000);
  } catch (err) {
    return json({ ok: false, error: 'busy' });
  }

  try {
    if (!e || !e.postData || !e.postData.contents) {
      return json({ ok: false, error: 'empty body' });
    }

    var d = JSON.parse(e.postData.contents);

    var name  = trim(d.name);
    var phone = trim(d.phone);
    if (!name || !phone) {
      return json({ ok: false, error: 'name and phone are required' });
    }

    var clean = {
      name:     name,
      gender:   trim(d.gender),
      height:   trim(d.height),
      age:      trim(d.age),
      job:      trim(d.job),
      edu:      trim(d.edu),
      about:    trim(d.about, 4000),
      mbti:     trim(d.mbti, 8).toUpperCase(),
      phone:    phone,
      insta:    trim(d.insta).replace(/^@+/, ''),
      referrer: trim(d.referrer),
      source:   trim(d.source)
    };

    // 여러 장을 받습니다. 예전 형태(photo 하나)도 그대로 받아줍니다.
    var shots = [];
    if (d.photos && d.photos.length) shots = d.photos;
    else if (d.photo && d.photo.dataURL) shots = [d.photo];

    var links = [];
    for (var i = 0; i < shots.length && i < 5; i++) {
      var url = savePhoto(shots[i], clean, i + 1);
      if (url) links.push(url);
    }
    var photoUrl = links.join('\n');

    var sheet = getSheet();
    writeHeaderIfEmpty(sheet);

    var stamp = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy. M. d a h:mm:ss');
    var row = COLUMNS.map(function (col) { return col[1](clean, stamp, photoUrl); });
    sheet.appendRow(row);

    return json({ ok: true, row: sheet.getLastRow() });

  } catch (err) {
    return json({ ok: false, error: String(err && err.message || err) });
  } finally {
    lock.releaseLock();
  }
}

/* ── 돕는 함수들 ──────────────────────────────────────────── */

function bookId() {
  if (SHEET_ID) return SHEET_ID;
  var props = PropertiesService.getScriptProperties();
  var id = props.getProperty('BOOK_ID');
  if (id) {
    try { SpreadsheetApp.openById(id); return id; } catch (e) { /* 지워졌으면 새로 만듭니다 */ }
  }
  var b = SpreadsheetApp.create(BOOK_TITLE);
  b.getSheets()[0].setName(SHEET_NAME);
  props.setProperty('BOOK_ID', b.getId());
  return b.getId();
}

function book() {
  return SpreadsheetApp.openById(bookId());
}

function getSheet() {
  var sheet = book().getSheetByName(SHEET_NAME);
  if (!sheet) throw new Error('시트를 찾지 못했습니다: ' + SHEET_NAME);
  return sheet;
}

/** 시트가 비어 있으면 첫 줄에 제목을 깔아줍니다. 이미 있으면 건드리지 않습니다. */
function writeHeaderIfEmpty(sheet) {
  if (sheet.getLastRow() > 0) return;

  var head = COLUMNS.map(function (col) { return col[0]; });
  sheet.getRange(1, 1, 1, head.length)
       .setValues([head])
       .setFontWeight('bold')
       .setBackground('#FAE5DF');
  sheet.setFrozenRows(1);
}

function trim(v, max) {
  var s = (v === null || v === undefined) ? '' : String(v).trim();
  return max ? s.slice(0, max) : s.slice(0, 500);
}

function savePhoto(photo, person, nth) {
  var m = /^data:([^;,]+)?(?:;base64)?,(.*)$/.exec(photo.dataURL || '');
  if (!m) return '';

  var type = photo.type || m[1] || 'image/jpeg';
  var ext  = type.indexOf('png') >= 0 ? 'png'
           : type.indexOf('webp') >= 0 ? 'webp'
           : type.indexOf('heic') >= 0 ? 'heic'
           : 'jpg';

  var bytes = Utilities.base64Decode(m[2]);
  var stamp = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyyMMdd-HHmmss');
  var safe  = (person.name || 'no-name').replace(/[\\\/:*?"<>|]/g, '');
  var tail = (nth && nth > 1) ? '_' + nth : '';
  var fileName = safe + '_' + (person.gender || '') + '_' + stamp + tail + '.' + ext;

  var blob = Utilities.newBlob(bytes, type, fileName);
  var file = photoFolder().createFile(blob);
  return file.getUrl();
}

function photoFolder() {
  var parents = DriveApp.getFileById(bookId()).getParents();
  var home = parents.hasNext() ? parents.next() : DriveApp.getRootFolder();

  var found = home.getFoldersByName(PHOTO_FOLDER);
  return found.hasNext() ? found.next() : home.createFolder(PHOTO_FOLDER);
}

function json(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

/* 편집기에서 한 번 눌러 권한을 내주고 동작을 확인할 때 씁니다. */
function 테스트로_한줄_넣어보기() {
  var out = doPost({ postData: { contents: JSON.stringify({
    name: '테스트', gender: '여자', height: '165cm', age: '97년생',
    job: '테스트', edu: '테스트대 테스트학과', about: '테스트 신청서입니다. 확인 후 지워주세요.',
    mbti: 'ENFP', phone: '010-0000-0000', insta: '', referrer: '', source: '인스타그램'
  }) } });
  Logger.log(out.getContent());
}

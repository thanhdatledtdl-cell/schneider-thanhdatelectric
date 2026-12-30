/**
 * Schneider - Thành Đạt Electric: menu đẩy tay từ Google Sheet lên GitHub Pages.
 * Thanh chỉ bấm menu. Token GitHub lưu trong Script Properties (GITHUB_TOKEN),
 * KHÔNG ghi token vào code hay Sheet.
 * Cấu hình repo đọc từ tab CONFIG (khoa/gia_tri): GITHUB_OWNER, GITHUB_REPO, GITHUB_BRANCH.
 */

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('Đẩy web Schneider')
    .addItem('1. Kiểm tra dữ liệu', 'kiemTraDuLieu')
    .addItem('2. Đẩy web lên GitHub', 'dayWebLenGitHub')
    .addItem('3. Xuất sitemap', 'xuatSitemap')
    .addToUi();
}

function docBang_(tenTab) {
  var sh = SpreadsheetApp.getActive().getSheetByName(tenTab);
  if (!sh) throw new Error('Thiếu tab ' + tenTab);
  var values = sh.getDataRange().getValues();
  var header = values[0];
  return values.slice(1).filter(function (r) { return r.join('').trim() !== ''; })
    .map(function (r) {
      var o = {};
      header.forEach(function (h, i) { o[h] = r[i]; });
      return o;
    });
}

function docConfig_() {
  var cfg = {};
  docBang_('CONFIG').forEach(function (r) { cfg[r.Khoa] = r.Gia_tri; });
  return cfg;
}

function ghiLog_(hanhDong, ketQua, chiTiet) {
  var ss = SpreadsheetApp.getActive();
  var sh = ss.getSheetByName('LOG') || ss.insertSheet('LOG');
  if (sh.getLastRow() === 0) sh.appendRow(['Thoi_gian', 'Hanh_dong', 'Ket_qua', 'Chi_tiet']);
  sh.appendRow([new Date(), hanhDong, ketQua, chiTiet]);
}

function kiemTraDuLieu() {
  var loi = [];
  var sp = docBang_('SAN_PHAM');
  var bv = docBang_('BAI_VIET');
  var slugs = {};
  sp.forEach(function (p, i) {
    if (!p.Ma_hang) loi.push('SAN_PHAM dòng ' + (i + 2) + ': thiếu Ma_hang');
    if (!p.Ten_san_pham) loi.push('SAN_PHAM dòng ' + (i + 2) + ': thiếu Ten_san_pham');
    if (p.Trang_thai === 'Dang' && !p.Anh_chinh) loi.push('SAN_PHAM ' + p.Ma_hang + ': đang đăng nhưng thiếu Anh_chinh');
    if (slugs[p.Slug]) loi.push('Trùng slug sản phẩm: ' + p.Slug);
    slugs[p.Slug] = true;
  });
  bv.forEach(function (a, i) {
    if (!a.Tieu_de) loi.push('BAI_VIET dòng ' + (i + 2) + ': thiếu Tieu_de');
    if (slugs[a.Slug]) loi.push('Trùng slug bài viết: ' + a.Slug);
    slugs[a.Slug] = true;
  });
  var msg = loi.length ? ('Có ' + loi.length + ' lỗi:\n' + loi.slice(0, 30).join('\n'))
                       : ('Dữ liệu đạt: ' + sp.length + ' sản phẩm, ' + bv.length + ' bài viết.');
  ghiLog_('Kiểm tra dữ liệu', loi.length ? 'LOI' : 'OK', msg);
  SpreadsheetApp.getUi().alert(msg);
  return loi.length === 0;
}

function dayFileGitHub_(cfg, token, path, noiDung) {
  var url = 'https://api.github.com/repos/' + cfg.GITHUB_OWNER + '/' + (cfg.GITHUB_REPO_NAME || cfg.GITHUB_REPO) +
            '/contents/' + path;
  var headers = { Authorization: 'Bearer ' + token, Accept: 'application/vnd.github+json' };
  var sha = null;
  var get = UrlFetchApp.fetch(url + '?ref=' + (cfg.GITHUB_BRANCH || 'main'),
    { headers: headers, muteHttpExceptions: true });
  if (get.getResponseCode() === 200) sha = JSON.parse(get.getContentText()).sha;
  var payload = {
    message: 'Cap nhat ' + path + ' tu Sheet Schneider',
    content: Utilities.base64Encode(noiDung, Utilities.Charset.UTF_8),
    branch: cfg.GITHUB_BRANCH || 'main'
  };
  if (sha) payload.sha = sha;
  var res = UrlFetchApp.fetch(url, {
    method: 'put', headers: headers, contentType: 'application/json',
    payload: JSON.stringify(payload), muteHttpExceptions: true
  });
  if (res.getResponseCode() >= 300) {
    throw new Error('Đẩy ' + path + ' lỗi ' + res.getResponseCode() + ': ' + res.getContentText().slice(0, 300));
  }
}

function dayWebLenGitHub() {
  if (!kiemTraDuLieu()) return;
  var cfg = docConfig_();
  var token = PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN');
  if (!token) {
    SpreadsheetApp.getUi().alert('Chưa có GITHUB_TOKEN trong Script Properties. Xem HUONG-DAN.md bước cài đặt một lần.');
    return;
  }
  var data = {
    san_pham: docBang_('SAN_PHAM'),
    bai_viet: docBang_('BAI_VIET'),
    danh_muc: docBang_('DANH_MUC'),
    cap_nhat: new Date().toISOString()
  };
  try {
    dayFileGitHub_(cfg, token, 'data.json', JSON.stringify(data, null, 2));
    dayFileGitHub_(cfg, token, 'sitemap.xml', taoSitemap_());
    ghiLog_('Đẩy web lên GitHub', 'OK', data.san_pham.length + ' SP, ' + data.bai_viet.length + ' bài');
    SpreadsheetApp.getUi().alert('Đã đẩy data.json + sitemap.xml lên GitHub. GitHub Pages sẽ cập nhật sau ít phút.');
  } catch (e) {
    ghiLog_('Đẩy web lên GitHub', 'LOI', String(e));
    SpreadsheetApp.getUi().alert('Đẩy lỗi: ' + e.message);
  }
}

function taoSitemap_() {
  var base = 'https://schneider.thanhdatelectric.com';
  var urls = [base + '/', base + '/san-pham/', base + '/bai-viet/', base + '/lien-he/'];
  docBang_('DANH_MUC').forEach(function (c) { urls.push(base + '/danh-muc/' + c.Slug + '/'); });
  docBang_('SAN_PHAM').forEach(function (p) {
    if (p.Trang_thai === 'Dang') urls.push(base + '/san-pham/' + p.Slug + '/');
  });
  docBang_('BAI_VIET').forEach(function (a) {
    if (a.Trang_thai === 'Dang') urls.push(base + '/bai-viet/' + a.Slug + '/');
  });
  var seen = {}, out = [];
  urls.forEach(function (u) { if (!seen[u]) { seen[u] = true; out.push(u); } });
  return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    out.map(function (u) { return '<url><loc>' + u + '</loc></url>'; }).join('\n') + '\n</urlset>\n';
}

function xuatSitemap() {
  var xml = taoSitemap_();
  ghiLog_('Xuất sitemap', 'OK', (xml.match(/<url>/g) || []).length + ' URL');
  SpreadsheetApp.getUi().alert('Sitemap có ' + (xml.match(/<url>/g) || []).length +
    ' URL. Bấm "Đẩy web lên GitHub" để đưa sitemap.xml lên repo.');
}

function slugify_(s) {
  return String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/đ/g, 'd').replace(/Đ/g, 'D').toLowerCase()
    .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
}

function jsonOut_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}


function githubHealth_() {
  var repo = 'thanhdatledtdl-cell/schneider-thanhdatelectric';
  try {
    var r = UrlFetchApp.fetch('https://api.github.com/repos/' + repo + '/commits/main', {muteHttpExceptions:true, headers:{'User-Agent':'ThanhDatElectric-App'}});
    var data = JSON.parse(r.getContentText() || '{}');
    var ngay = data.commit && data.commit.author && data.commit.author.date;
    var tuoiNgay = ngay ? Math.floor((Date.now() - new Date(ngay).getTime()) / 86400000) : 999;
    var mau = tuoiNgay <= 40 ? 'xanh' : (tuoiNgay <= 55 ? 'vang' : 'do');
    return {ok:true, action:'githubHealth', repo:repo, commit_cuoi:ngay, tuoi_ngay:tuoiNgay, mau:mau,
      thong_diep: mau==='xanh' ? 'GitHub on, workflow giu nhip moi thu Hai 05:00.' : 'Can commit giu nhip som.'};
  } catch (err) { return {ok:false, action:'githubHealth', repo:repo, mau:'do', error:String(err && err.message || err)}; }
}

function doGet(e) {
  if (e && e.parameter && e.parameter.action === 'githubHealth') return jsonOut_(githubHealth_());
  return jsonOut_({ ok: true, app: 'WEB_SCHNEIDER_THANHDATELECTRIC_APP', message: 'API san sang, dung POST kem PIN.' });
}

function doPost(e) {
  try {
    var body = JSON.parse(e.postData.contents || '{}');
    var pin = PropertiesService.getScriptProperties().getProperty('APP_PIN');
    if (!pin) return jsonOut_({ ok: false, error: 'Chua dat APP_PIN trong Script Properties.' });
    if (String(body.pin || '') !== String(pin)) return jsonOut_({ ok: false, error: 'Sai ma PIN.' });
    var ss = SpreadsheetApp.getActive();
    if (body.action === 'githubHealth') return jsonOut_(githubHealth_());
    if (body.action === 'status') {
      return jsonOut_({ ok: true, san_pham: docBang_('SAN_PHAM').length,
        bai_viet: docBang_('BAI_VIET').length, danh_muc: docBang_('DANH_MUC').length });
    }
    if (body.action === 'addProduct') {
      if (!body.ma_hang || !body.ten || !body.anh) return jsonOut_({ ok: false, error: 'Thieu ma hang, ten hoac link anh.' });
      var maTdl = 'TDL-SE-' + String(body.ma_hang).trim().toUpperCase();
      var slug = slugify_(body.ten);
      ss.getSheetByName('SAN_PHAM').appendRow([maTdl, body.ma_hang, body.ten, body.danh_muc || '', '',
        body.gia || '', '', '', body.anh, '', body.ten, '', 'https://www.se.com/vn/vi/product/' + body.ma_hang + '/',
        'Nhap', '', slug, '', '', '']);
      ghiLog_('App them san pham', 'OK', maTdl);
      return jsonOut_({ ok: true, ma_tdl: maTdl, slug: slug });
    }
    if (body.action === 'addArticle') {
      if (!body.tieu_de) return jsonOut_({ ok: false, error: 'Thieu tieu de bai.' });
      var slugBai = slugify_(body.tieu_de);
      ss.getSheetByName('BAI_VIET').appendRow([slugBai, body.tieu_de, body.danh_muc || '', body.mo_ta || '',
        '', body.anh || '', body.tieu_de, '', 'Nhap', '', '', '', '']);
      ghiLog_('App them bai viet', 'OK', slugBai);
      return jsonOut_({ ok: true, slug: slugBai });
    }
    return jsonOut_({ ok: false, error: 'Action khong hop le.' });
  } catch (err) {
    return jsonOut_({ ok: false, error: String(err && err.message || err) });
  }
}

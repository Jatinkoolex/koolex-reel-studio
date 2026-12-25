// Koolex reel sync (v5). Every hour: copies approved reels into "Buffer Upload - Version B Reels"
// and moves rejected ones (listed in remove.txt) to the Drive trash.
// Setup: paste this, Ctrl+S, choose "setup", click Run once (Allow if asked).
var FOLDER_ID = '1O_o49B5nRCM-rSPWE1e5PRwSaqNgtVqx';
var RAW = 'https://raw.githubusercontent.com/Jatinkoolex/koolex-reel-studio/media/creators/';

function setup() {
  ScriptApp.getProjectTriggers().forEach(function (t) { ScriptApp.deleteTrigger(t); });
  ScriptApp.newTrigger('syncReels').timeBased().everyHours(1).create();
  syncReels();
}

function lines(name) {
  try {
    return UrlFetchApp.fetch(RAW + name + '?t=' + Date.now()).getContentText().split('\n')
      .map(function (n) { return n.trim(); }).filter(function (n) { return n; });
  } catch (e) { return []; }
}

function syncReels() {
  var folder = DriveApp.getFolderById(FOLDER_ID);
  lines('remove.txt').forEach(function (n) {
    var it = folder.getFilesByName(n);
    while (it.hasNext()) { var f = it.next(); if (!f.isTrashed()) f.setTrashed(true); }
  });
  var start = Date.now();
  lines('list.txt').forEach(function (n) {
    if (!/\.mp4$/.test(n) || Date.now() - start > 4 * 60 * 1000) return;
    var it = folder.getFilesByName(n), have = false;
    while (it.hasNext()) { if (!it.next().isTrashed()) have = true; }
    if (have) return;
    folder.createFile(UrlFetchApp.fetch(RAW + encodeURIComponent(n)).getBlob().setName(n).setContentType('video/mp4'));
  });
}

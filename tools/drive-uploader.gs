// Koolex reel sync. Every hour it copies new reels (C23 onwards) from the reel machine into
// "Buffer Upload - Version B Reels". Setup: paste this, press Ctrl+S, choose "setup" and click Run once, then Allow.
var FOLDER_ID = '1O_o49B5nRCM-rSPWE1e5PRwSaqNgtVqx';
var RAW = 'https://raw.githubusercontent.com/Jatinkoolex/koolex-reel-studio/media/creators/';

function setup() {
  ScriptApp.getProjectTriggers().forEach(function (t) { ScriptApp.deleteTrigger(t); });
  ScriptApp.newTrigger('syncReels').timeBased().everyHours(1).create();
  syncReels();
}

function syncReels() {
  var folder = DriveApp.getFolderById(FOLDER_ID);
  var names = UrlFetchApp.fetch(RAW + 'list.txt?t=' + Date.now()).getContentText().split('\n');
  var items = names.map(function (n) { n = n.trim(); return {name: n, download_url: RAW + encodeURIComponent(n)}; });
  var start = Date.now(), done = 0;
  items.forEach(function (it) {
    var m = /^C(\d+)-.*\.mp4$/.exec(it.name);
    if (!m || Number(m[1]) < 23) return;
    if (Date.now() - start > 4 * 60 * 1000) return;          // stay inside Google's time limit, rest next hour
    if (folder.getFilesByName(it.name).hasNext()) return;
    var blob = UrlFetchApp.fetch(it.download_url).getBlob().setName(it.name).setContentType('video/mp4');
    folder.createFile(blob);
    done++;
  });
  Logger.log('copied ' + done + ' new reels');
}

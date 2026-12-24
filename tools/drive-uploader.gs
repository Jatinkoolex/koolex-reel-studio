// Koolex reel uploader (v3). Saves each reel straight into "Buffer Upload - Version B Reels".
// Reels arrive in small parts and are joined here.
// Deploy > Manage deployments > pencil > Version: New version > Deploy (the URL stays the same).
var FOLDER_ID = '1O_o49B5nRCM-rSPWE1e5PRwSaqNgtVqx';

function out(o) { return ContentService.createTextOutput(JSON.stringify(o)); }

function doPost(e) {
  var req = JSON.parse(e.postData.contents);
  var name = String(req.name || 'reel.mp4').replace(/[^A-Za-z0-9 ._-]/g, '');
  var folder = DriveApp.getFolderById(FOLDER_ID);
  if (folder.getFilesByName(name).hasNext()) return out({exists: true});
  if (!req.data) return out({ready: true});
  var n = Number(req.n || 1), i = Number(req.i || 0), tag = '.part-' + req.up + '-';
  if (n === 1) {
    var f1 = folder.createFile(Utilities.newBlob(Utilities.base64Decode(req.data), 'video/mp4', name));
    return out({saved: true, id: f1.getId()});
  }
  folder.createFile(Utilities.newBlob(Utilities.base64Decode(req.data), 'application/octet-stream', name + tag + i));
  if (i < n - 1) return out({got: i});
  var bytes = [];
  for (var k = 0; k < n; k++) {
    var it = folder.getFilesByName(name + tag + k);
    if (!it.hasNext()) return out({error: 'missing part ' + k});
    var pf = it.next();
    bytes = bytes.concat(pf.getBlob().getBytes());
    pf.setTrashed(true);
  }
  var f = folder.createFile(Utilities.newBlob(bytes, 'video/mp4', name));
  return out({saved: true, id: f.getId()});
}

function doGet() { return out({ok: DriveApp.getFolderById(FOLDER_ID).getName()}); }

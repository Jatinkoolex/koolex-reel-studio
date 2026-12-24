// Koolex reel uploader (v2). Saves each reel straight into "Buffer Upload - Version B Reels".
// Deploy > Manage deployments > pencil > Version: New version > Deploy (the URL stays the same).
var FOLDER_ID = '1O_o49B5nRCM-rSPWE1e5PRwSaqNgtVqx';

function doPost(e) {
  var req = JSON.parse(e.postData.contents);
  var name = String(req.name || 'reel.mp4').replace(/[^A-Za-z0-9 ._-]/g, '');
  var folder = DriveApp.getFolderById(FOLDER_ID);
  if (folder.getFilesByName(name).hasNext()) {
    return ContentService.createTextOutput(JSON.stringify({exists: true}));
  }
  if (!req.data) {
    return ContentService.createTextOutput(JSON.stringify({ready: true}));
  }
  var blob = Utilities.newBlob(Utilities.base64Decode(req.data), 'video/mp4', name);
  var f = folder.createFile(blob);
  return ContentService.createTextOutput(JSON.stringify({saved: true, id: f.getId()}));
}

function doGet() {
  return ContentService.createTextOutput('ok ' + DriveApp.getFolderById(FOLDER_ID).getName());
}

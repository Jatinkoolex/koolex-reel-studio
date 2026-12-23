// Koolex reel uploader. Paste this whole file into a new Google Apps Script project
// (script.google.com, signed in as koolex.owner@gmail.com), then Deploy > New deployment > Web app,
// Execute as: Me, Who has access: Anyone. Copy the web app URL into the GitHub secret DRIVE_UPLOAD_URL.
// It only opens an upload into the "Buffer Upload - Version B Reels" folder. It cannot read or delete anything.

var FOLDER_ID = '1O_o49B5nRCM-rSPWE1e5PRwSaqNgtVqx';

function doPost(e) {
  var req = JSON.parse(e.postData.contents);
  var name = String(req.name || 'reel.mp4').replace(/[^A-Za-z0-9 ._-]/g, '');
  var folder = DriveApp.getFolderById(FOLDER_ID);          // also gives this script its Drive permission
  var existing = folder.getFilesByName(name);
  if (existing.hasNext()) {
    return ContentService.createTextOutput(JSON.stringify({exists: true}));
  }
  var res = UrlFetchApp.fetch('https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable', {
    method: 'post',
    contentType: 'application/json; charset=UTF-8',
    headers: {Authorization: 'Bearer ' + ScriptApp.getOAuthToken(), 'X-Upload-Content-Type': 'video/mp4'},
    payload: JSON.stringify({name: name, parents: [FOLDER_ID], mimeType: 'video/mp4'}),
    muteHttpExceptions: true
  });
  var h = res.getHeaders();
  return ContentService.createTextOutput(JSON.stringify({session: h.Location || h.location || '', code: res.getResponseCode()}));
}

function doGet() {
  return ContentService.createTextOutput('ok ' + DriveApp.getFolderById(FOLDER_ID).getName());
}

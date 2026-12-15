// Plumb Pro HQ — field reference lead capture
// STANDALONE Apps Script project "Plumb Pro HQ Lead Capture" (script.google.com),
// owned by funstuff.smith@gmail.com. Opens the subscriber spreadsheet by ID.
// Receives the email form POST from plumbprohq.com/field-reference/,
// logs the signup, emails the PDF via Gmail (MailApp), and redirects
// the visitor to the thank-you page.

var SPREADSHEET_ID = '1fXaqX8M8X8CMgDF43sXuFjkMM5rLw32k9ziTHqKDQpI';
var PDF_FILE_ID = '1UQAbNLL8gO0S1u2ZS5-NvgXtakOJOjxD';
var SHEET_NAME = 'Subscribers';
var THANKS_URL = 'https://plumbprohq.com/field-reference/thanks/';

// Run once from the editor after pasting: names the spreadsheet,
// renames the tab, and writes the header row.
function setupSheet() {
  DriveApp.getFileById(SPREADSHEET_ID).setName('Plumb Pro HQ Subscribers');
  var ss = SpreadsheetApp.openById(SPREADSHEET_ID);
  var sheet = ss.getSheets()[0];
  sheet.setName(SHEET_NAME);
  sheet.getRange('A1:B1').setValues([['Timestamp', 'Email']]);
  sheet.setFrozenRows(1);
}

function doPost(e) {
  var email = (e && e.parameter && e.parameter.email) ? String(e.parameter.email).trim() : '';
  var ok = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
  if (ok) {
    try {
      var ss = SpreadsheetApp.openById(SPREADSHEET_ID);
      var sheet = ss.getSheetByName(SHEET_NAME) || ss.getSheets()[0];
      sheet.appendRow([new Date(), email]);
      var pdf = DriveApp.getFileById(PDF_FILE_ID);
      MailApp.sendEmail({
        to: email,
        subject: 'Your Plumber\u2019s Field Reference Sheet \u2014 Plumb Pro HQ',
        body: 'Hi,\n\nThanks for signing up at Plumb Pro HQ. Your free one-page Plumber\u2019s Field Reference Sheet is attached \u2014 print it and keep it in the truck.\n\nIt covers drain pitch (1/4 in. per foot for pipe 3 in. and under, 1/8 in. per foot on 4 in. and larger), rough-in dimensions, water heater notes, supply pressures, pipe materials and joining, safety reminders, and quick numbers for the job.\n\nMore calculators and cost guides: https://plumbprohq.com/\n\n\u2014 Morgan Hill, Plumb Pro HQ\n\nYou received this because you asked for the sheet at plumbprohq.com. This is a one-time delivery \u2014 you are not on a mailing list.',
        attachments: [pdf.getBlob()],
        name: 'Plumb Pro HQ'
      });
    } catch (err) {
      // If delivery hiccups, the visitor still reaches the thanks page;
      // the signup row (if written) stays in the sheet for a manual resend.
    }
  }
  var html = '<!DOCTYPE html><html><head><meta charset="utf-8">' +
    '<script>window.top.location.replace("' + THANKS_URL + '");</script>' +
    '</head><body>One moment \u2014 <a href="' + THANKS_URL + '">continue</a>.</body></html>';
  return HtmlService.createHtmlOutput(html)
    .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);
}

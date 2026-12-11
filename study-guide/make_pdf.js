// Prints an HTML file to a paginated A4 PDF with WebKit (Safari's engine).
// Usage: osascript -l JavaScript make_pdf.js /abs/path/print.html /abs/path/out.pdf
ObjC.import('Cocoa');
ObjC.import('WebKit');
function run(argv) {
  const input = $.NSURL.fileURLWithPath(argv[0]);
  const out = $.NSURL.fileURLWithPath(argv[1]);
  $.NSApplication.sharedApplication;
  const frame = $.NSMakeRect(0, 0, 794, 1123);
  const wv = $.WebView.alloc.initWithFrameFrameNameGroupName(frame, $(), $());
  const win = $.NSWindow.alloc.initWithContentRectStyleMaskBackingDefer(frame, 0, 2, false);
  win.contentView = wv;
  wv.mainFrame.loadRequest($.NSURLRequest.requestWithURL(input));
  const rl = $.NSRunLoop.currentRunLoop;
  // wait until loaded, and at least 3 s so web fonts can arrive (max 30 s)
  for (let t = 0; (wv.isLoading || t < 30) && t < 300; t++)
    rl.runUntilDate($.NSDate.dateWithTimeIntervalSinceNow(0.1));
  const info = $.NSPrintInfo.alloc.init;
  info.paperSize = $.NSMakeSize(595.28, 841.89);          // A4 in points
  info.topMargin = 34; info.bottomMargin = 34; info.leftMargin = 34; info.rightMargin = 34;
  info.horizontalPagination = 1;                          // fit to page width
  info.verticalPagination = 0;                            // automatic page breaks
  info.jobDisposition = $.NSPrintSaveJob;
  info.dictionary.setObjectForKey(out, $.NSPrintJobSavingURL);
  const op = $.NSPrintOperation.printOperationWithViewPrintInfo(wv.mainFrame.frameView.documentView, info);
  op.showsPrintPanel = false;
  op.showsProgressPanel = false;
  return op.runOperation ? "wrote " + argv[1] : "print failed";
}

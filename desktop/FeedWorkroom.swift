import AppKit
import WebKit

struct Configuration: Decodable {
    let root: String
    let python: String
    let thread: String
}

final class Workroom: NSObject, NSApplicationDelegate, NSWindowDelegate, WKNavigationDelegate,
    WKUIDelegate, WKDownloadDelegate, WKScriptMessageHandlerWithReply {
    let config: Configuration
    let site: URL
    let catalog: URL
    private var window: NSWindow!
    private var web: WKWebView!
    private var closing = false
    private var sending = false
    private var writing = false
    private var download: WKDownload?
    private var destination: (stage: URL, final: URL, signature: String?)?

    init(_ config: Configuration) {
        self.config = config
        site = URL(fileURLWithPath: config.root, isDirectory: true).appendingPathComponent(".desktop/site", isDirectory: true)
        catalog = site.appendingPathComponent("피드-템플릿-도감.html")
    }

    func applicationDidFinishLaunching(_ notification: Notification) {
        let controller = WKUserContentController()
        controller.addScriptMessageHandler(self, contentWorld: .page, name: "feedDevelopment")
        controller.addScriptMessageHandler(self, contentWorld: .page, name: "feedWriter")
        let preferences = WKWebViewConfiguration()
        preferences.userContentController = controller
        web = WKWebView(frame: .zero, configuration: preferences)
        web.uiDelegate = self
        web.navigationDelegate = self
        window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 1220, height: 820),
                          styleMask: [.titled, .closable, .miniaturizable, .resizable], backing: .buffered, defer: false)
        window.title = "브리딩 피드 작업실"
        window.minSize = NSSize(width: 680, height: 500)
        window.delegate = self
        window.contentView = web
        window.setFrameAutosaveName("FeedWorkroom")
        window.center()
        window.makeKeyAndOrderFront(nil)
        installMenu()
        NSApp.activate(ignoringOtherApps: true)
        loadCatalog()
    }

    private func installMenu() {
        let menu = NSMenu()
        let app = NSMenu(title: "브리딩 피드 작업실")
        app.addItem(withTitle: "작업실 종료", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        let edit = NSMenu(title: "편집")
        for (title, action, key) in [("실행 취소", "undo:", "z"), ("오려두기", "cut:", "x"),
                                      ("복사", "copy:", "c"), ("붙여넣기", "paste:", "v"), ("전체 선택", "selectAll:", "a")] {
            edit.addItem(withTitle: title, action: Selector(action), keyEquivalent: key)
        }
        let view = NSMenu(title: "보기")
        view.addItem(withTitle: "새로고침", action: #selector(refresh), keyEquivalent: "r").target = self
        view.addItem(withTitle: "작업실 처음으로", action: #selector(home), keyEquivalent: "1").target = self
        view.addItem(withTitle: "작업 대화 열기", action: #selector(openChat), keyEquivalent: "").target = self
        for submenu in [app, edit, view] {
            let item = NSMenuItem()
            item.submenu = submenu
            menu.addItem(item)
        }
        NSApp.mainMenu = menu
    }

    private func loadCatalog(card: String = "") {
        var url = URLComponents(url: catalog, resolvingAgainstBaseURL: false)!
        if !card.isEmpty { url.queryItems = [URLQueryItem(name: "detail", value: card)] }
        web.loadFileURL(url.url ?? catalog, allowingReadAccessTo: site)
    }

    private func show(_ message: String) {
        let alert = NSAlert()
        alert.messageText = message
        alert.beginSheetModal(for: window)
    }

    private func safeTransition(_ action: @escaping (String) -> Void) {
        web.evaluateJavaScript("[Boolean(window.feedHasUnsavedWork?.()), window.feedOpenCard?.() || '']") { value, error in
            let state = value as? [Any]
            if self.download != nil || error != nil || state?.first as? Bool == true {
                self.show("편집 내용을 저장하거나 편집 창을 닫은 뒤 다시 시도해 주세요.")
                return
            }
            action(state?.last as? String ?? "")
        }
    }

    @objc private func refresh() { safeTransition { self.loadCatalog(card: $0) } }
    @objc private func home() { safeTransition { _ in self.loadCatalog() } }
    @objc private func openChat() {
        guard let url = URL(string: "codex://threads/\(config.thread)"), NSWorkspace.shared.open(url) else {
            show("연결된 작업 대화를 열 수 없어요.")
            return
        }
    }

    func windowShouldClose(_ sender: NSWindow) -> Bool { NSApp.terminate(nil); return false }

    func applicationShouldTerminate(_ sender: NSApplication) -> NSApplication.TerminateReply {
        if closing { return .terminateCancel }
        closing = true
        DispatchQueue.main.async {
            if self.download != nil {
                self.show("파일 저장을 마친 뒤 닫아 주세요.")
                self.endClose(false)
                return
            }
            self.web.evaluateJavaScript("Boolean(window.feedHasUnsavedWork?.())") { value, _ in
                if value as? Bool != true { self.endClose(true); return }
                let alert = NSAlert()
                alert.messageText = "저장하지 않은 편집 내용이 있습니다."
                alert.addButton(withTitle: "계속 편집")
                alert.addButton(withTitle: "저장하지 않고 닫기")
                alert.beginSheetModal(for: self.window) { self.endClose($0 == .alertSecondButtonReturn) }
            }
        }
        return .terminateLater
    }

    private func endClose(_ allow: Bool) {
        closing = false
        NSApp.reply(toApplicationShouldTerminate: allow)
    }

    private func isCatalog(_ url: URL?) -> Bool {
        guard let url, url.isFileURL else { return false }
        return url.standardizedFileURL.path == catalog.standardizedFileURL.path
    }

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage,
                               replyHandler: @escaping (Any?, String?) -> Void) {
        guard message.frameInfo.isMainFrame, isCatalog(message.frameInfo.request.url) else {
            replyHandler(nil, "작업실 첫 화면에서 이용해 주세요."); return
        }
        if message.name == "feedWriter" {
            guard !writing else { replyHandler(nil, "이미 초안을 만들고 있어요."); return }
            guard let payload = message.body as? [String: Any],
                  let data = try? JSONSerialization.data(withJSONObject: payload), data.count <= 48_000 else {
                replyHandler(nil, "작업 요청을 확인해 주세요."); return
            }
            writing = true
            runHelper(["desktop/feed_copy.py"], input: data) { result in
                self.writing = false
                replyHandler(result, result == nil ? "초안을 만들지 못했어요. 다시 시도해 주세요." : nil)
            }
            return
        }
        guard let payload = message.body as? [String: String], let action = payload["action"] else {
            replyHandler(nil, "문의 내용을 확인해 주세요."); return
        }
        if action == "status" {
            let file = site.deletingLastPathComponent().appendingPathComponent("latest.json")
            let result = (try? Data(contentsOf: file)).flatMap { try? JSONSerialization.jsonObject(with: $0) as? [String: Any] }
            replyHandler(readStatus(result ?? [:]), nil)
            return
        }
        guard action == "send", !sending, let card = payload["card"], let request = payload["request"],
              card.range(of: "^B[0-9]{2,6}$", options: .regularExpression) != nil, request.utf8.count <= 8000,
              !request.isEmpty, !request.contains("\0") else {
            replyHandler(nil, "카드와 수정 요청을 확인해 주세요."); return
        }
        sending = true
        runHelper(["desktop/workroom.py", "send", config.thread, card, "--", request]) { result in
            self.sending = false
            replyHandler(result, result == nil ? "문의를 보내지 못했어요. 작업 대화를 확인해 주세요." : nil)
        }
    }

    private func runHelper(_ arguments: [String], input: Data? = nil, completion: @escaping ([String: Any]?) -> Void) {
        DispatchQueue.global(qos: .userInitiated).async {
            let process = Process(), output = Pipe()
            process.executableURL = URL(fileURLWithPath: self.config.python)
            process.currentDirectoryURL = URL(fileURLWithPath: self.config.root, isDirectory: true)
            process.arguments = ["-B"] + arguments
            process.standardOutput = output
            process.standardError = FileHandle.nullDevice
            let stdin = input == nil ? nil : Pipe()
            if let stdin { process.standardInput = stdin }
            else { process.standardInput = FileHandle.nullDevice }
            var env = ProcessInfo.processInfo.environment
            env["PATH"] = NSHomeDirectory() + "/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
            process.environment = env
            do {
                try process.run()
                if let stdin, let input {
                    try stdin.fileHandleForWriting.write(contentsOf: input)
                    try stdin.fileHandleForWriting.close()
                }
                let data = output.fileHandleForReading.readDataToEndOfFile()
                process.waitUntilExit()
                if process.terminationStatus == 0, let result = try JSONSerialization.jsonObject(with: data) as? [String: Any] {
                    DispatchQueue.main.async { completion(result) }
                    return
                }
            } catch { }
            DispatchQueue.main.async { completion(nil) }
        }
    }

    private func readStatus(_ result: [String: Any]) -> [String: Any] {
        let phase = result["phase"] as? String
        let waiting = ["sending", "queued", "unconfirmed"].contains(phase ?? "")
        if waiting && (result["claim_by"] as? Double ?? 0) <= Date().timeIntervalSince1970 {
            return ["busy": false, "card": result["card"] ?? "", "message": "문의 대기 시간이 끝났어요. 다시 보낼 수 있어요."]
        }
        let message = phase == "ready" ? "시안이 바뀌었어요. 새로고침해서 확인해 보세요." : result["message"] as? String ?? ""
        return ["busy": sending || waiting || phase == "working" || phase == "checking",
                "card": result["card"] ?? "", "message": message]
    }

    func webView(_ view: WKWebView, decidePolicyFor action: WKNavigationAction,
                 decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = action.request.url else { decisionHandler(.cancel); return }
        if url.scheme == "blob", isCatalog(action.sourceFrame.request.url), action.shouldPerformDownload {
            decisionHandler(.download); return
        }
        let path = url.standardizedFileURL.path
        let sitePath = site.standardizedFileURL.path
        if url.isFileURL && action.shouldPerformDownload && path == sitePath + "/research/클투-게시물-대장.csv" {
            decisionHandler(.download); return
        }
        if isCatalog(url) || (url.isFileURL && url.standardizedFileURL.path == site.appendingPathComponent("클투-조사-찾아보기.html").path) {
            decisionHandler(.allow); return
        }
        decisionHandler(.cancel)
        if action.navigationType == .linkActivated && (["http", "https"].contains(url.scheme ?? "") ||
            (url.isFileURL && url.pathExtension == "md" &&
                ["/docs/", "/research/"].contains(where: { path.hasPrefix(sitePath + $0) }))) {
            NSWorkspace.shared.open(url)
        }
    }

    func webView(_ view: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        if (error as NSError).code != NSURLErrorCancelled { show("도감을 열지 못했습니다. 앱 위치와 작업 폴더를 확인해 주세요.") }
    }

    func webView(_ view: WKWebView, navigationAction: WKNavigationAction, didBecome download: WKDownload) {
        self.download = download
        download.delegate = self
    }

    private func signature(_ url: URL) -> String? {
        guard let attrs = try? FileManager.default.attributesOfItem(atPath: url.path) else { return nil }
        return "\(attrs[.systemFileNumber] ?? "")|\(attrs[.modificationDate] ?? "")|\(attrs[.size] ?? "")"
    }

    func download(_ download: WKDownload, decideDestinationUsing response: URLResponse,
                  suggestedFilename: String, completionHandler: @escaping (URL?) -> Void) {
        let panel = NSSavePanel()
        panel.nameFieldStringValue = suggestedFilename
        panel.canCreateDirectories = true
        panel.beginSheetModal(for: window) { result in
            guard result == .OK, let url = panel.url else { completionHandler(nil); self.completeDownload(false); return }
            let stage = url.deletingLastPathComponent().appendingPathComponent(".breeding-\(UUID().uuidString)")
            self.destination = (stage, url, self.signature(url))
            completionHandler(stage)
        }
    }

    func downloadDidFinish(_ download: WKDownload) {
        guard let file = destination else { completeDownload(false); return }
        guard signature(file.final) == file.signature else {
            completeDownload(false); show("대상 파일이 바뀌어 기존 파일을 보존했습니다."); return
        }
        do {
            if file.signature == nil { try FileManager.default.moveItem(at: file.stage, to: file.final) }
            else { _ = try FileManager.default.replaceItemAt(file.final, withItemAt: file.stage) }
            completeDownload(true)
        } catch { completeDownload(false); show("파일을 저장하지 못했습니다.") }
    }

    func download(_ download: WKDownload, didFailWithError error: Error, resumeData: Data?) {
        completeDownload(false)
        if (error as NSError).code != NSURLErrorCancelled { show("파일을 저장하지 못했습니다.") }
    }

    private func completeDownload(_ success: Bool) {
        if let file = destination { try? FileManager.default.removeItem(at: file.stage) }
        destination = nil
        download = nil
        web.evaluateJavaScript("window.feedDownloadFinished?.(\(success))", completionHandler: nil)
    }

    func webView(_ view: WKWebView, runOpenPanelWith parameters: WKOpenPanelParameters,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping ([URL]?) -> Void) {
        let panel = NSOpenPanel()
        panel.canChooseDirectories = parameters.allowsDirectories
        panel.canChooseFiles = !parameters.allowsDirectories
        panel.allowsMultipleSelection = parameters.allowsMultipleSelection
        panel.beginSheetModal(for: window) { completionHandler($0 == .OK ? panel.urls : nil) }
    }

    func webView(_ view: WKWebView, runJavaScriptConfirmPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
        let alert = NSAlert()
        alert.messageText = message
        alert.addButton(withTitle: "확인"); alert.addButton(withTitle: "취소")
        alert.beginSheetModal(for: window) { completionHandler($0 == .alertFirstButtonReturn) }
    }

    func webView(_ view: WKWebView, runJavaScriptTextInputPanelWithPrompt prompt: String, defaultText: String?,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (String?) -> Void) {
        let alert = NSAlert()
        alert.messageText = prompt
        let field = NSTextField(frame: NSRect(x: 0, y: 0, width: 430, height: 26))
        field.stringValue = defaultText ?? ""
        field.setAccessibilityLabel("문의 내용")
        alert.accessoryView = field
        alert.window.initialFirstResponder = field
        alert.addButton(withTitle: "확인"); alert.addButton(withTitle: "취소")
        alert.beginSheetModal(for: window) { completionHandler($0 == .alertFirstButtonReturn ? field.stringValue : nil) }
    }
}

let app = NSApplication.shared
app.setActivationPolicy(.regular)
if let url = Bundle.main.url(forResource: "workroom", withExtension: "json"),
   let data = try? Data(contentsOf: url), let config = try? JSONDecoder().decode(Configuration.self, from: data) {
    let workroom = Workroom(config)
    app.delegate = workroom
    withExtendedLifetime(workroom) { app.run() }
} else {
    let alert = NSAlert()
    alert.messageText = "작업실 설정이 없습니다. 앱을 다시 설치해 주세요."
    alert.runModal()
}

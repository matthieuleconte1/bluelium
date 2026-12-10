// Bluelium Lecteur : fenêtre WebKit pour les sites de streaming (macOS).
//
// Netflix, Disney+, Prime Video et les autres refusent Widevine sans la
// signature VMP, réservée aux éditeurs sous licence. WebKit, lui, lit avec
// FairPlay, le DRM fourni par macOS. Bluelium ouvre donc ces sites ici
// (voir specs/streaming_lecteur_spec.py), avec sa propre session.
//
// Ouverture : `open -a "Bluelium Lecteur" <url>`, ou une adresse
// bluelium-lecteur://open?url=<url encodée>.

import AppKit
import WebKit

private let french = Locale.preferredLanguages.first?.hasPrefix("fr") ?? false
private func t(_ fr: String, _ en: String) -> String { french ? fr : en }

// Accueil quand le lecteur est lancé sans adresse.
private let services: [(String, String)] = [
  ("Netflix", "https://www.netflix.com/"),
  ("Disney+", "https://www.disneyplus.com/"),
  ("Prime Video", "https://www.primevideo.com/"),
  ("HBO Max", "https://www.hbomax.com/"),
  ("Apple TV", "https://tv.apple.com/"),
  ("Canal+", "https://www.canalplus.com/"),
  ("Paramount+", "https://www.paramountplus.com/"),
]

// Version de Safari dans l'agent utilisateur : sans elle, Netflix et
// d'autres prennent WebKit pour un navigateur inconnu.
private let safariSuffix: String = {
  let plist = URL(fileURLWithPath: "/Applications/Safari.app/Contents/Info.plist")
  let version = (NSDictionary(contentsOf: plist)?["CFBundleShortVersionString"] as? String) ?? "26.0"
  return "Version/\(version) Safari/605.1.15"
}()

// Configuration commune : même session (cookies, connexion) dans toutes
// les fenêtres, lecture sans geste préalable, plein écran des vidéos.
private func makeConfiguration() -> WKWebViewConfiguration {
  let config = WKWebViewConfiguration()
  config.websiteDataStore = .default()
  config.applicationNameForUserAgent = safariSuffix
  config.mediaTypesRequiringUserActionForPlayback = []
  config.allowsAirPlayForMediaPlayback = true
  config.preferences.isElementFullscreenEnabled = true
  config.preferences.javaScriptCanOpenWindowsAutomatically = true
  return config
}

/// Adresse à charger pour une URL reçue (https ou bluelium-lecteur://).
func targetURL(for url: URL) -> URL? {
  switch url.scheme?.lowercased() {
  case "http", "https":
    return url
  case "bluelium-lecteur":
    let items = URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems
    guard let raw = items?.first(where: { $0.name == "url" })?.value,
          let inner = URL(string: raw),
          ["http", "https"].contains(inner.scheme?.lowercased() ?? "")
    else { return nil }
    return inner
  default:
    return nil
  }
}

final class PlayerWindowController: NSWindowController, NSWindowDelegate,
  WKNavigationDelegate, WKUIDelegate, NSToolbarDelegate
{
  let webView: WKWebView
  private var observations: [NSKeyValueObservation] = []
  private weak var backButton: NSButton?
  private weak var forwardButton: NSButton?
  var onClose: ((PlayerWindowController) -> Void)?

  init(configuration: WKWebViewConfiguration) {
    webView = WKWebView(frame: .zero, configuration: configuration)
    webView.allowsBackForwardNavigationGestures = true
    webView.allowsMagnification = true
    let window = NSWindow(
      contentRect: NSRect(x: 0, y: 0, width: 1280, height: 800),
      styleMask: [.titled, .closable, .miniaturizable, .resizable, .fullSizeContentView],
      backing: .buffered, defer: false)
    window.title = "Bluelium Lecteur"
    window.tabbingMode = .preferred
    window.tabbingIdentifier = "bluelium-lecteur"
    window.setFrameAutosaveName("BlueliumLecteur")
    window.contentView = webView
    window.collectionBehavior.insert(.fullScreenPrimary)
    super.init(window: window)
    window.delegate = self
    webView.navigationDelegate = self
    webView.uiDelegate = self

    let toolbar = NSToolbar(identifier: "lecteur")
    toolbar.delegate = self
    toolbar.displayMode = .iconOnly
    window.toolbar = toolbar
    window.toolbarStyle = .unified

    observations = [
      webView.observe(\.title) { [weak self] view, _ in
        let title = view.title ?? ""
        self?.window?.title = title.isEmpty ? "Bluelium Lecteur" : title
      },
      webView.observe(\.canGoBack) { [weak self] view, _ in
        self?.backButton?.isEnabled = view.canGoBack
      },
      webView.observe(\.canGoForward) { [weak self] view, _ in
        self?.forwardButton?.isEnabled = view.canGoForward
      },
    ]
    if window.frame.origin == .zero { window.center() }
  }

  required init?(coder: NSCoder) { fatalError() }

  func load(_ url: URL) { webView.load(URLRequest(url: url)) }

  func loadHome() {
    let links = services.map {
      "<a href=\"\($0.1)\">\($0.0)</a>"
    }.joined()
    let html = """
      <!doctype html><meta charset="utf-8">
      <style>
        :root { color-scheme: light dark; font: 15px -apple-system, sans-serif; }
        body { display: grid; place-content: center; min-height: 90vh; margin: 0; text-align: center; }
        h1 { font-size: 22px; font-weight: 600; margin: 0 0 6px; }
        p { color: GrayText; margin: 0 0 24px; }
        nav { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 10px; width: min(640px, 90vw); }
        a { padding: 18px 12px; border-radius: 12px; background: color-mix(in srgb, CanvasText 7%, Canvas);
            color: CanvasText; text-decoration: none; font-weight: 500; }
        a:hover { background: color-mix(in srgb, CanvasText 12%, Canvas); }
      </style>
      <h1>Bluelium Lecteur</h1>
      <p>\(t("Les sites de streaming protégés, lus avec WebKit.", "Protected streaming sites, played with WebKit."))</p>
      <nav>\(links)</nav>
      """
    webView.loadHTMLString(html, baseURL: nil)
  }

  // MARK: Actions

  @objc func goBack(_ sender: Any?) { webView.goBack() }
  @objc func goForward(_ sender: Any?) { webView.goForward() }
  @objc func reload(_ sender: Any?) { webView.reload() }
  @objc func openInBluelium(_ sender: Any?) {
    guard let url = webView.url, url.scheme?.hasPrefix("http") == true else { return }
    AppDelegate.openInBluelium(url)
  }

  // MARK: WKUIDelegate

  // window.open et target=_blank : nouvel onglet du lecteur, même session.
  func webView(
    _ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration,
    for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures
  ) -> WKWebView? {
    let controller = (NSApp.delegate as! AppDelegate).newWindow(configuration: configuration, attachTo: window)
    return controller.webView
  }

  func webViewDidClose(_ webView: WKWebView) { window?.close() }

  func webView(
    _ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String,
    initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void
  ) {
    let alert = NSAlert()
    alert.messageText = message
    alert.beginSheetModal(for: window!) { _ in completionHandler() }
  }

  func webView(
    _ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String,
    initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void
  ) {
    let alert = NSAlert()
    alert.messageText = message
    alert.addButton(withTitle: "OK")
    alert.addButton(withTitle: t("Annuler", "Cancel"))
    alert.beginSheetModal(for: window!) { completionHandler($0 == .alertFirstButtonReturn) }
  }

  // MARK: WKNavigationDelegate

  // Les liens hors web (mailto:, itms…) vont à macOS.
  func webView(
    _ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction,
    decisionHandler: @escaping (WKNavigationActionPolicy) -> Void
  ) {
    if let url = navigationAction.request.url,
       let scheme = url.scheme?.lowercased(),
       !["http", "https", "about", "blob", "data"].contains(scheme)
    {
      NSWorkspace.shared.open(url)
      decisionHandler(.cancel)
      return
    }
    decisionHandler(.allow)
  }

  // Contenu WebKit planté (mémoire) : on recharge plutôt qu'une page blanche.
  func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { webView.reload() }

  // MARK: NSWindowDelegate

  func windowWillClose(_ notification: Notification) {
    webView.stopLoading()
    // Arrête son et vidéo tout de suite, sans attendre la libération.
    webView.loadHTMLString("", baseURL: nil)
    onClose?(self)
  }

  // MARK: NSToolbarDelegate

  private static let back = NSToolbarItem.Identifier("back")
  private static let forward = NSToolbarItem.Identifier("forward")
  private static let reloadItem = NSToolbarItem.Identifier("reload")
  private static let bluelium = NSToolbarItem.Identifier("bluelium")

  func toolbarDefaultItemIdentifiers(_ toolbar: NSToolbar) -> [NSToolbarItem.Identifier] {
    [Self.back, Self.forward, Self.reloadItem, .flexibleSpace, Self.bluelium]
  }

  func toolbarAllowedItemIdentifiers(_ toolbar: NSToolbar) -> [NSToolbarItem.Identifier] {
    toolbarDefaultItemIdentifiers(toolbar)
  }

  func toolbar(
    _ toolbar: NSToolbar, itemForItemIdentifier id: NSToolbarItem.Identifier,
    willBeInsertedIntoToolbar flag: Bool
  ) -> NSToolbarItem? {
    let item = NSToolbarItem(itemIdentifier: id)
    let button: NSButton
    switch id {
    case Self.back:
      button = Self.button("chevron.left", t("Précédent", "Back"), #selector(goBack(_:)), self)
      button.isEnabled = false
      backButton = button
      item.label = t("Précédent", "Back")
    case Self.forward:
      button = Self.button("chevron.right", t("Suivant", "Forward"), #selector(goForward(_:)), self)
      button.isEnabled = false
      forwardButton = button
      item.label = t("Suivant", "Forward")
    case Self.reloadItem:
      button = Self.button("arrow.clockwise", t("Actualiser", "Reload"), #selector(reload(_:)), self)
      item.label = t("Actualiser", "Reload")
    case Self.bluelium:
      button = Self.button(
        "arrow.up.forward.app", t("Ouvrir dans Bluelium", "Open in Bluelium"),
        #selector(openInBluelium(_:)), self)
      item.label = t("Ouvrir dans Bluelium", "Open in Bluelium")
    default:
      return nil
    }
    item.view = button
    item.toolTip = button.toolTip
    return item
  }

  private static func button(_ symbol: String, _ label: String, _ action: Selector, _ target: AnyObject) -> NSButton {
    let image = NSImage(systemSymbolName: symbol, accessibilityDescription: label)!
    let button = NSButton(image: image, target: target, action: action)
    button.bezelStyle = .texturedRounded
    button.toolTip = label
    return button
  }
}

final class AppDelegate: NSObject, NSApplicationDelegate {
  private var controllers: [PlayerWindowController] = []
  private var openedAtLaunch = false

  /// Bluelium.app qui contient le lecteur (Bluelium.app/Contents/Helpers/…).
  static var blueliumURL: URL? {
    let outer = Bundle.main.bundleURL
      .deletingLastPathComponent()  // Helpers
      .deletingLastPathComponent()  // Contents
      .deletingLastPathComponent()  // Bluelium.app
    return outer.pathExtension == "app" ? outer : nil
  }

  static func openInBluelium(_ url: URL) {
    guard let app = blueliumURL else {
      NSWorkspace.shared.open(url)
      return
    }
    NSWorkspace.shared.open([url], withApplicationAt: app, configuration: NSWorkspace.OpenConfiguration())
  }

  func applicationWillFinishLaunching(_ notification: Notification) {
    NSApp.mainMenu = buildMenu()
    // Arrivée par l'événement GetURL (bluelium-lecteur://, ou https via
    // `open -a`) : avant application(_:open:) pour ne rien perdre au lancement.
    NSAppleEventManager.shared().setEventHandler(
      self, andSelector: #selector(handleGetURL(_:reply:)),
      forEventClass: AEEventClass(kInternetEventClass), andEventID: AEEventID(kAEGetURL))
  }

  func applicationDidFinishLaunching(_ notification: Notification) {
    // Lancé sans adresse : l'accueil, après un tour de boucle (les adresses
    // reçues au lancement arrivent juste après).
    DispatchQueue.main.async {
      if !self.openedAtLaunch && self.controllers.isEmpty {
        self.newWindow().loadHome()
      }
    }
  }

  @objc private func handleGetURL(_ event: NSAppleEventDescriptor, reply: NSAppleEventDescriptor) {
    guard let raw = event.paramDescriptor(forKeyword: keyDirectObject)?.stringValue,
          let url = URL(string: raw) else { return }
    open([url])
  }

  func application(_ application: NSApplication, open urls: [URL]) { open(urls) }

  private func open(_ urls: [URL]) {
    for url in urls {
      guard let target = targetURL(for: url) else { continue }
      openedAtLaunch = true
      newWindow(attachTo: NSApp.keyWindow ?? controllers.last?.window).load(target)
    }
    NSApp.activate(ignoringOtherApps: true)
  }

  // Dock : un clic sans fenêtre ouverte rouvre l'accueil.
  func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows flag: Bool) -> Bool {
    if !flag { newWindow().loadHome() }
    return true
  }

  func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }

  @discardableResult
  func newWindow(configuration: WKWebViewConfiguration? = nil, attachTo parent: NSWindow? = nil)
    -> PlayerWindowController
  {
    let controller = PlayerWindowController(configuration: configuration ?? makeConfiguration())
    controller.onClose = { [weak self] closed in
      DispatchQueue.main.async { self?.controllers.removeAll { $0 === closed } }
    }
    controllers.append(controller)
    if let parent, let window = controller.window, parent.isVisible {
      parent.addTabbedWindow(window, ordered: .above)
    }
    controller.showWindow(nil)
    return controller
  }

  @objc func newHomeWindow(_ sender: Any?) {
    newWindow(attachTo: NSApp.keyWindow ?? controllers.last?.window).loadHome()
  }

  private func buildMenu() -> NSMenu {
    let main = NSMenu()
    func submenu(_ title: String, _ items: [NSMenuItem]) {
      let item = NSMenuItem(title: title, action: nil, keyEquivalent: "")
      let menu = NSMenu(title: title)
      items.forEach(menu.addItem)
      item.submenu = menu
      main.addItem(item)
    }
    func item(_ title: String, _ action: Selector?, _ key: String = "",
              _ mods: NSEvent.ModifierFlags = .command) -> NSMenuItem {
      let i = NSMenuItem(title: title, action: action, keyEquivalent: key)
      i.keyEquivalentModifierMask = mods
      return i
    }

    submenu("Bluelium Lecteur", [
      item(t("Masquer Bluelium Lecteur", "Hide Bluelium Lecteur"), #selector(NSApplication.hide(_:)), "h"),
      item(t("Masquer les autres", "Hide Others"), #selector(NSApplication.hideOtherApplications(_:)), "h", [.command, .option]),
      item(t("Tout afficher", "Show All"), #selector(NSApplication.unhideAllApplications(_:))),
      .separator(),
      item(t("Quitter Bluelium Lecteur", "Quit Bluelium Lecteur"), #selector(NSApplication.terminate(_:)), "q"),
    ])
    submenu(t("Fichier", "File"), [
      item(t("Nouvel onglet", "New Tab"), #selector(newHomeWindow(_:)), "t"),
      item(t("Fermer", "Close"), #selector(NSWindow.performClose(_:)), "w"),
      .separator(),
      item(t("Ouvrir dans Bluelium", "Open in Bluelium"), #selector(PlayerWindowController.openInBluelium(_:)), "o", [.command, .shift]),
    ])
    // Sans menu Édition, ⌘V ne colle pas dans les formulaires de connexion.
    submenu(t("Édition", "Edit"), [
      item(t("Annuler", "Undo"), Selector(("undo:")), "z"),
      item(t("Rétablir", "Redo"), Selector(("redo:")), "z", [.command, .shift]),
      .separator(),
      item(t("Couper", "Cut"), #selector(NSText.cut(_:)), "x"),
      item(t("Copier", "Copy"), #selector(NSText.copy(_:)), "c"),
      item(t("Coller", "Paste"), #selector(NSText.paste(_:)), "v"),
      item(t("Tout sélectionner", "Select All"), #selector(NSText.selectAll(_:)), "a"),
    ])
    submenu(t("Présentation", "View"), [
      item(t("Actualiser", "Reload"), #selector(PlayerWindowController.reload(_:)), "r"),
      .separator(),
      item(t("Plein écran", "Enter Full Screen"), #selector(NSWindow.toggleFullScreen(_:)), "f", [.command, .control]),
    ])
    submenu(t("Historique", "History"), [
      item(t("Précédent", "Back"), #selector(PlayerWindowController.goBack(_:)), "["),
      item(t("Suivant", "Forward"), #selector(PlayerWindowController.goForward(_:)), "]"),
    ])
    let window = NSMenu(title: t("Fenêtre", "Window"))
    window.addItem(item(t("Placer dans le Dock", "Minimize"), #selector(NSWindow.performMiniaturize(_:)), "m"))
    window.addItem(item(t("Réduire/agrandir", "Zoom"), #selector(NSWindow.performZoom(_:))))
    let windowItem = NSMenuItem(title: window.title, action: nil, keyEquivalent: "")
    windowItem.submenu = window
    main.addItem(windowItem)
    NSApp.windowsMenu = window
    return main
  }
}

let app = NSApplication.shared
let delegate = AppDelegate()
app.delegate = delegate
app.setActivationPolicy(.regular)
app.run()

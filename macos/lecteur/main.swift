// Bluelium Lecteur : fenêtre WebKit pour les sites de streaming (macOS).
//
// Netflix, Disney+, Prime Video et les autres refusent Widevine sans la
// signature VMP, réservée aux éditeurs sous licence. WebKit, lui, lit avec
// FairPlay, le DRM fourni par macOS. Bluelium ouvre donc ces sites ici
// (voir specs/streaming_lecteur_spec.py).
//
// Deux modes, un seul exécutable :
// - le lecteur (Bluelium.app/Contents/Helpers) : reçoit les adresses de
//   Bluelium, les passe à l'app du service si elle existe, sinon les ouvre
//   dans ses onglets ; propose « Créer l'app Netflix » ;
// - une app de service (~/Applications/Netflix.app, voir Apps.swift) : le
//   site seul, dans sa fenêtre, avec son icône dans le Dock.
//
// Ouverture : `open -a "Bluelium Lecteur" <url>`, ou une adresse
// bluelium-lecteur://open?url=<url encodée>.

import AppKit
import WebKit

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
  private weak var createButton: NSButton?
  var onClose: ((PlayerWindowController) -> Void)?

  init(configuration: WKWebViewConfiguration) {
    webView = WKWebView(frame: .zero, configuration: configuration)
    webView.allowsBackForwardNavigationGestures = true
    webView.allowsMagnification = true
    let window = NSWindow(
      contentRect: NSRect(x: 0, y: 0, width: 1280, height: 800),
      styleMask: [.titled, .closable, .miniaturizable, .resizable, .fullSizeContentView],
      backing: .buffered, defer: false)
    window.title = Mode.appName
    window.tabbingMode = .preferred
    window.tabbingIdentifier = Mode.bundleID
    window.setFrameAutosaveName(Mode.bundleID)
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
    // App de service : barre fine, le site prend la place.
    window.toolbarStyle = Mode.isApp ? .unifiedCompact : .unified

    observations = [
      webView.observe(\.title) { [weak self] view, _ in
        let title = view.title ?? ""
        self?.window?.title = title.isEmpty ? Mode.appName : title
      },
      webView.observe(\.canGoBack) { [weak self] view, _ in
        self?.backButton?.isEnabled = view.canGoBack
      },
      webView.observe(\.canGoForward) { [weak self] view, _ in
        self?.forwardButton?.isEnabled = view.canGoForward
      },
      webView.observe(\.url) { [weak self] _, _ in self?.updateCreateButton() },
    ]
    if window.frame.origin == .zero { window.center() }
  }

  required init?(coder: NSCoder) { fatalError() }

  func load(_ url: URL) { webView.load(URLRequest(url: url)) }

  func loadHome() {
    if let start = Mode.serviceURL {
      load(start)
      return
    }
    let links = services.map {
      "<a href=\"\($0.start.absoluteString)\">\($0.name)</a>"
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

  private var currentService: Service? { webView.url.flatMap(service(for:)) }

  private func updateCreateButton() {
    guard let button = createButton else { return }
    if let service = currentService {
      let exists = AppFactory.exists(service)
      button.isEnabled = true
      button.toolTip = exists
        ? t("Ouvrir dans l'app \(service.name)", "Open in the \(service.name) app")
        : t("Créer l'app \(service.name)", "Create the \(service.name) app")
    } else {
      button.isEnabled = false
      button.toolTip = t("Créer l'app du service", "Create the service app")
    }
  }

  /// Crée ~/Applications/<Service>.app (icône du site, connexion reprise),
  /// l'ouvre à la page en cours et ferme cet onglet.
  @objc func createApp(_ sender: Any?) {
    guard let service = currentService, let page = webView.url else { return }
    createButton?.isEnabled = false
    let store = webView.configuration.websiteDataStore.httpCookieStore
    Icons.fetch(from: webView) { [weak self] icon in
      DispatchQueue.global(qos: .userInitiated).async {
        let result = Result { try AppFactory.create(service, icon: icon) }
        DispatchQueue.main.async {
          switch result {
          case .success(let app):
            CookieTransfer.export(service, from: store, to: AppFactory.bundleID(for: service)) {
              NSWorkspace.shared.open([page], withApplicationAt: app,
                                      configuration: NSWorkspace.OpenConfiguration())
              self?.window?.close()
            }
          case .failure(let error):
            self?.updateCreateButton()
            if let window = self?.window { NSAlert(error: error).beginSheetModal(for: window) }
          }
        }
      }
    }
  }

  // MARK: WKUIDelegate

  // window.open et target=_blank : nouvel onglet, même session. Dans une
  // app de service, un lien vers un autre site part dans Bluelium.
  func webView(
    _ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration,
    for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures
  ) -> WKWebView? {
    if let url = navigationAction.request.url, leavesService(url) {
      openInBluelium(url)
      return nil
    }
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

  /// App de service : adresse http(s) hors du service.
  private func leavesService(_ url: URL) -> Bool {
    guard let service = Mode.service, let scheme = url.scheme?.lowercased(),
          scheme == "http" || scheme == "https"
    else { return false }
    return !service.matches(url)
  }

  func webView(
    _ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction,
    decisionHandler: @escaping (WKNavigationActionPolicy) -> Void
  ) {
    guard let url = navigationAction.request.url, let scheme = url.scheme?.lowercased() else {
      return decisionHandler(.allow)
    }
    // Liens hors web (mailto:, itms…) : à macOS.
    if !["http", "https", "about", "blob", "data"].contains(scheme) {
      NSWorkspace.shared.open(url)
      return decisionHandler(.cancel)
    }
    // Lien cliqué vers un autre site : Bluelium. Les redirections (connexion
    // Amazon, paiement) restent ici.
    if navigationAction.navigationType == .linkActivated,
       navigationAction.targetFrame?.isMainFrame ?? true, leavesService(url)
    {
      openInBluelium(url)
      return decisionHandler(.cancel)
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

  func windowDidBecomeKey(_ notification: Notification) { updateCreateButton() }

  // MARK: NSToolbarDelegate

  private static let back = NSToolbarItem.Identifier("back")
  private static let forward = NSToolbarItem.Identifier("forward")
  private static let reloadItem = NSToolbarItem.Identifier("reload")
  private static let createItem = NSToolbarItem.Identifier("create-app")

  func toolbarDefaultItemIdentifiers(_ toolbar: NSToolbar) -> [NSToolbarItem.Identifier] {
    Mode.isApp
      ? [Self.back, Self.forward, Self.reloadItem]
      : [Self.back, Self.forward, Self.reloadItem, .flexibleSpace, Self.createItem]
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
    case Self.createItem:
      button = Self.button("plus.app", t("Créer l'app du service", "Create the service app"),
                           #selector(createApp(_:)), self)
      button.isEnabled = false
      createButton = button
      item.label = t("Créer l'app", "Create App")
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
  /// App de service : adresses reçues avant la reprise de la connexion.
  private var ready = !Mode.isApp
  private var pending: [URL] = []

  func applicationWillFinishLaunching(_ notification: Notification) {
    NSApp.mainMenu = buildMenu()
    // Arrivée par l'événement GetURL (bluelium-lecteur://, ou https via
    // `open -a`) : avant application(_:open:) pour ne rien perdre au lancement.
    NSAppleEventManager.shared().setEventHandler(
      self, andSelector: #selector(handleGetURL(_:reply:)),
      forEventClass: AEEventClass(kInternetEventClass), andEventID: AEEventID(kAEGetURL))
  }

  func applicationDidFinishLaunching(_ notification: Notification) {
    if Mode.isApp {
      // Connexion reprise du lecteur à la création de l'app, puis les
      // adresses reçues entre-temps.
      CookieTransfer.importPending(into: WKWebsiteDataStore.default().httpCookieStore) {
        self.ready = true
        let urls = self.pending
        self.pending = []
        self.open(urls)
        if self.controllers.isEmpty { self.newWindow().loadHome() }
      }
      return
    }
    // Lecteur : les apps suivent l'exécutable après une mise à jour.
    DispatchQueue.global(qos: .utility).async { AppFactory.refreshAll() }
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
    guard !urls.isEmpty else { return }
    guard ready else {
      pending += urls
      return
    }
    var forwarded = false
    for url in urls {
      guard let target = targetURL(for: url) else { continue }
      openedAtLaunch = true
      // Lecteur : le service a son app, elle prend la main.
      if !Mode.isApp, let app = AppFactory.app(for: target) {
        NSWorkspace.shared.open([target], withApplicationAt: app, configuration: NSWorkspace.OpenConfiguration())
        forwarded = true
        continue
      }
      newWindow(attachTo: NSApp.keyWindow ?? controllers.last?.window).load(target)
    }
    if controllers.isEmpty {
      // Lancé seulement pour relayer : rien à montrer, on s'arrête.
      if forwarded { DispatchQueue.main.asyncAfter(deadline: .now() + 1) { self.quitIfIdle() } }
    } else {
      NSApp.activate(ignoringOtherApps: true)
    }
  }

  private func quitIfIdle() {
    if controllers.isEmpty { NSApp.terminate(nil) }
  }

  // Dock : un clic sans fenêtre ouverte rouvre l'accueil (ou le service).
  func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows flag: Bool) -> Bool {
    if !flag { newWindow().loadHome() }
    return true
  }

  func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }

  @discardableResult
  func newWindow(configuration: WKWebViewConfiguration? = nil, attachTo parent: NSWindow? = nil)
    -> PlayerWindowController
  {
    // Le lecteur démarre sans icône dans le Dock (il ne fait parfois que
    // relayer vers une app) ; il en prend une avec sa première fenêtre.
    if NSApp.activationPolicy() != .regular {
      NSApp.setActivationPolicy(.regular)
      NSApp.activate(ignoringOtherApps: true)
    }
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
    let name = Mode.appName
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

    submenu(name, [
      item(t("Masquer \(name)", "Hide \(name)"), #selector(NSApplication.hide(_:)), "h"),
      item(t("Masquer les autres", "Hide Others"), #selector(NSApplication.hideOtherApplications(_:)), "h", [.command, .option]),
      item(t("Tout afficher", "Show All"), #selector(NSApplication.unhideAllApplications(_:))),
      .separator(),
      item(t("Quitter \(name)", "Quit \(name)"), #selector(NSApplication.terminate(_:)), "q"),
    ])
    var file = [
      item(Mode.isApp ? t("Nouvelle fenêtre", "New Window") : t("Nouvel onglet", "New Tab"),
           #selector(newHomeWindow(_:)), Mode.isApp ? "n" : "t"),
      item(t("Fermer", "Close"), #selector(NSWindow.performClose(_:)), "w"),
    ]
    if !Mode.isApp {
      file += [.separator(), item(t("Créer l'app du service", "Create the Service App"),
                                  #selector(PlayerWindowController.createApp(_:)))]
    }
    submenu(t("Fichier", "File"), file)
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
// Une app de service a son icône dans le Dock d'emblée ; le lecteur la
// prend avec sa première fenêtre (LSUIElement dans son Info.plist).
if Mode.isApp { app.setActivationPolicy(.regular) }
app.run()

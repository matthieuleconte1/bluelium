// Bluelium Lecteur : services, apps par service (Netflix.app…), icônes et
// transfert de la connexion.
//
// Une app de service est une copie du lecteur dans ~/Applications, avec son
// nom, son icône, son identifiant (…lecteur.<service>) et les clés
// BlueliumServiceURL / BlueliumServiceDomains dans son Info.plist. Le même
// exécutable sert donc partout ; le lecteur remet à jour les copies quand
// le sien change (mise à jour de Bluelium).

import AppKit
import CryptoKit
import WebKit

let french = Locale.preferredLanguages.first?.hasPrefix("fr") ?? false
func t(_ fr: String, _ en: String) -> String { french ? fr : en }

// MARK: Services

struct Service {
  let name: String
  let start: URL
  let domains: [String]
  /// Prime Video aussi servi par amazon.<pays>/gp/video.
  var amazonVideo = false

  /// Fin de l'identifiant de l'app : « netflix », « disney »…
  var slug: String {
    String(name.lowercased().unicodeScalars.filter { CharacterSet.alphanumerics.contains($0) && $0.isASCII })
  }

  func matches(_ url: URL) -> Bool {
    guard let host = url.host?.lowercased() else { return false }
    if domains.contains(where: { hostMatches(host, $0) }) { return true }
    if amazonVideo {
      let bare = host.hasPrefix("www.") ? String(host.dropFirst(4)) : host
      return bare.hasPrefix("amazon.") && url.path.hasPrefix("/gp/video")
    }
    return false
  }
}

func hostMatches(_ host: String, _ domain: String) -> Bool {
  host == domain || host.hasSuffix("." + domain)
}

// Même liste que specs/streaming_lecteur_spec.py.
let services: [Service] = [
  Service(name: "Netflix", start: URL(string: "https://www.netflix.com/")!, domains: ["netflix.com"]),
  Service(name: "Disney+", start: URL(string: "https://www.disneyplus.com/")!, domains: ["disneyplus.com"]),
  Service(name: "Prime Video", start: URL(string: "https://www.primevideo.com/")!,
          domains: ["primevideo.com"], amazonVideo: true),
  Service(name: "HBO Max", start: URL(string: "https://www.hbomax.com/")!, domains: ["hbomax.com", "max.com"]),
  Service(name: "Apple TV", start: URL(string: "https://tv.apple.com/")!, domains: ["tv.apple.com"]),
  Service(name: "Canal+", start: URL(string: "https://www.canalplus.com/")!, domains: ["canalplus.com"]),
  Service(name: "Paramount+", start: URL(string: "https://www.paramountplus.com/")!, domains: ["paramountplus.com"]),
]

func service(for url: URL) -> Service? { services.first { $0.matches(url) } }

// MARK: Ce bundle

enum Mode {
  static let info = Bundle.main.infoDictionary ?? [:]
  /// Présent dans une app de service seulement.
  static let serviceURL = (info["BlueliumServiceURL"] as? String).flatMap(URL.init(string:))
  static var isApp: Bool { serviceURL != nil }
  static let appName = (info["CFBundleName"] as? String) ?? "Bluelium Lecteur"
  static let bundleID = Bundle.main.bundleIdentifier ?? "bluelium.lecteur"
  /// Identifiant de Bluelium, pour y renvoyer les liens hors service.
  static let blueliumID: String? = {
    let id = info["BlueliumBundleID"] as? String
    return (id?.isEmpty ?? true) ? nil : id
  }()
  static var service: Service? {
    guard let serviceURL else { return nil }
    let domains = (info["BlueliumServiceDomains"] as? [String]) ?? []
    return Service(name: appName, start: serviceURL, domains: domains,
                   amazonVideo: (info["BlueliumAmazonVideo"] as? Bool) ?? false)
  }
}

func openInBluelium(_ url: URL) {
  if let id = Mode.blueliumID,
     let app = NSWorkspace.shared.urlForApplication(withBundleIdentifier: id)
  {
    NSWorkspace.shared.open([url], withApplicationAt: app, configuration: NSWorkspace.OpenConfiguration())
  } else {
    NSWorkspace.shared.open(url)
  }
}

// MARK: Apps de service

enum AppFactory {
  static var directory: URL {
    FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent("Applications", isDirectory: true)
  }

  static func bundleID(for service: Service) -> String { "\(Mode.bundleID).\(service.slug)" }

  struct Installed {
    let url: URL
    let service: Service
  }

  /// Apps de service présentes dans ~/Applications.
  static func installed() -> [Installed] {
    let items = (try? FileManager.default.contentsOfDirectory(
      at: directory, includingPropertiesForKeys: nil)) ?? []
    return items.compactMap { app in
      guard app.pathExtension == "app",
            let info = NSDictionary(contentsOf: app.appendingPathComponent("Contents/Info.plist")),
            let start = (info["BlueliumServiceURL"] as? String).flatMap(URL.init(string:))
      else { return nil }
      let service = Service(
        name: (info["CFBundleName"] as? String) ?? app.deletingPathExtension().lastPathComponent,
        start: start, domains: (info["BlueliumServiceDomains"] as? [String]) ?? [],
        amazonVideo: (info["BlueliumAmazonVideo"] as? Bool) ?? false)
      return Installed(url: app, service: service)
    }
  }

  static func app(for url: URL) -> URL? {
    installed().first { $0.service.matches(url) }?.url
  }

  static func exists(_ service: Service) -> Bool {
    installed().contains { $0.service.slug == service.slug }
  }

  /// Crée (ou remplace) ~/Applications/<Service>.app. Hors fil principal.
  static func create(_ service: Service, icon: NSImage?) throws -> URL {
    let fm = FileManager.default
    try fm.createDirectory(at: directory, withIntermediateDirectories: true)
    let dest = directory.appendingPathComponent("\(service.name).app", isDirectory: true)
    if fm.fileExists(atPath: dest.path) {
      // Ne remplace qu'une app créée par Bluelium.
      let info = NSDictionary(contentsOf: dest.appendingPathComponent("Contents/Info.plist"))
      guard info?["BlueliumServiceURL"] != nil else {
        throw NSError(domain: "Lecteur", code: 1, userInfo: [
          NSLocalizedDescriptionKey: t("Une autre app « \(service.name) » existe déjà dans Applications.",
                                       "Another “\(service.name)” app already exists in Applications."),
        ])
      }
      try fm.removeItem(at: dest)
    }
    let staging = fm.temporaryDirectory.appendingPathComponent(UUID().uuidString)
      .appendingPathComponent("\(service.name).app")
    try fm.createDirectory(at: staging.deletingLastPathComponent(), withIntermediateDirectories: true)
    defer { try? fm.removeItem(at: staging.deletingLastPathComponent()) }
    try fm.copyItem(at: Bundle.main.bundleURL, to: staging)
    try? fm.removeItem(at: staging.appendingPathComponent("Contents/_CodeSignature"))

    // Exécutable au nom du service (Moniteur d'activité, menus).
    let macOS = staging.appendingPathComponent("Contents/MacOS")
    let oldExe = (Mode.info["CFBundleExecutable"] as? String) ?? "Bluelium Lecteur"
    try fm.moveItem(at: macOS.appendingPathComponent(oldExe),
                    to: macOS.appendingPathComponent(service.name))

    let plistURL = staging.appendingPathComponent("Contents/Info.plist")
    guard let info = NSMutableDictionary(contentsOf: plistURL) else {
      throw NSError(domain: "Lecteur", code: 2)
    }
    info["CFBundleIdentifier"] = bundleID(for: service)
    info["CFBundleName"] = service.name
    info["CFBundleDisplayName"] = service.name
    info["CFBundleExecutable"] = service.name
    info["BlueliumServiceURL"] = service.start.absoluteString
    info["BlueliumServiceDomains"] = service.domains
    info["BlueliumAmazonVideo"] = service.amazonVideo
    info["BlueliumLecteurEmpreinte"] = fingerprint()
    info.removeObject(forKey: "LSUIElement")
    info.removeObject(forKey: "CFBundleURLTypes")  // bluelium-lecteur:// reste au lecteur
    try info.write(to: plistURL)

    if let icon {
      try? Icons.writeIcns(from: icon, to: staging.appendingPathComponent("Contents/Resources/app.icns"))
    }
    try sign(staging)
    try fm.moveItem(at: staging, to: dest)
    LSRegisterURL(dest as CFURL, true)
    return dest
  }

  /// Empreinte de l'exécutable du lecteur : la signature ad hoc modifie la
  /// copie, on compare donc à l'empreinte notée à la création.
  static func fingerprint() -> String {
    guard let exe = Bundle.main.executableURL, let data = try? Data(contentsOf: exe) else { return "" }
    return SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
  }

  /// Après une mise à jour de Bluelium : les apps reprennent l'exécutable
  /// du lecteur. Hors fil principal.
  static func refreshAll() {
    let mark = fingerprint()
    guard !mark.isEmpty, let mine = Bundle.main.executableURL else { return }
    for app in installed() {
      let plistURL = app.url.appendingPathComponent("Contents/Info.plist")
      guard let info = NSMutableDictionary(contentsOf: plistURL),
            info["BlueliumLecteurEmpreinte"] as? String != mark,
            let exeName = info["CFBundleExecutable"] as? String
      else { continue }
      let exe = app.url.appendingPathComponent("Contents/MacOS/\(exeName)")
      let tmp = exe.deletingLastPathComponent().appendingPathComponent(".maj-\(UUID().uuidString)")
      do {
        try FileManager.default.copyItem(at: mine, to: tmp)
        _ = try FileManager.default.replaceItemAt(exe, withItemAt: tmp)
        info["BlueliumLecteurEmpreinte"] = mark
        try info.write(to: plistURL)
        try sign(app.url)
      } catch {
        try? FileManager.default.removeItem(at: tmp)
        NSLog("Lecteur : mise à jour de %@ impossible : %@", app.url.path, "\(error)")
      }
    }
  }

  /// Signature ad hoc : l'Info.plist a changé, macOS exige une signature valide.
  private static func sign(_ app: URL) throws {
    let task = Process()
    task.executableURL = URL(fileURLWithPath: "/usr/bin/codesign")
    task.arguments = ["--force", "--deep", "--sign", "-", app.path]
    task.standardOutput = FileHandle.nullDevice
    task.standardError = FileHandle.nullDevice
    try task.run()
    task.waitUntilExit()
    guard task.terminationStatus == 0 else {
      throw NSError(domain: "Lecteur", code: 3, userInfo: [
        NSLocalizedDescriptionKey: t("Signature de l'app impossible.", "Could not sign the app."),
      ])
    }
  }
}

// MARK: Icônes

enum Icons {
  /// Icônes déclarées par la page (manifeste, apple-touch-icon, icon), de
  /// la plus grande à la plus petite ; on garde la plus grande qui se charge.
  static func fetch(from webView: WKWebView, completion: @escaping (NSImage?) -> Void) {
    let js = """
      const found = [];
      const size = (v) => Math.max(0, ...String(v || '').split(/\\s+/).map(s => parseInt(s) || 0));
      for (const l of document.querySelectorAll('link[rel~="icon"], link[rel~="apple-touch-icon"], link[rel="apple-touch-icon-precomposed"]')) {
        if (l.type === 'image/svg+xml' || !l.href) continue;
        found.push([size(l.getAttribute('sizes')) || (l.rel.includes('apple-touch') ? 180 : 16), l.href]);
      }
      const m = document.querySelector('link[rel="manifest"]');
      if (m && m.href) {
        try {
          const r = await fetch(m.href, {credentials: 'include'});
          for (const i of (await r.json()).icons || []) {
            if ((i.type || '').includes('svg') || !i.src) continue;
            found.push([size(i.sizes), new URL(i.src, m.href).href]);
          }
        } catch (e) {}
      }
      found.push([180, location.origin + '/apple-touch-icon.png']);
      return found.sort((a, b) => b[0] - a[0]).map(f => f[1]);
      """
    webView.callAsyncJavaScript(js, arguments: [:], in: nil, in: .page) { result in
      let urls = ((try? result.get()) as? [String] ?? []).compactMap(URL.init(string:))
      DispatchQueue.global(qos: .userInitiated).async {
        var best: NSImage?
        for url in urls.prefix(6) {
          guard let data = try? Data(contentsOf: url), let image = NSImage(data: data),
                let rep = image.representations.max(by: { $0.pixelsWide < $1.pixelsWide })
          else { continue }
          let px = max(rep.pixelsWide, Int(image.size.width))
          if px > (best.map { Int($0.size.width) } ?? 0) {
            image.size = NSSize(width: px, height: px)
            best = image
          }
          if px >= 256 { break }
        }
        DispatchQueue.main.async { completion((best?.size.width ?? 0) >= 32 ? best : nil) }
      }
    }
  }

  /// Icône au format macOS (carré arrondi, marge de la grille Apple).
  static func writeIcns(from image: NSImage, to dest: URL) throws {
    let fm = FileManager.default
    let set = fm.temporaryDirectory.appendingPathComponent("\(UUID().uuidString).iconset")
    try fm.createDirectory(at: set, withIntermediateDirectories: true)
    defer { try? fm.removeItem(at: set) }
    for base in [16, 32, 128, 256, 512] {
      for scale in [1, 2] {
        let px = base * scale
        let name = scale == 1 ? "icon_\(base)x\(base).png" : "icon_\(base)x\(base)@2x.png"
        try png(image, size: px).write(to: set.appendingPathComponent(name))
      }
    }
    let task = Process()
    task.executableURL = URL(fileURLWithPath: "/usr/bin/iconutil")
    task.arguments = ["-c", "icns", "-o", dest.path, set.path]
    try task.run()
    task.waitUntilExit()
  }

  private static func png(_ image: NSImage, size px: Int) throws -> Data {
    guard let rep = NSBitmapImageRep(
      bitmapDataPlanes: nil, pixelsWide: px, pixelsHigh: px, bitsPerSample: 8,
      samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
      bytesPerRow: 0, bitsPerPixel: 0)
    else { throw NSError(domain: "Lecteur", code: 4) }
    let s = CGFloat(px)
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    NSGraphicsContext.current?.imageInterpolation = .high
    let body = NSRect(x: s * 0.1, y: s * 0.1, width: s * 0.8, height: s * 0.8)
    let path = NSBezierPath(roundedRect: body, xRadius: s * 0.18, yRadius: s * 0.18)

    NSGraphicsContext.saveGraphicsState()
    let shadow = NSShadow()
    shadow.shadowColor = NSColor.black.withAlphaComponent(0.3)
    shadow.shadowOffset = NSSize(width: 0, height: -s * 0.01)
    shadow.shadowBlurRadius = s * 0.025
    shadow.set()
    background(of: image).setFill()
    path.fill()
    NSGraphicsContext.restoreGraphicsState()

    path.addClip()
    // Petite icône (Netflix n'en publie qu'une de 64 px) : au centre, sur
    // la couleur de son fond, plutôt qu'agrandie et floue jusqu'au bord.
    let inset = image.size.width < 256 ? body.width * 0.17 : 0
    image.draw(in: body.insetBy(dx: inset, dy: inset), from: .zero, operation: .sourceOver, fraction: 1)
    NSGraphicsContext.restoreGraphicsState()
    guard let data = rep.representation(using: .png, properties: [:]) else {
      throw NSError(domain: "Lecteur", code: 5)
    }
    return data
  }

  /// Couleur du coin de l'image, blanc si transparente.
  private static func background(of image: NSImage) -> NSColor {
    guard let tiff = image.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff),
          let color = rep.colorAt(x: 1, y: 1), color.alphaComponent > 0.5
    else { return .white }
    return color
  }
}

// MARK: Transfert de la connexion

/// Le lecteur et chaque app ont leur propre stockage WebKit. À la création
/// d'une app, les cookies du service y passent : pas besoin de se
/// reconnecter. Fichier lisible par l'utilisateur seul, effacé à l'import.
enum CookieTransfer {
  private static func file(for bundleID: String) -> URL {
    FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
      .appendingPathComponent("Bluelium Lecteur/transfert", isDirectory: true)
      .appendingPathComponent("\(bundleID).plist")
  }

  static func export(_ service: Service, from store: WKHTTPCookieStore, to bundleID: String,
                     completion: @escaping () -> Void)
  {
    store.getAllCookies { cookies in
      let list: [[String: Any]] = cookies.filter { cookie in
        let domain = cookie.domain.hasPrefix(".") ? String(cookie.domain.dropFirst()) : cookie.domain
        return service.domains.contains { hostMatches(domain, $0) || hostMatches($0, domain) }
      }.map { c in
        var d: [String: Any] = [
          "name": c.name, "value": c.value, "domain": c.domain, "path": c.path,
          "secure": c.isSecure, "httpOnly": c.isHTTPOnly,
        ]
        if let e = c.expiresDate { d["expires"] = e }
        if let s = c.sameSitePolicy { d["sameSite"] = s.rawValue }
        return d
      }
      let url = file(for: bundleID)
      if !list.isEmpty,
         let data = try? PropertyListSerialization.data(fromPropertyList: list, format: .binary, options: 0)
      {
        try? FileManager.default.createDirectory(
          at: url.deletingLastPathComponent(), withIntermediateDirectories: true,
          attributes: [.posixPermissions: 0o700])
        FileManager.default.createFile(atPath: url.path, contents: data,
                                       attributes: [.posixPermissions: 0o600])
      }
      completion()
    }
  }

  static func importPending(into store: WKHTTPCookieStore, completion: @escaping () -> Void) {
    let url = file(for: Mode.bundleID)
    guard let data = try? Data(contentsOf: url),
          let list = try? PropertyListSerialization.propertyList(from: data, format: nil) as? [[String: Any]]
    else { return completion() }
    try? FileManager.default.removeItem(at: url)
    let group = DispatchGroup()
    for d in list {
      var p: [HTTPCookiePropertyKey: Any] = [:]
      p[.name] = d["name"]; p[.value] = d["value"]; p[.domain] = d["domain"]; p[.path] = d["path"]
      if d["secure"] as? Bool == true { p[.secure] = "TRUE" }
      if d["httpOnly"] as? Bool == true { p[HTTPCookiePropertyKey("HttpOnly")] = "TRUE" }
      if let e = d["expires"] as? Date { p[.expires] = e }
      if let s = d["sameSite"] as? String { p[.sameSitePolicy] = s }
      guard let cookie = HTTPCookie(properties: p) else { continue }
      group.enter()
      store.setCookie(cookie) { group.leave() }
    }
    group.notify(queue: .main, execute: completion)
  }
}

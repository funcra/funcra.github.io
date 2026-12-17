// Write the App Store QR code of every released app as SVG (macOS only, no dependencies).
// Run from the repository root after adding an app below:  swift tools/qr.swift
import CoreImage
import Foundation

let apps = [
    ("pitasho", "https://apps.apple.com/jp/app/id6835359271"),
    ("wayleaf", "https://apps.apple.com/jp/app/id6837157970"),
    ("sepialeaf", "https://apps.apple.com/jp/app/id6843606737"),
]
let quiet = 4  // blank modules around the code, required by the QR standard

for (slug, url) in apps {
    let filter = CIFilter(name: "CIQRCodeGenerator")!
    filter.setValue(Data(url.utf8), forKey: "inputMessage")
    filter.setValue("M", forKey: "inputCorrectionLevel")
    let image = filter.outputImage!
    let w = Int(image.extent.width), h = Int(image.extent.height)
    var pixels = [UInt8](repeating: 0, count: w * h * 4)
    CIContext().render(image, toBitmap: &pixels, rowBytes: w * 4, bounds: image.extent,
                       format: .RGBA8, colorSpace: CGColorSpaceCreateDeviceRGB())
    func dark(_ x: Int, _ y: Int) -> Bool { pixels[(y * w + x) * 4] < 128 }

    // Core Image adds its own margin: find the code itself, then add the standard one.
    let all = (0..<h).flatMap { y in (0..<w).filter { dark($0, y) }.map { ($0, y) } }
    let x0 = all.map(\.0).min()!, x1 = all.map(\.0).max()!, y0 = all.map(\.1).min()!
    let size = x1 - x0 + 1 + quiet * 2
    let path = all.map { "M\($0.0 - x0 + quiet) \($0.1 - y0 + quiet)h1v1h-1z" }.joined()
    let svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 \(size) \(size)" shape-rendering="crispEdges">\
    <rect width="\(size)" height="\(size)" fill="#fff"/><path d="\(path)"/></svg>

    """
    let out = "assets/apps/\(slug)/qr.svg"
    try svg.write(toFile: out, atomically: true, encoding: .utf8)
    print(out, "\(size)x\(size)")
}

// Draws the Funcra mark (same shapes as favicon.svg) into the PNG and ICO icons
// that phones and older browsers need. Run from the repository root:
//   swift tools/icons.swift
import AppKit

let navy = CGColor(srgbRed: 0x1f / 255, green: 0x2a / 255, blue: 0x44 / 255, alpha: 1)
let orange = CGColor(srgbRed: 0xf2 / 255, green: 0xa9 / 255, blue: 0x3b / 255, alpha: 1)

/// Renders the 64×64 mark at `size` pixels. `rounded` keeps the corners of
/// favicon.svg; without it the square is filled edge to edge (iOS rounds it itself).
func png(_ size: Int, rounded: Bool) -> Data {
    let alpha = rounded ? CGImageAlphaInfo.premultipliedLast : .noneSkipLast
    let ctx = CGContext(data: nil, width: size, height: size, bitsPerComponent: 8, bytesPerRow: 0,
                        space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: alpha.rawValue)!
    let s = CGFloat(size) / 64
    ctx.translateBy(x: 0, y: CGFloat(size))
    ctx.scaleBy(x: s, y: -s)  // SVG coordinates: origin top left
    ctx.setFillColor(navy)
    if rounded {
        ctx.addPath(CGPath(roundedRect: CGRect(x: 0, y: 0, width: 64, height: 64),
                           cornerWidth: 15, cornerHeight: 15, transform: nil))
        ctx.fillPath()
    } else {
        ctx.fill(CGRect(x: 0, y: 0, width: 64, height: 64))
    }
    ctx.setStrokeColor(.white)
    ctx.setLineWidth(7)
    ctx.setLineCap(.round)
    ctx.move(to: CGPoint(x: 38, y: 13.5))
    ctx.addCurve(to: CGPoint(x: 28, y: 23.5), control1: CGPoint(x: 31.5, y: 13.5), control2: CGPoint(x: 28, y: 17.1))
    ctx.addLine(to: CGPoint(x: 28, y: 50))
    ctx.move(to: CGPoint(x: 19.5, y: 29.5))
    ctx.addLine(to: CGPoint(x: 36.5, y: 29.5))
    ctx.strokePath()
    ctx.setFillColor(orange)
    ctx.fillEllipse(in: CGRect(x: 41, y: 41.5, width: 9, height: 9))
    return NSBitmapImageRep(cgImage: ctx.makeImage()!).representation(using: .png, properties: [:])!
}

/// An ICO file holding PNG images (supported by every current browser).
func ico(_ sizes: [Int]) -> Data {
    let images = sizes.map { png($0, rounded: true) }
    var d = Data()
    func u16(_ v: Int) { d.append(contentsOf: [UInt8(v & 0xff), UInt8(v >> 8 & 0xff)]) }
    func u32(_ v: Int) { u16(v & 0xffff); u16(v >> 16) }
    u16(0); u16(1); u16(sizes.count)
    var offset = 6 + 16 * sizes.count
    for (size, image) in zip(sizes, images) {
        d.append(contentsOf: [UInt8(size % 256), UInt8(size % 256), 0, 0])
        u16(1); u16(32); u32(image.count); u32(offset)
        offset += image.count
    }
    images.forEach { d.append($0) }
    return d
}

try png(180, rounded: false).write(to: URL(fileURLWithPath: "apple-touch-icon.png"))
try png(192, rounded: true).write(to: URL(fileURLWithPath: "icon-192.png"))
try ico([16, 32, 48]).write(to: URL(fileURLWithPath: "favicon.ico"))
print("wrote apple-touch-icon.png, icon-192.png, favicon.ico")

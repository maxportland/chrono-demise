// The HUD samples these sprites at twice their design size.
import AppKit
import Foundation
let out = URL(fileURLWithPath: CommandLine.arguments[1])
func col(_ hex:Int,_ a:CGFloat=1)->NSColor {
    NSColor(srgbRed: CGFloat(hex>>16)/255,green:CGFloat((hex>>8)&255)/255,blue:CGFloat(hex&255)/255,alpha:a)
}
let water = col(0x63f5ea), dark=col(0x041c26), snow=col(0xf4fdff), mist=col(0xb9d2dc), peach=col(0xffb173)
func atlas(_ name:String,_ h:Int=1024,_ draw:()->Void) throws {
    let bitmap=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:2048,pixelsHigh:h*2,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
    let ctx=NSGraphicsContext(bitmapImageRep:bitmap)!.cgContext
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(cgContext:ctx,flipped:true)
    ctx.translateBy(x:0,y:CGFloat(h)*2)
    ctx.scaleBy(x:2,y:-2)
    draw()
    NSGraphicsContext.restoreGraphicsState()
    try bitmap.representation(using:.png,properties:[:])!.write(to:out.appendingPathComponent(name+".png"))
}
func origin(_ x:CGFloat,_ y:CGFloat,_ block:()->Void) {
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current!.cgContext.translateBy(x:x,y:y)
    block()
    NSGraphicsContext.restoreGraphicsState()
}
func text(_ s:String,_ x:CGFloat,_ y:CGFloat,_ size:CGFloat,_ ink:NSColor,_ font:String="AvenirNext-DemiBold",_ track:CGFloat=0,center:Bool=false) {
    let face=NSFont(name:font,size:size) ?? NSFont.boldSystemFont(ofSize:size)
    let label=NSAttributedString(string:s,attributes:[.font:face,.foregroundColor:ink,.kern:track])
    label.draw(at:NSPoint(x:x-(center ? label.size().width/2:0),y:y-label.size().height/2))
}
func poly(_ ink:NSColor,_ width:CGFloat,_ coords:CGFloat...) {
    let p=NSBezierPath()
    p.move(to:NSPoint(x:coords[0],y:coords[1]))
    for i in stride(from:2,to:coords.count,by:2){p.line(to:NSPoint(x:coords[i],y:coords[i+1]))}
    if width==0 {p.close();ink.setFill();p.fill()} else {p.lineJoinStyle = .round;p.lineCapStyle = .round;p.lineWidth=width;ink.setStroke();p.stroke()}
}
func box(_ c:NSColor,_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat) {
    c.setFill();NSBezierPath(rect:NSRect(x:x,y:y,width:w,height:h)).fill()
}
func rings(_ c:NSColor,_ x:CGFloat,_ y:CGFloat,_ r:CGFloat,_ width:CGFloat=2.4) {
    let p=NSBezierPath(ovalIn:NSRect(x:x-r,y:y-r,width:2*r,height:2*r))
    p.lineWidth=width;c.setStroke();p.stroke()
}
func arrow(_ c:NSColor,_ x:CGFloat,_ y:CGFloat,_ s:CGFloat) {
    poly(c,2.5,x-4*s,y-7,x+3*s,y,x-4*s,y+7)
}
func mark(_ row:Int,_ c:NSColor) {
    switch row {
    case 0: poly(c,0,-8,-13,13,0,-8,13)
    case 1,9:
        let p=NSBezierPath()
        p.appendArc(withCenter:NSPoint(x:0,y:0),radius:11,startAngle:208,endAngle:494,clockwise:false)
        c.setStroke();p.lineWidth=2.7;p.stroke()
        poly(c,2.6,-11,-13,-10,-4,-1,-5)
    case 2:
        for i in 0...2 {let y=CGFloat(i-1)*9;let x:CGFloat=i==1 ? 5:-5
            poly(c,2.2,-12,y,x-3,y);poly(c,2.2,x+3,y,12,y);rings(c,x,y,3)}
    case 3,10:
        poly(c,2.4,0,-11,-11,-11,-11,11,0,11);poly(c,2.4,-3,0,13,0);poly(c,2.4,7,-6,13,0,7,6)
    case 4: poly(c,0,-13,-5,-8,-5,0,-12,0,12,-8,5,-13,5);poly(c,2.4,5,-5,8,0,5,5);poly(c,2.4,10,-9,14,0,10,9)
    case 5: rings(c,0,0,9);rings(c,0,0,1.5);poly(c,2,0,-14,0,-7);poly(c,2,0,7,0,14);poly(c,2,-14,0,-7,0);poly(c,2,7,0,14,0)
    case 6: poly(c,2.4,0,-12,0,12);poly(c,2.4,-6,-6,0,-12,6,-6);poly(c,2.4,-6,6,0,12,6,6)
    default: poly(c,2.6,11,0,-11,0);poly(c,2.6,-3,-8,-11,0,-3,8)
    }
}
try atlas("T_PauseRows") {
    let labels=["Resume","Restart Level","Settings","Quit Game","Sound effects","Look sensitivity","Invert Y-axis","Back","Cancel","Restart Level","Quit Game"]
    for (i,s) in labels.enumerated() {
        for on in [false,true] {
            origin(on ? 512:0,CGFloat(i)*80){
                let hi = i>8 ? peach : water
                let ink = on ? dark : snow
                let accent = on ? dark : (i>8 ? peach:water)
                poly(on ? hi:col(0x112d40,0.91),0,1,3,511,3,511,61,495,77,1,77)
                if !on {poly(col(0x5491a4,0.38),1,1,4,510,4,510,60,494,76,1,76,1,4)}
                box(on ? dark:col(0x457d8a),on ? 6:1,23,on ? 3:2,34)
                origin(43,40){mark(i,accent)}
                text(s,77,40,25,ink,on ? "AvenirNext-Bold":"AvenirNext-DemiBold",-0.5)
                if (4...6).contains(i) {
                    arrow(accent,330,40,-1);arrow(accent,471,40,1)
                } else {
                    arrow(on ? dark:mist,471,40,1)
                    if on {arrow(dark,459,40,1)}
                }
            }
        }
    }
}
let brandFolder=URL(fileURLWithPath:#filePath).deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent().appendingPathComponent("Source/Brand")
guard let identity=NSImage(contentsOf:brandFolder.appendingPathComponent("Wordmark.png")) else {
    fatalError("Generate the Chrono Demise artwork with DockIcon.swift --brand first")
}
try atlas("T_PauseType") {
    let mapName = "Prehistoric Period Forest Clearing"
    let title = ["Paused","Settings","Restart level?","Quit game?"]
    let desc = [mapName, "Changes save automatically",
                "Return to the start of \(mapName)?",
                "Exit \(mapName) to the desktop?"]
    let descSize: [CGFloat] = [22, 20, 19, 19]
    for i in 0..<4 {
        origin(CGFloat(i%2)*512,CGFloat(i/2)*192) {
            identity.draw(in:NSRect(x:2,y:2,width:310,height:34),from:.zero,operation:.sourceOver,fraction:1,respectFlipped:true,hints:[.interpolation:NSImageInterpolation.high.rawValue])
            poly(col(0x83edf3,0.42),1,324,19,467,19)
            for j in 0..<3 { let x=CGFloat(j)*10+478;poly(water,3,x,25,x+5,13) }
            text(title[i],4,91,i==2 ? 61:72,snow,"AvenirNext-HeavyItalic",-2)
            if i==0 {
                poly(water,2.0,4,160,14,143,24,160,4,160)
                poly(water,2.0,17,148,22,140,34,160,24,160)
            }
            text(desc[i],i==0 ? 48:3,151,descSize[i],mist,"AvenirNext-Medium",0)
        }
    }
    for i in 0...2 {
        origin(i==2 ? 384:CGFloat(i)*512,i==2 ? 480:384) {
            poly(col(0x91cddb,0.4),1,2,5,509,5)
            func keycap(_ x:CGFloat,_ w:CGFloat,_ label:String) {
                let p=NSBezierPath(roundedRect:NSRect(x:x,y:26,width:w,height:30),xRadius:5,yRadius:5)
                col(0x81afc0,0.72).setStroke();p.lineWidth=1.5;p.stroke()
                text(label,x+w/2,41,15,snow,"AvenirNext-Bold",0,center:true)
            }
            keycap(2,53,i==1 ? "←  →":"↑  ↓")
            text(i==1 ? "Adjust":"Move",66,41,17,mist)
            keycap(151,91,"Enter / A")
            text("Select",254,41,17,mist)
            keycap(339,78,"Esc / B")
            text(i==0 ? "Resume":"Back",429,41,17,mist)
        }
    }
    for (i,s) in ["0%","25%","50%","75%","100%","125%","150%","Off","On"].enumerated(){
        for active in [false,true] {
            origin(active ? 144:0,480+CGFloat(i)*56){
                text(s,72,28,23,active ? dark:water,"AvenirNext-Bold",0,center:true)
            }
        }
    }
}
try atlas("T_PauseShade",32) {
    let cg = NSGraphicsContext.current!.cgContext
    let colors = [col(0x04111e,0.99),col(0x031827,0.93),col(0x021729,0.37),col(0x021423,0.15)].map{$0.cgColor}
    let g = CGGradient(colorsSpace:CGColorSpace(name:CGColorSpace.sRGB)!,colors:colors as CFArray,locations:[0,0.30,0.61,1])!
    cg.drawLinearGradient(g,start:.zero,end:CGPoint(x:1024,y:0),options:[])
}



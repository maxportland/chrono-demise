// The HUD samples these sprites at twice their design size.
import AppKit
import Foundation
let out = URL(fileURLWithPath: CommandLine.arguments[1])
func col(_ hex:Int,_ a:CGFloat=1)->NSColor {
    NSColor(srgbRed: CGFloat(hex>>16)/255,green:CGFloat((hex>>8)&255)/255,blue:CGFloat(hex&255)/255,alpha:a)
}
let water = col(0x63f5ea), dark=col(0x041c26), snow=col(0xf4fdff), mist=col(0xb9d2dc), peach=col(0xffb173)
func atlas(_ name:String,_ h:Int=1024,_ draw:()->Void) throws {
    let bitmap=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:512,pixelsHigh:h*2,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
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
// Left face button is highlighted, independent of the controller's lettering.
try atlas("T_MountPrompt",256) {
    for (i,title) in ["DISMOUNT","MOUNT T-REX","MOVE TO ITS SIDE","NEED CLEAR SPACE"].enumerated(){
        origin(128,CGFloat(32+64*i)){
            let hint=i>=2
            let accent=hint ? peach:water
            let w:CGFloat=hint ? 116:111
            poly(col(0x03111d,0.89),0,-w+11,-22,w,-22,w,10,w-11,22,-w,22,-w,-11)
            poly(accent,0,-w,-10,-w+11,-22,-w+17,-22,-w,-4)
            poly(accent,0,w,10,w-11,22,w-17,22,w,4)
            if !hint{
                let key=NSBezierPath(roundedRect:NSRect(x:-94,y:-12,width:24,height:24),xRadius:4,yRadius:4)
                accent.setFill();key.fill()
                text("E",-82,0,17,dark,"AvenirNext-Bold",0,center:true)
                for (x,y) in [(-54,0),(-45,-9),(-45,9),(-36,0)] {
                    if x == -54 {
                        accent.setFill()
                        NSBezierPath(ovalIn:NSRect(x:-59,y:-5,width:10,height:10)).fill()
                    }else{rings(mist,CGFloat(x),CGFloat(y),3.4,1.55)}
                }
                box(col(0x92ceca,0.42),-19,-11,1,22)
            }
            text(title,hint ? 0:42,0.4,hint ? 15:14.4,hint ? peach:snow,"AvenirNext-Bold",0.82,center:true)
        }
    }
}

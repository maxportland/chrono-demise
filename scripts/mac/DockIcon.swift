// Chrono Demise. Core Graphics artwork for the game, menus and macOS app.
import AppKit
import Foundation

let dir = URL(fileURLWithPath: CommandLine.arguments[1])
let rgb = CGColorSpace(name: CGColorSpace.sRGB)!
func pt(_ x:CGFloat,_ y:CGFloat)->CGPoint { CGPoint(x:x,y:y) }
func color(_ n:Int, _ alpha:CGFloat=1) -> CGColor {
    CGColor(colorSpace:rgb, components:[CGFloat(n >> 16)/255, CGFloat((n>>8)&255)/255, CGFloat(n&255)/255,alpha])!
}
let ink=0x061222, ice=0x75f8ec, fire=0xff794d, sun=0xffc178, snow=0xf0fff9
func render(_ filename:String, _ w:Int,_ h:Int, _ designWidth:CGFloat,_ draw:(CGContext)->Void) throws {
    let ctx=CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:0,space:rgb,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.translateBy(x:0,y:CGFloat(h))
    let k=CGFloat(w)/designWidth
    ctx.scaleBy(x:k,y:-k)
    draw(ctx)
    let image = NSBitmapImageRep(cgImage:ctx.makeImage()!)
    let data = image.representation(using:.png,properties:[:])!
    try data.write(to:dir.appendingPathComponent(filename))
}
extension CGContext {
    func poly(_ n:Int,_ xy:[CGFloat]) {
        setFillColor(color(n))
        beginPath()
        move(to:pt(xy[0],xy[1]))
        for i in stride(from:2,to:xy.count,by:2) { addLine(to:pt(xy[i],xy[i+1])) }
        closePath()
        fillPath()
    }
    func line(_ c:Int,_ width:CGFloat,_ p:CGPoint,_ q:CGPoint,_ a:CGFloat=1){
        setStrokeColor(color(c,a));setLineWidth(width)
        move(to:p);addLine(to:q);strokePath()
    }
    func fade(_ a:Int,_ b:Int,_ start:CGPoint,_ end:CGPoint) {
        let g=CGGradient(colorsSpace:rgb,colors:[color(a),color(b)] as CFArray,locations:[0,1])!
        drawLinearGradient(g,start:start,end:end,options:[.drawsBeforeStartLocation,.drawsAfterEndLocation])
    }
    func glow(_ x:CGFloat,_ y:CGFloat,_ radius:CGFloat,_ n:Int,_ opacity:CGFloat) {
        let g=CGGradient(colorsSpace:rgb,colors:[color(n,opacity),color(n,0)] as CFArray,locations:[0,1])!
        drawRadialGradient(g,startCenter:pt(x,y),startRadius:0,endCenter:pt(x,y),endRadius:radius,options:[])
    }
}

// The lettering uses a forward slant and clipped corners. Each outline is on an 80-unit cap height.
func word(_ ctx:CGContext,_ s:String,_ x:CGFloat,_ y:CGFloat,_ target:CGFloat,_ height:CGFloat,_ c:Int){
    let forms:[Character:[[CGFloat]]] = [
        "C":[[14,0,70,0,70,18,21,18,21,62,70,62,70,80,14,80,0,66,0,14]],
        "H":[[0,0,21,0,21,31,51,31,51,0,72,0,72,80,51,80,51,49,21,49,21,80,0,80]],
        "R":[[0,0,60,0,72,12,72,39,61,50,55,50,76,80,51,80,31,51,21,51,21,80,0,80],[21,17,51,17,51,34,21,34]],
        "O":[[14,0,60,0,74,14,74,66,60,80,14,80,0,66,0,14],[21,18,53,18,53,62,21,62]],
        "N":[[0,0,21,0,54,45,54,0,74,0,74,80,54,80,20,35,20,80,0,80]],
        "D":[[0,0,55,0,73,18,73,62,55,80,0,80],[21,18,46,18,52,24,52,56,46,62,21,62]],
        "E":[[0,0,68,0,68,17,21,17,21,31,60,31,60,48,21,48,21,63,68,63,68,80,0,80]],
        "M":[[0,0,24,0,45,38,66,0,90,0,90,80,69,80,69,35,50,68,40,68,21,35,21,80,0,80]],
        "I":[[0,0,22,0,22,80,0,80]],
        "S":[[14,0,72,0,72,18,21,18,21,30,60,30,73,43,73,66,59,80,0,80,0,62,52,62,52,49,13,49,0,36,0,14]]
    ]
    let letters=s.map{forms[$0]!}
    let widths=letters.map{$0[0].enumerated().filter{$0.offset % 2 == 0}.map{$0.element}.max()!}
    let spacing:CGFloat=9
    let span=widths.reduce(0,+)+spacing*CGFloat(widths.count-1)
    ctx.saveGState()
    ctx.translateBy(x:x+height*0.175,y:y)
    ctx.concatenate(CGAffineTransform(a:target/span,b:0,c:-0.175*height/80,d:height/80,tx:0,ty:0))
    ctx.setFillColor(color(c))
    for (i,glyph) in letters.enumerated(){
        ctx.beginPath()
        for points in glyph {
            ctx.move(to:pt(points[0],points[1]))
            for j in stride(from:2,to:points.count,by:2){ctx.addLine(to:pt(points[j],points[j+1]))}
            ctx.closePath()
        }
        ctx.drawPath(using:.eoFill)
        ctx.translateBy(x:widths[i]+spacing,y:0)
    }
    ctx.restoreGState()
}

func hourglass(_ g:CGContext,_ x:CGFloat,_ y:CGFloat,_ h:CGFloat){
    g.saveGState()
    g.translateBy(x:x,y:y);g.scaleBy(x:h/100,y:h/100)
    g.poly(ice,[13,0,100,0,52,46,45,37,66,16,28,16,57,54,44,66,9,19])
    g.poly(fire,[87,100,0,100,48,54,55,63,34,84,72,84,43,46,56,34,91,81])
    g.restoreGState()
}
func beast(_ ctx:CGContext) {
    let sea=0x133c53, jade=0x107981, teal=0x53e6db, mint=0xff6b3c, cream=0xfff8de
    func shape(_ n:Int,_ xy:CGFloat...) {ctx.poly(n,xy)}
    // Silhouette, crest and throat.
    shape(ink,70,670,181,540,215,444,248,468,259,377,300,401,332,318,358,329,437,253,500,251,532,278,598,276,631,302,803,340,855,385,870,463,854,513,815,526,785,511,731,505,672,514,573,507,511,548,724,642,780,628,812,653,806,695,769,729,627,745,551,731,489,826,468,949,74,950)
    shape(sea,74,769,217,595,249,535,299,486,385,462,448,517,380,613,346,724,209,945,72,945)
    shape(jade,65,722,235,529,271,420,307,440,341,356,383,361,451,275,493,272,526,299,589,299,621,324,793,359,833,397,842,438,754,419,641,433,528,456,425,425,357,470,284,505)
    shape(teal,145,634,280,458,363,367,452,275,493,272,526,299,589,299,621,324,792,359,818,384,625,356,512,329,450,332,354,426)
    shape(sea,590,378,697,393,738,425,643,433,543,456)
    shape(ink,725,397,775,389,800,406,769,421)
    shape(ink,389,350,536,341,559,370,500,429,441,415)
    shape(mint,420,361,529,362,492,396,453,390)
    shape(0xffffff,442,366,491,367,471,382)
    shape(teal,319,565,369,487,404,477,428,508,397,569,350,602)
    shape(ink,332,565,376,503,399,501,405,517,379,556,346,579)
    // Upper and lower jaw plates.
    shape(sea,461,495,518,472,681,461,800,452,845,470,829,492,762,479,674,489,568,481,498,523)
    shape(ink,521,498,552,571,598,517,626,563,669,516,681,514,714,563,747,517,755,521,792,570,824,499,779,488,545,488)
    shape(cream,544,500,588,498,557,542)
    shape(cream,607,502,649,500,629,537)
    shape(cream,686,498,734,496,712,538)
    shape(cream,758,497,807,502,791,544)
    shape(ink,542,607,603,554,616,604,670,574,684,629,736,595,750,649,779,629,790,679,663,678)
    shape(cream,576,594,598,572,608,610)
    shape(cream,635,617,663,594,670,628)
    shape(cream,697,636,728,615,737,653)
    shape(jade,465,564,664,657,784,668,750,700,620,708,545,688)
    shape(sea,464,603,535,687,426,833,374,938,293,937,350,812)
    shape(teal,101,781,260,616,315,596,225,734,114,791)
    shape(jade,80,881,274,721,202,831,122,889)
    shape(ink,260,941,370,707,464,607,376,749,301,946)
}

func dial(_ g:CGContext,_ x:CGFloat,_ y:CGFloat,_ size:CGFloat,_ small:Bool=false){
    g.saveGState()
    g.translateBy(x:x,y:y);g.scaleBy(x:size/1024,y:size/1024)
    func polar(_ a:CGFloat,_ r:CGFloat)->CGPoint {pt(512+cos(a)*r,512+sin(a)*r)}
    func arc(_ r:CGFloat,_ width:CGFloat,_ n:Int,_ a:CGFloat,_ b:CGFloat){
        g.setLineWidth(width); g.setStrokeColor(color(n))
        g.addArc(center:pt(512,512),radius:r,startAngle:a * .pi / 180,endAngle:b * .pi / 180,clockwise:false)
        g.strokePath()
    }
    g.glow(555,418,498,0xfe582d,0.3)
    g.glow(350,650,490,0x17cad0,0.27)
    g.saveGState()
    g.addEllipse(in:CGRect(x:170,y:170,width:684,height:684))
    g.clip()
    g.fade(0xff5038,0xffda81,pt(530,200),pt(686,762))
    g.glow(723,409,283,0xffeca0,0.78)
    if !small {
        for y in stride(from:470, through:820,by:30) {
            let a=CGFloat(y)
            g.line(ink,(a-470)*0.049+2,pt(120,a),pt(900,a),0.35)
        }
    }
    g.saveGState()
    g.translateBy(x:2,y:64);g.scaleBy(x:0.94,y:0.91)
    beast(g)
    g.restoreGState()
    g.restoreGState()
    arc(341,small ? 24:11,ink,0,360)
    arc(365,small ? 21:12,fire,-72,20)
    arc(365,small ? 21:12,ice,24,141)
    arc(365,small ? 21:12,ice,149,249)
    arc(365,small ? 21:12,snow,253,283)
    if !small {
        for i in 0..<60 {
            let big = (i % 5 == 0)
            let angle = CGFloat(i) * .pi/30
            g.line(big ? snow:0x528897,big ? 9:3,polar(angle,381),polar(angle,big ? 407:391))
        }
    }
    g.poly(snow,[485,166,539,166,512,218])
    g.poly(fire,[485,856,539,856,512,811])
    g.restoreGState()
}

func badge(_ g:CGContext,_ sz:Int) {
    let frame=CGPath(roundedRect:CGRect(x:93,y:93,width:838,height:838),cornerWidth:186,cornerHeight:186,transform:nil)
    g.addPath(frame);g.clip()
    g.fade(0x123747,0x030816,pt(255,93),pt(641,915))
    dial(g,0,0,1024,sz<100)
    g.addPath(frame);g.setLineWidth(11);g.setStrokeColor(color(0xb0fbff,0.2));g.strokePath()
}
func splash(_ g:CGContext){
    g.fade(0x061222,0x092735,pt(0,110),pt(1000,430))
    g.glow(285,260,380,0x086679,0.20)
    g.glow(907,71,417,0xdf5836,0.20)
    for i in 0..<210 {
        let x=CGFloat((i*271+93)%1000)
        let y=CGFloat((i*97+i*i*13)%500)
        let n:CGFloat=i%12==0 ? 11:1.5
        g.line(i%5==0 ? fire:ice,i%3==0 ? 1.25:0.7,pt(x,y),pt(x+n,y),0.32)
    }
    for i in 0..<14 {
        let a = CGFloat(i)
        g.line(ice,1,pt(660 + 27*a,0),pt(254 + 27*a,500),0.048)
        g.line(fire,1,pt(531+32*a,436),pt(549+32*a,436),0.4)
    }
    // Distant, faceted mountain ridges.
    g.poly(0x0a2f40,[0,402,145,363,235,393,381,351,420,359,504,298,575,344,711,295,774,369,891,291,1000,322,1000,500,0,500])
    g.poly(0x0a2232,[0,417,48,405,171,421,247,393,323,406,476,364,586,412,729,326,875,396,982,340,1000,351,1000,500,0,500])
    g.poly(ink,[0,448,142,428,207,440,363,416,549,465,677,411,890,482,1000,413,1000,500,0,500])
    dial(g,493,-18,536)
    hourglass(g,67,75,44)
    g.line(ice,1.5,pt(126,97),pt(468,97),0.46)
    for i in 0..<3 { let x = CGFloat(484+i*10);g.line(ice,4,pt(x,104),pt(x+6,90)) }
    word(g,"CHRONO",64,149,421,77,snow)
    word(g,"DEMISE",49,239,421,77,fire)
    g.line(fire,3,pt(51,349),pt(109,349))
    g.line(ice,1,pt(118,349),pt(466,349),0.38)
    for x in stride(from:0,through:1020,by:13) {
        g.line(ice,0.85,pt(CGFloat(x),499),pt(CGFloat(x),x%65==0 ? 483:492),0.34)
    }
}
if CommandLine.arguments.contains("--brand"){
    try render("Wordmark.png",1312,144,328){ g in
        hourglass(g,1,2,32)
        word(g,"CHRONO",47,7,130,22,snow)
        word(g,"DEMISE",190,7,129,22,fire)
    }
    try render("ChronoDemise.png",1600,800,1000,splash)
    try render("Launch.png",1000,500,1000,splash)
    try render("Dock.png",1024,1024,1024){g in badge(g,1024)}
    try render("Preview.png",256,256,1024){g in badge(g,256)}
} else {
    for base in [16,32,128,256,512] {
        for ratio in [1,2] {
            let suffix=ratio==1 ? "":"@2x"
            try render("icon_\(base)x\(base)\(suffix).png",base*ratio,base*ratio,1024) {g in badge(g,base*ratio)}
        }
    }
}

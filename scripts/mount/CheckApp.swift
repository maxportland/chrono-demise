import AppKit
import ScreenCaptureKit

@main struct CheckApp {
    @MainActor static func main() async throws {
        _ = NSApplication.shared
        guard let pid=Int32(CommandLine.arguments.last ?? ""), let app=NSRunningApplication(processIdentifier:pid),
              app.bundleIdentifier=="local.maxdavis.ChronoDemise",
              app.bundleURL?.path=="/Applications/Chrono Demise.app", app.isActive,
              CGPreflightScreenCaptureAccess(),CGPreflightPostEventAccess() else {print("No active game");return}
        var window:SCWindow?
        for _ in 0..<15 {
            let content=try await SCShareableContent.excludingDesktopWindows(true,onScreenWindowsOnly:true)
            let wins=content.windows.filter{$0.owningApplication?.processID==pid}
            if let win=wins.max(by:{$0.frame.width<$1.frame.width}),win.frame.width>600 {
                window=win
                break
            }
            try await Task.sleep(nanoseconds:1_000_000_000)
        }
        guard let game=window else {print("No game window");return}
        try await Task.sleep(nanoseconds:1_750_000_000)
        let filter=SCContentFilter(desktopIndependentWindow:game)
        let config=SCStreamConfiguration()
        config.showsCursor=false
        config.width=1280
        config.height=Int(round(1280*game.frame.height/game.frame.width))
        func grab(_ label:String) async throws {
            let image=try await SCScreenshotManager.captureImage(contentFilter:filter,configuration:config)
            let png=NSBitmapImageRep(cgImage:image).representation(using:.png,properties:[:])!
            try png.write(to:URL(fileURLWithPath:"build/mount/"+label+".png"))
            print(label,game.frame.size)
        }
        func press(_ code: CGKeyCode,_ ms:UInt64) async throws{
            guard app.isActive else{return}
            let e=CGEvent(keyboardEventSource:nil,virtualKey:code,keyDown:true)
            e?.flags=[]
            e?.postToPid(pid)
            try await Task.sleep(nanoseconds:ms*1_000_000)
            let up=CGEvent(keyboardEventSource:nil,virtualKey:code,keyDown:false)
            up?.flags=[]
            up?.postToPid(pid)
        }
        try await grab("Started")
        try await press(14,130)
        try await Task.sleep(nanoseconds:4_090_000_000)
        try await grab("OnFoot")
        try await press(13,650)
        try await Task.sleep(nanoseconds:350_000_000)
        try await grab("Walked")
        try await press(14,130)
        try await Task.sleep(nanoseconds:4_690_000_000)
        try await grab("Remounted")
    }
}

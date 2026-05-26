import SwiftUI

@main
struct ShakeCheckAppleApp: App {
    @State private var manifest = AppNodeManifest.handheld(nodeId: "apple-handheld-dev")

    var body: some Scene {
        WindowGroup {
            HuntDashboardView(manifest: manifest)
        }
    }
}

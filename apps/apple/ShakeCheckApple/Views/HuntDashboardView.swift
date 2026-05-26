import SwiftUI

struct HuntDashboardView: View {
    let manifest: AppNodeManifest
    @State private var huntState = HuntState.preview

    var body: some View {
        TabView {
            NavigationStack {
                huntContent
                    .navigationTitle("Blind Hunt")
            }
            .tabItem {
                Label("Hunt", systemImage: "scope")
            }

            NavigationStack {
                serverContent
                    .navigationTitle("Handheld Server")
            }
            .tabItem {
                Label("Server", systemImage: "antenna.radiowaves.left.and.right")
            }

            NavigationStack {
                safetyContent
                    .navigationTitle("Safety")
            }
            .tabItem {
                Label("Safety", systemImage: "shield")
            }
        }
    }

    private var huntContent: some View {
        List {
            Section("Current Epoch") {
                statRow("Nearby peers", "\(huntState.nearbyPeers)")
                statRow("Physical score", huntState.physicalScore.formatted(.number.precision(.fractionLength(2))))
                statRow("Bingos", "\(huntState.bingoCount)")
            }

            Section("Action") {
                Button("Start foreground hunt") {
                    huntState.nearbyPeers += 1
                }
                .disabled(!huntState.canHunt)

                if !huntState.canHunt {
                    Text("Physical confidence is below instant hunt threshold. Use QR/NFC fallback or keep hunting foreground.")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }
            }
        }
    }

    private var serverContent: some View {
        List {
            Section("Manifest") {
                statRow("Role", manifest.role.rawValue)
                statRow("Protocol", manifest.protocolVersion)
                statRow("Modes", manifest.modes.map(\.rawValue).joined(separator: ", "))
            }

            Section("Local queue") {
                statRow("Pending receipts", "\(huntState.pendingReceipts)")
                statRow("Hardware key", manifest.supportsHardwareKey ? "ready" : "missing")
                statRow("Active challenge", manifest.supportsActiveChallenge ? "ready" : "missing")
            }
        }
    }

    private var safetyContent: some View {
        List {
            Section("Rules") {
                Text("Do not reveal exact treasure locations.")
                Text("Do not upload raw GPS, Bluetooth identifiers, or social graph data.")
                Text("High-value checks require PC Vault or settlement confirmation.")
            }
        }
    }

    private func statRow(_ title: String, _ value: String) -> some View {
        HStack {
            Text(title)
            Spacer()
            Text(value)
                .foregroundStyle(.secondary)
        }
    }
}

#Preview {
    HuntDashboardView(manifest: .handheld(nodeId: "preview-apple"))
}

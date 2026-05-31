import Combine
import CoreBluetooth
import Foundation

enum EncounterScanState: Equatable {
    case idle
    case waitingForBluetooth
    case scanning
    case stopped
    case failed(String)
}

struct EncounterPeer: Equatable, Identifiable {
    let id: String
    let rotatingPseudonym: String
    let rssi: Int
    let observedAtMillis: Int64
}

protocol ForegroundEncounterScanning {
    var state: EncounterScanState { get }
    var peers: [EncounterPeer] { get }
    func startForegroundScan(epochId: String)
    func stop()
}

final class CoreBluetoothForegroundScanner: NSObject, ObservableObject, ForegroundEncounterScanning {
    @Published private(set) var state: EncounterScanState = .idle
    @Published private(set) var peers: [EncounterPeer] = []

    private var central: CBCentralManager?
    private let serviceUuid = CBUUID(string: "7F61B3D4-44A9-4F87-9D94-4D9B2D36F010")
    private var activeEpochId: String?

    func startForegroundScan(epochId: String) {
        activeEpochId = epochId
        if central == nil {
            central = CBCentralManager(delegate: self, queue: .main)
            state = .waitingForBluetooth
            return
        }
        beginScanIfReady()
    }

    func stop() {
        central?.stopScan()
        state = .stopped
    }

    private func beginScanIfReady() {
        guard let central else { return }
        guard central.state == .poweredOn else {
            state = .waitingForBluetooth
            return
        }
        central.scanForPeripherals(
            withServices: [serviceUuid],
            options: [CBCentralManagerScanOptionAllowDuplicatesKey: true]
        )
        state = .scanning
    }

    private func observe(advertisementData: [String: Any], rssi: NSNumber) {
        guard let serviceData = advertisementData[CBAdvertisementDataServiceDataKey] as? [CBUUID: Data],
              let data = serviceData[serviceUuid],
              let rotatingPseudonym = Self.decodeRotatingPseudonym(data) else {
            return
        }
        let now = Int64(Date().timeIntervalSince1970 * 1000)
        let peer = EncounterPeer(
            id: "\(rotatingPseudonym)-\(now)",
            rotatingPseudonym: rotatingPseudonym,
            rssi: rssi.intValue,
            observedAtMillis: now
        )
        peers.append(peer)
        if peers.count > 512 {
            peers.removeFirst(peers.count - 512)
        }
    }

    private static func decodeRotatingPseudonym(_ data: Data) -> String? {
        guard data.count >= 15 else { return nil }
        guard data[0] == 0x53, data[1] == 0x43 else { return nil }
        return data[3..<11].map { String(format: "%02x", $0) }.joined()
    }
}

extension CoreBluetoothForegroundScanner: CBCentralManagerDelegate {
    func centralManagerDidUpdateState(_ central: CBCentralManager) {
        switch central.state {
        case .poweredOn:
            beginScanIfReady()
        case .poweredOff:
            state = .failed("bluetooth_powered_off")
        case .unauthorized:
            state = .failed("bluetooth_unauthorized")
        case .unsupported:
            state = .failed("bluetooth_unsupported")
        default:
            state = .waitingForBluetooth
        }
    }

    func centralManager(
        _ central: CBCentralManager,
        didDiscover peripheral: CBPeripheral,
        advertisementData: [String: Any],
        rssi RSSI: NSNumber
    ) {
        observe(advertisementData: advertisementData, rssi: RSSI)
    }
}

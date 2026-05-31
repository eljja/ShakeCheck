import Combine
import CoreBluetooth
import Foundation

enum EncounterAdvertiseState: Equatable {
    case idle
    case waitingForBluetooth
    case advertising
    case stopped
    case failed(String)
}

protocol ForegroundEncounterAdvertising {
    var state: EncounterAdvertiseState { get }
    func startForegroundAdvertise(frame: ShakeBeaconFrame)
    func stop()
}

final class CoreBluetoothForegroundAdvertiser: NSObject, ObservableObject, ForegroundEncounterAdvertising {
    @Published private(set) var state: EncounterAdvertiseState = .idle

    private var peripheral: CBPeripheralManager?
    private var pendingFrame: ShakeBeaconFrame?
    private let serviceUuid = CBUUID(string: "7F61B3D4-44A9-4F87-9D94-4D9B2D36F010")

    func startForegroundAdvertise(frame: ShakeBeaconFrame) {
        pendingFrame = frame
        if peripheral == nil {
            peripheral = CBPeripheralManager(delegate: self, queue: .main)
            state = .waitingForBluetooth
            return
        }
        beginAdvertiseIfReady()
    }

    func stop() {
        peripheral?.stopAdvertising()
        state = .stopped
    }

    private func beginAdvertiseIfReady() {
        guard let peripheral else { return }
        guard peripheral.state == .poweredOn else {
            state = .waitingForBluetooth
            return
        }
        guard let frame = pendingFrame else {
            state = .failed("missing_beacon_frame")
            return
        }
        do {
            let serviceData = try frame.compactServiceData()
            peripheral.stopAdvertising()
            peripheral.startAdvertising([
                CBAdvertisementDataServiceUUIDsKey: [serviceUuid],
                CBAdvertisementDataServiceDataKey: [serviceUuid: serviceData],
            ])
            state = .advertising
        } catch {
            state = .failed("invalid_beacon_frame")
        }
    }
}

extension CoreBluetoothForegroundAdvertiser: CBPeripheralManagerDelegate {
    func peripheralManagerDidUpdateState(_ peripheral: CBPeripheralManager) {
        switch peripheral.state {
        case .poweredOn:
            beginAdvertiseIfReady()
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

    func peripheralManagerDidStartAdvertising(_ peripheral: CBPeripheralManager, error: Error?) {
        if error != nil {
            state = .failed("advertise_start_failed")
        } else {
            state = .advertising
        }
    }
}

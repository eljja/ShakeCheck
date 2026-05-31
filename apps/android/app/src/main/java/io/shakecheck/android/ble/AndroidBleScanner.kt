package io.shakecheck.android.ble

import android.annotation.SuppressLint
import android.bluetooth.BluetoothManager
import android.bluetooth.le.ScanCallback
import android.bluetooth.le.ScanResult
import android.bluetooth.le.ScanSettings
import android.content.Context
import android.os.Handler
import android.os.Looper
import android.os.ParcelUuid
import java.security.MessageDigest
import java.util.UUID
import kotlin.coroutines.resume
import kotlinx.coroutines.suspendCancellableCoroutine

class AndroidBleScanner(
    context: Context,
    private val scanSalt: ByteArray,
    private val permissionChecker: AndroidBlePermissionChecker = AndroidBlePermissionChecker(context),
) : ShakeCheckBleScanner {
    private val appContext = context.applicationContext
    private val bluetoothManager = appContext.getSystemService(BluetoothManager::class.java)
    private val serviceUuid = ParcelUuid(UUID.fromString("7f61b3d4-44a9-4f87-9d94-4d9b2d36f010"))

    @SuppressLint("MissingPermission")
    override suspend fun scanWindow(windowMillis: Long): List<BleObservation> {
        require(windowMillis in 500L..30_000L) { "windowMillis must be between 500 and 30000" }
        val permission = permissionChecker.check()
        if (!permission.canScan) {
            return emptyList()
        }

        val scanner = bluetoothManager?.adapter?.bluetoothLeScanner ?: return emptyList()
        val observations = mutableListOf<BleObservation>()
        val settings = ScanSettings.Builder()
            .setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY)
            .setReportDelay(0L)
            .build()

        return suspendCancellableCoroutine { continuation ->
            val handler = Handler(Looper.getMainLooper())
            val callback = object : ScanCallback() {
                override fun onScanResult(callbackType: Int, result: ScanResult) {
                    observations += result.toObservation()
                }

                override fun onBatchScanResults(results: MutableList<ScanResult>) {
                    observations += results.map { it.toObservation() }
                }

                override fun onScanFailed(errorCode: Int) {
                    if (continuation.isActive) {
                        continuation.resume(observations.toList())
                    }
                }
            }
            scanner.startScan(null, settings, callback)
            val stop = Runnable {
                scanner.stopScan(callback)
                if (continuation.isActive) {
                    continuation.resume(observations.toList())
                }
            }
            handler.postDelayed(stop, windowMillis)
            continuation.invokeOnCancellation {
                handler.removeCallbacks(stop)
                scanner.stopScan(callback)
            }
        }
    }

    private fun ScanResult.toObservation(): BleObservation {
        val nowBucket = System.currentTimeMillis() / 900_000L
        val shakeBeacon = ShakeBeaconParser.parseCompactServiceData(scanRecord?.serviceData?.get(serviceUuid))
        return BleObservation(
            observedAtMillis = System.currentTimeMillis(),
            rssi = rssi,
            vendorBucket = vendorBucket(),
            ephemeralAddressHash = shakeBeacon?.rotatingPseudonymPrefix
                ?: hashEphemeralAddress(device?.address.orEmpty(), nowBucket),
            shakePseudonymPrefix = shakeBeacon?.rotatingPseudonymPrefix,
        )
    }

    private fun ScanResult.vendorBucket(): Int {
        val manufacturerData = scanRecord?.manufacturerSpecificData ?: return 0
        if (manufacturerData.size() == 0) {
            return 0
        }
        val manufacturerId = manufacturerData.keyAt(0)
        return manufacturerId % 1024
    }

    private fun hashEphemeralAddress(address: String, timeBucket: Long): String {
        val digest = MessageDigest.getInstance("SHA-256")
        digest.update(scanSalt)
        digest.update(address.encodeToByteArray())
        digest.update(timeBucket.toString().encodeToByteArray())
        return digest.digest().joinToString("") { "%02x".format(it) }
    }
}

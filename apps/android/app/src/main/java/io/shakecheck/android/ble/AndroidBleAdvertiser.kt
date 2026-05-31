package io.shakecheck.android.ble

import android.Manifest
import android.annotation.SuppressLint
import android.bluetooth.BluetoothManager
import android.bluetooth.le.AdvertiseCallback
import android.bluetooth.le.AdvertiseData
import android.bluetooth.le.AdvertiseSettings
import android.content.Context
import android.os.Handler
import android.os.Looper
import android.os.ParcelUuid
import java.util.UUID
import kotlin.coroutines.resume
import kotlinx.coroutines.suspendCancellableCoroutine

class AndroidBleAdvertiser(
    context: Context,
    private val permissionChecker: AndroidBlePermissionChecker = AndroidBlePermissionChecker(context),
) : ShakeCheckBleAdvertiser {
    private val appContext = context.applicationContext
    private val bluetoothManager = appContext.getSystemService(BluetoothManager::class.java)
    private val serviceUuid = ParcelUuid(UUID.fromString("7f61b3d4-44a9-4f87-9d94-4d9b2d36f010"))

    @SuppressLint("MissingPermission")
    override suspend fun advertise(frame: ShakeBeaconFrameDto, durationMillis: Long): AdvertiseResult {
        require(durationMillis in 1_000L..120_000L) { "durationMillis must be between 1000 and 120000" }
        if (!permissionChecker.hasPermission(Manifest.permission.BLUETOOTH_ADVERTISE)) {
            return AdvertiseResult(started = false, reason = "missing_bluetooth_advertise_permission")
        }

        val adapter = bluetoothManager?.adapter ?: return AdvertiseResult(false, "bluetooth_unavailable")
        if (!adapter.isEnabled) {
            return AdvertiseResult(started = false, reason = "bluetooth_disabled")
        }
        val advertiser = adapter.bluetoothLeAdvertiser ?: return AdvertiseResult(false, "advertiser_unavailable")
        val settings = AdvertiseSettings.Builder()
            .setAdvertiseMode(AdvertiseSettings.ADVERTISE_MODE_LOW_LATENCY)
            .setTxPowerLevel(AdvertiseSettings.ADVERTISE_TX_POWER_MEDIUM)
            .setConnectable(false)
            .build()
        val data = AdvertiseData.Builder()
            .addServiceUuid(serviceUuid)
            .addServiceData(serviceUuid, frame.toCompactServiceData())
            .setIncludeDeviceName(false)
            .setIncludeTxPowerLevel(false)
            .build()

        return suspendCancellableCoroutine { continuation ->
            val handler = Handler(Looper.getMainLooper())
            var completed = false
            val callback = object : AdvertiseCallback() {
                override fun onStartSuccess(settingsInEffect: AdvertiseSettings) {
                    if (!completed && continuation.isActive) {
                        completed = true
                        continuation.resume(AdvertiseResult(started = true, reason = "started"))
                    }
                }

                override fun onStartFailure(errorCode: Int) {
                    if (!completed && continuation.isActive) {
                        completed = true
                        continuation.resume(AdvertiseResult(started = false, reason = "start_failed_$errorCode"))
                    }
                }
            }
            advertiser.startAdvertising(settings, data, callback)
            val stop = Runnable {
                advertiser.stopAdvertising(callback)
            }
            handler.postDelayed(stop, durationMillis)
            continuation.invokeOnCancellation {
                handler.removeCallbacks(stop)
                advertiser.stopAdvertising(callback)
            }
        }
    }
}

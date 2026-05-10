package io.shakecheck.android.ble

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.os.Build

data class BlePermissionState(
    val canScan: Boolean,
    val missingPermissions: List<String>,
)

class AndroidBlePermissionChecker(
    private val context: Context,
) {
    fun check(): BlePermissionState {
        val required = buildList {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                add(Manifest.permission.BLUETOOTH_SCAN)
                add(Manifest.permission.BLUETOOTH_CONNECT)
            } else {
                add(Manifest.permission.ACCESS_FINE_LOCATION)
            }
        }
        val missing = required.filter {
            context.checkSelfPermission(it) != PackageManager.PERMISSION_GRANTED
        }
        return BlePermissionState(
            canScan = missing.isEmpty(),
            missingPermissions = missing,
        )
    }
}


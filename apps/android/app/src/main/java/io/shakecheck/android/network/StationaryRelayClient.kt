package io.shakecheck.android.network

import java.io.OutputStreamWriter
import java.net.HttpURLConnection
import java.net.URL

enum class StationaryRelayStatus {
    ACCEPTED,
    DUPLICATE,
    UNAUTHORIZED,
    RATE_LIMITED,
    REJECTED,
    NETWORK_ERROR,
}

data class StationaryRelayResult(
    val status: StationaryRelayStatus,
    val httpStatus: Int,
    val responseBody: String,
) {
    val shouldRetry: Boolean
        get() = status == StationaryRelayStatus.RATE_LIMITED || status == StationaryRelayStatus.NETWORK_ERROR
}

interface StationaryRelayClient {
    fun post(kind: StationaryIngestKind, payload: Map<String, Any>): StationaryRelayResult
}

class HttpStationaryRelayClient(
    private val endpoint: StationaryRelayEndpoint,
) : StationaryRelayClient {
    override fun post(kind: StationaryIngestKind, payload: Map<String, Any>): StationaryRelayResult {
        endpoint.validatePrivacySafe()
        return try {
            val connection = (URL(endpoint.ingestUrl(kind)).openConnection() as HttpURLConnection).apply {
                requestMethod = "POST"
                connectTimeout = 5_000
                readTimeout = 5_000
                doOutput = true
                setRequestProperty("Content-Type", "application/json; charset=utf-8")
                endpoint.requestHeaders().forEach { (key, value) -> setRequestProperty(key, value) }
            }
            OutputStreamWriter(connection.outputStream, Charsets.UTF_8).use { writer ->
                writer.write(toJsonObject(payload))
            }
            val statusCode = connection.responseCode
            val body = readResponseBody(connection)
            StationaryRelayResult(
                status = classifyStatus(statusCode, body),
                httpStatus = statusCode,
                responseBody = body,
            )
        } catch (error: Exception) {
            StationaryRelayResult(
                status = StationaryRelayStatus.NETWORK_ERROR,
                httpStatus = -1,
                responseBody = error.message ?: "network_error",
            )
        }
    }

    private fun classifyStatus(statusCode: Int, body: String): StationaryRelayStatus = when (statusCode) {
        202 -> if (body.contains("\"duplicate\": true")) StationaryRelayStatus.DUPLICATE else StationaryRelayStatus.ACCEPTED
        401 -> StationaryRelayStatus.UNAUTHORIZED
        429 -> StationaryRelayStatus.RATE_LIMITED
        else -> StationaryRelayStatus.REJECTED
    }

    private fun readResponseBody(connection: HttpURLConnection): String {
        val stream = if (connection.responseCode in 200..299) connection.inputStream else connection.errorStream
        return stream?.bufferedReader(Charsets.UTF_8)?.use { it.readText() }.orEmpty()
    }

    private fun toJsonObject(payload: Map<String, Any>): String =
        payload.entries.joinToString(prefix = "{", postfix = "}") { (key, value) ->
            "\"${escapeJson(key)}\":${toJsonValue(value)}"
        }

    private fun toJsonValue(value: Any): String = when (value) {
        is Number, is Boolean -> value.toString()
        else -> "\"${escapeJson(value.toString())}\""
    }

    private fun escapeJson(value: String): String =
        value.replace("\\", "\\\\").replace("\"", "\\\"")
}

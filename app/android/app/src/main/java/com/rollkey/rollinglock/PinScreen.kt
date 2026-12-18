package com.rollkey.rollinglock

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.systemBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.delay

enum class PinMode { CREATE, UNLOCK }

const val PIN_LEN = 6

private val PBg     = Brand.Paper
private val PAccent = Brand.Teal
private val PBad    = Brand.Bad
private val PMuted  = Brand.Body
private val PText   = Brand.Ink

/**
 * Full-screen PIN pad.
 * CREATE: type a new PIN twice. UNLOCK: type the saved PIN.
 */
@Composable
fun PinScreen(
    title: String,
    subtitle: String,
    mode: PinMode,
    store: PinStore,
    onSuccess: (String) -> Unit,
    onCancel: (() -> Unit)? = null,
    onBiometric: (() -> Unit)? = null
) {
    var entry by remember { mutableStateOf("") }
    var first by remember { mutableStateOf<String?>(null) }
    var message by remember { mutableStateOf("") }
    var now by remember { mutableStateOf(System.currentTimeMillis()) }

    // Ask for the fingerprint straight away when it is available.
    LaunchedEffect(Unit) {
        if (mode == PinMode.UNLOCK) onBiometric?.invoke()
    }

    LaunchedEffect(Unit) {
        while (true) {
            now = System.currentTimeMillis()
            delay(500)
        }
    }

    val lockedSecs = ((store.lockedUntil() - now + 999) / 1000).coerceAtLeast(0)
    val locked = mode == PinMode.UNLOCK && lockedSecs > 0

    // Set when the last digit is typed. The PIN is checked a moment later so the
    // 6th dot is visibly filled before anything changes on screen.
    var pending by remember { mutableStateOf<String?>(null) }

    fun process(pin: String) {
        when (mode) {
            PinMode.UNLOCK -> {
                if (store.verify(pin)) {
                    store.resetFails()
                    onSuccess(pin)
                } else {
                    store.registerFail()
                    message = "Wrong PIN"
                    entry = ""
                }
            }
            PinMode.CREATE -> {
                val f = first
                if (f == null) {
                    first = pin
                    entry = ""
                    message = "Enter it again to confirm"
                } else if (f == pin) {
                    onSuccess(pin)
                } else {
                    first = null
                    entry = ""
                    message = "PINs did not match. Start again."
                }
            }
        }
    }

    LaunchedEffect(pending) {
        val pin = pending ?: return@LaunchedEffect
        delay(200)
        process(pin)
        pending = null
    }

    fun press(d: Char) {
        if (locked || pending != null || entry.length >= PIN_LEN) return
        entry += d
        if (entry.length == PIN_LEN) pending = entry
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(PBg)
            .systemBarsPadding()
            .padding(24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        BrandMark(64.dp)
        Spacer(Modifier.height(10.dp))
        Text("RollKey", color = PText, fontSize = 24.sp, fontWeight = FontWeight.Bold)
        Spacer(Modifier.height(22.dp))
        Text(title, color = PText, fontSize = 22.sp, fontWeight = FontWeight.SemiBold)
        Spacer(Modifier.height(6.dp))
        Text(subtitle, color = PMuted, fontSize = 13.sp, textAlign = TextAlign.Center)
        Spacer(Modifier.height(24.dp))

        Row(horizontalArrangement = Arrangement.spacedBy(14.dp)) {
            repeat(PIN_LEN) { i ->
                Box(
                    Modifier
                        .size(14.dp)
                        .clip(CircleShape)
                        .background(if (i < entry.length) PAccent else Brand.Panel)
                )
            }
        }

        Spacer(Modifier.height(8.dp))
        Box(
            modifier = Modifier.height(32.dp),
            contentAlignment = Alignment.TopCenter
        ) {
            Text(
                when {
                    locked -> "Too many attempts. Try again in ${lockedSecs}s"
                    else -> message
                },
                color = if (locked || message.startsWith("Wrong") || message.startsWith("PINs")) PBad else PMuted,
                fontSize = 13.sp,
                lineHeight = 18.sp,
                textAlign = TextAlign.Center
            )
        }
        Spacer(Modifier.height(12.dp))

        // Keypad, drawn like the lock's own keypad
        Column(
            modifier = Modifier
                .clip(RoundedCornerShape(28.dp))
                .background(Brand.Device)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            listOf("123", "456", "789").forEach { row ->
                Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    row.forEach { c -> PinKey(c.toString()) { press(c) } }
                }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                if (onCancel != null) PinTextKey("Cancel") { onCancel() } else PinTextKey("") {}
                PinKey("0") { press('0') }
                PinTextKey("\u232B") { if (entry.isNotEmpty()) entry = entry.dropLast(1) }
            }
        }
        if (onBiometric != null) {
            Spacer(Modifier.height(12.dp))
            TextButton(onClick = onBiometric) {
                Icon(
                    painterResource(R.drawable.ic_fingerprint),
                    contentDescription = null,
                    tint = PAccent,
                    modifier = Modifier.size(20.dp)
                )
                Spacer(Modifier.width(8.dp))
                Text("Use fingerprint", color = PAccent, fontSize = 14.sp)
            }
        }
    }
}

@Composable
private fun PinKey(label: String, onClick: () -> Unit) {
    Box(
        modifier = Modifier
            .size(width = 76.dp, height = 62.dp)
            .clip(RoundedCornerShape(14.dp))
            .background(Brand.Key)
            .clickable { onClick() },
        contentAlignment = Alignment.Center
    ) {
        Text(label, color = Color.White, fontSize = 24.sp, fontWeight = FontWeight.Medium, fontFamily = FontFamily.Monospace)
    }
}

@Composable
private fun PinTextKey(label: String, onClick: () -> Unit) {
    Box(
        modifier = Modifier
            .size(width = 76.dp, height = 62.dp)
            .clip(RoundedCornerShape(14.dp))
            .clickable(enabled = label.isNotEmpty()) { onClick() },
        contentAlignment = Alignment.Center
    ) {
        Text(label, color = Color.White.copy(alpha = 0.7f), fontSize = if (label.length > 1) 14.sp else 24.sp)
    }
}

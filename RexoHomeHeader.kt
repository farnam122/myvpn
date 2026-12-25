package com.v2ray.ang.ui.mobile.main.component

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.scale
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.v2ray.ang.ui.mobile.compose.ThemeManager
import com.v2ray.ang.ui.mobile.main.MainAction

@Composable
internal fun RexoHomeHeader(
    isRunning: Boolean,
    displayText: String,
    onAction: (MainAction) -> Unit,
) {
    val uriHandler = LocalUriHandler.current
    val pulse by animateFloatAsState(
        targetValue = if (isRunning) 1.025f else 1f,
        animationSpec = tween(650),
        label = "rexo-connect-pulse"
    )

    Surface(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 10.dp),
        shape = RoundedCornerShape(26.dp),
        color = MaterialTheme.colorScheme.surfaceContainerHigh,
        tonalElevation = 2.dp
    ) {
        Column(
            modifier = Modifier.fillMaxWidth()
                .background(MaterialTheme.colorScheme.surfaceContainerHigh)
                .padding(18.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    Text("REXO", style = MaterialTheme.typography.headlineSmall,
                        fontWeight = FontWeight.Black, color = MaterialTheme.colorScheme.primary)
                    Text("SECURE CONNECTION", style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                Surface(
                    shape = RoundedCornerShape(50),
                    color = if (isRunning) MaterialTheme.colorScheme.primary.copy(alpha = 0.16f)
                    else MaterialTheme.colorScheme.surfaceVariant
                ) {
                    Text(
                        if (isRunning) "CONNECTED" else "DISCONNECTED",
                        modifier = Modifier.padding(horizontal = 12.dp, vertical = 7.dp),
                        style = MaterialTheme.typography.labelMedium,
                        fontWeight = FontWeight.Bold,
                        color = if (isRunning) MaterialTheme.colorScheme.primary
                        else MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }

            Text(displayText, style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant)

            Button(
                onClick = { onAction(MainAction.ToggleService) },
                modifier = Modifier.fillMaxWidth().scale(pulse),
                shape = RoundedCornerShape(18.dp)
            ) {
                Text(if (isRunning) "قطع اتصال" else "اتصال به VPN",
                    modifier = Modifier.padding(vertical = 5.dp),
                    style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
            }

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                TextButton(onClick = { onAction(MainAction.TestCurrentServer) }) {
                    Text("تست پینگ سرور")
                }
                TextButton(onClick = {
                    runCatching { uriHandler.openUri("https://t.me/RexoVpn1") }
                }) {
                    Text("کانال REXO")
                }
            }

            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text("تم برنامه", style = MaterialTheme.typography.labelLarge,
                    color = MaterialTheme.colorScheme.onSurfaceVariant)
                Row(verticalAlignment = Alignment.CenterVertically) {
                    TextButton(onClick = { ThemeManager.setThemeMode("1") }) { Text("روشن") }
                    TextButton(onClick = { ThemeManager.setThemeMode("2") }) { Text("تیره") }
                    TextButton(onClick = { ThemeManager.setThemeMode("0") }) { Text("سیستم") }
                }
            }
        }
    }
}

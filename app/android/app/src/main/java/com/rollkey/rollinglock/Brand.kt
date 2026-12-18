package com.rollkey.rollinglock

import androidx.annotation.DrawableRes
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/** RollKey palette, taken from the R1 packaging. */
object Brand {
    val Paper     = Color(0xFFF4F3EF)   // warm off-white page
    val Surface   = Color(0xFFFFFFFF)   // cards
    val Panel     = Color(0xFFE6E5E0)   // soft grey panel / borders
    val Teal      = Color(0xFF0E7C71)   // brand colour
    val TealTint  = Color(0xFFE1EDEB)   // icon tiles
    val Ink       = Color(0xFF181A1E)   // headings
    val Body      = Color(0xFF5B6069)   // body text
    val Muted     = Color(0xFF8C9098)
    val Device    = Color(0xFF1E2126)   // keypad body
    val Key       = Color(0xFF2C2F36)   // keypad keys
    val Oled      = Color(0xFF050608)   // display glass
    val OledText  = Color(0xFF2DD4BF)   // display digits
    val LedGreen  = Color(0xFF4ADE80)
    val LedRedOff = Color(0xFF5C2A2D)
    val Good      = Color(0xFF16A34A)
    val Warn      = Color(0xFFD97706)
    val Bad       = Color(0xFFDC2626)
}

/** Teal rounded tile with the white rolling-arrow + keyhole mark. */
@Composable
fun BrandMark(size: Dp = 44.dp) {
    Box(
        Modifier.size(size).clip(RoundedCornerShape(size * 0.26f)).background(Brand.Teal),
        contentAlignment = Alignment.Center
    ) {
        Icon(
            painterResource(R.drawable.ic_rollkey_mark),
            contentDescription = "RollKey",
            tint = Color.White,
            modifier = Modifier.size(size * 0.62f)
        )
    }
}

/** Logo + wordmark, as on the box. */
@Composable
fun BrandHeader() {
    Row(verticalAlignment = Alignment.CenterVertically) {
        BrandMark(44.dp)
        Spacer(Modifier.width(12.dp))
        Column {
            Text("RollKey", color = Brand.Ink, fontSize = 22.sp, fontWeight = FontWeight.Bold)
            Text("MODEL R1", color = Brand.Body, fontSize = 11.sp, fontWeight = FontWeight.SemiBold, letterSpacing = 2.sp)
        }
    }
}

/** Small teal line icon on a pale teal tile, like the feature list on the box. */
@Composable
fun IconTile(@DrawableRes icon: Int, size: Dp = 32.dp, tint: Color = Brand.Teal, bg: Color = Brand.TealTint) {
    Box(
        Modifier.size(size).clip(RoundedCornerShape(size * 0.3f)).background(bg),
        contentAlignment = Alignment.Center
    ) {
        Icon(painterResource(icon), contentDescription = null, tint = tint, modifier = Modifier.size(size * 0.56f))
    }
}

/** Card section title with its icon tile. */
@Composable
fun SectionTitle(@DrawableRes icon: Int, text: String, modifier: Modifier = Modifier) {
    Row(modifier, verticalAlignment = Alignment.CenterVertically) {
        IconTile(icon)
        Spacer(Modifier.width(10.dp))
        Text(text, color = Brand.Ink, fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
    }
}

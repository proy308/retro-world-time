// Athlete OS watch face for Forerunner 265 (416x416 round AMOLED).
// Casio LCD version (from the approved round Casio render):
// full-circle pale LCD, seven-segment digits drawn as polygons with
// ghost segments (segment sizes are this code's own drawing, like the
// icon and battery blocks), printed text measured with the documented
// Dc API (getTextWidthInPixels / getTextDimensions / getFontHeight).
// Layout, top to bottom: date + battery blocks, big time, sunrise to
// sunset rule, zone labels + times, divider, temperature + weather
// icon / steps. No branding text.

import Toybox.ActivityMonitor;
import Toybox.Application;
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.System;
import Toybox.Time;
import Toybox.WatchUi;
import Toybox.Weather;

class AthleteOSView extends WatchUi.WatchFace {

    const INK = 0xC9D2C0;
    const LCD = 0xC9D2C0;
    const GHOST = 0xBCC6B4;
    const BLUE = 0x5BAAFF;
    const RED = 0xFF3B30;
    const GREYLINE = 0x8C968A;

    var _lowPower as Boolean = false;
    var _casioDate as Graphics.FontType = Graphics.FONT_MEDIUM;
    var _casioLabel as Graphics.FontType = Graphics.FONT_TINY;
    var _casioSmall as Graphics.FontType = Graphics.FONT_XTINY;
    var _casioMid as Graphics.FontType = Graphics.FONT_XTINY;
    var _casioUnit as Graphics.FontType = Graphics.FONT_XTINY;
    var _dsegTime as Graphics.FontType = Graphics.FONT_XTINY;
    var _dsegZone as Graphics.FontType = Graphics.FONT_XTINY;
    var _dsegVal as Graphics.FontType = Graphics.FONT_XTINY;
    var _dsegStep as Graphics.FontType = Graphics.FONT_XTINY;
    var _sunFrac as Float = 0.0;
    var _isDay as Boolean = false;

    function onLayout(dc as Graphics.Dc) as Void {
        try {
            _casioDate = WatchUi.loadResource(Rez.Fonts.casioDate) as Graphics.FontType;
            _casioLabel = WatchUi.loadResource(Rez.Fonts.casioLabel) as Graphics.FontType;
            _casioSmall = WatchUi.loadResource(Rez.Fonts.casioSmall) as Graphics.FontType;
            _casioMid = WatchUi.loadResource(Rez.Fonts.casioMid) as Graphics.FontType;
            _casioUnit = WatchUi.loadResource(Rez.Fonts.casioUnit) as Graphics.FontType;
            _dsegTime = WatchUi.loadResource(Rez.Fonts.dsegTime) as Graphics.FontType;
            _dsegZone = WatchUi.loadResource(Rez.Fonts.dsegZone) as Graphics.FontType;
            _dsegVal = WatchUi.loadResource(Rez.Fonts.dsegVal) as Graphics.FontType;
            _dsegStep = WatchUi.loadResource(Rez.Fonts.dsegStep) as Graphics.FontType;
        } catch (e) {
        }
    }

    function initialize() {
        WatchFace.initialize();
    }

    function onEnterSleep() as Void {
        _lowPower = true;
        WatchUi.requestUpdate();
    }

    function onExitSleep() as Void {
        _lowPower = false;
        WatchUi.requestUpdate();
    }

    // ---------- helpers ----------

    function pad2(n as Number) as String {
        return (n < 10 ? "0" : "") + n;
    }

    function withCommas(n as Number) as String {
        var s = n.toString();
        var out = "";
        var len = s.length();
        for (var i = 0; i < len; i++) {
            if (i > 0 && (len - i) % 3 == 0) { out += ","; }
            out += s.substring(i, i + 1);
        }
        return out;
    }

    function daysFromCivil(y as Number, m as Number, d as Number) as Number {
        var yy = (m <= 2) ? y - 1 : y;
        var era = (yy >= 0 ? yy : yy - 399) / 400;
        var yoe = yy - era * 400;
        var mp = (m + 9) % 12;
        var doy = (153 * mp + 2) / 5 + d - 1;
        var doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
        return era * 146097 + doe - 719468;
    }

    function propStr(key as String, def as String) as String {
        try {
            var v = Application.Properties.getValue(key);
            if (v instanceof String && (v as String).length() > 0) {
                return v as String;
            }
        } catch (e) {
        }
        return def;
    }

    function propNum(key as String, def as Number) as Number {
        try {
            var v = Application.Properties.getValue(key);
            if (v instanceof Number) {
                return v as Number;
            }
        } catch (e) {
        }
        return def;
    }

    function propBool(key as String, def as Boolean) as Boolean {
        try {
            var v = Application.Properties.getValue(key);
            if (v instanceof Boolean) {
                return v as Boolean;
            }
        } catch (e) {
        }
        return def;
    }

    // Offsets are clamped to the real-world range, UTC-12 to UTC+14,
    // so a mistyped phone entry cannot produce garbage zone times.
    function propOffset(key as String, def as Number) as Number {
        var v = propNum(key, def);
        if (v < -720) { v = -720; }
        if (v > 840) { v = 840; }
        return v;
    }

    function zoneLabel(key as String, def as String) as String {
        var t = propStr(key, def).toUpper();
        if (t.length() > 5) { t = t.substring(0, 5) as String; }
        return t;
    }

    function melbourneOffset(nowSec as Number) as Number {
        var info = Time.Gregorian.utcInfo(new Time.Moment(nowSec), Time.FORMAT_SHORT);
        var y = info.year;
        for (var i = 0; i < 2; i++) {
            var startYear = y - i;
            var start = dstTransitionUtc(startYear, 10);
            var end = dstTransitionUtc(startYear + 1, 4);
            if (nowSec >= start && nowSec < end) {
                return 11 * 3600;
            }
        }
        return 10 * 3600;
    }

    function dstTransitionUtc(y as Number, m as Number) as Number {
        var firstDay = daysFromCivil(y, m, 1);
        var wd = ((firstDay % 7) + 7 + 4) % 7;
        var firstSunday = firstDay + ((7 - wd) % 7);
        return (firstSunday - 1) * 86400 + 16 * 3600;
    }

    // Sun position from Garmin Weather (documented API: Weather.getSunrise
    // / getSunset with CurrentConditions.observationLocationPosition),
    // falling back to the monthly Manchester table when Weather has no
    // cached location or no sunrise/sunset for the date.
    function computeSun(now as Time.Moment, hour as Number, min as Number, month as Number) as Void {
        var rise = [500, 450, 380, 310, 255, 225, 245, 295, 350, 405, 460, 500];
        var set  = [970, 1035, 1100, 1165, 1230, 1275, 1270, 1215, 1145, 1070, 1005, 955];
        var nowMin = hour * 60 + min;
        var sr = rise[month - 1] as Number;
        var ss = set[month - 1] as Number;
        _sunFrac = (nowMin - sr).toFloat() / (ss - sr).toFloat();

        if (Toybox has :Weather) {
            var cc = Weather.getCurrentConditions();
            if (cc != null && cc.observationLocationPosition != null) {
                var sunrise = Weather.getSunrise(cc.observationLocationPosition, now);
                var sunset = Weather.getSunset(cc.observationLocationPosition, now);
                if (sunrise != null && sunset != null && sunset.value() > sunrise.value()) {
                    _sunFrac = (now.value() - sunrise.value()).toFloat() /
                               (sunset.value() - sunrise.value()).toFloat();
                }
            }
        }
        _isDay = (_sunFrac >= 0.0 && _sunFrac <= 1.0);
    }

    // ---------- seven-segment digits ----------

    // Segment bitmask: a=1, b=2, c=4, d=8, e=16, f=32, g=64.
    function segMask(ch as String) as Number {
        if (ch.equals("0")) { return 63; }
        if (ch.equals("1")) { return 6; }
        if (ch.equals("2")) { return 91; }
        if (ch.equals("3")) { return 79; }
        if (ch.equals("4")) { return 102; }
        if (ch.equals("5")) { return 109; }
        if (ch.equals("6")) { return 125; }
        if (ch.equals("7")) { return 7; }
        if (ch.equals("8")) { return 127; }
        if (ch.equals("9")) { return 111; }
        if (ch.equals("-")) { return 64; }
        return 0;
    }

    function drawSegDigit(dc as Graphics.Dc, x as Number, y as Number,
                          w as Number, h as Number, ch as String, color as Number) as Void {
        var mask = segMask(ch);
        if (mask == 0) { return; }
        var t = (w * 18) / 100;
        if (t < 2) { t = 2; }
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        if ((mask & 1) != 0) {
            dc.fillPolygon([[x + t / 2, y], [x + w - t / 2, y], [x + w - t, y + t], [x + t, y + t]]);
        }
        if ((mask & 64) != 0) {
            dc.fillPolygon([[x + t / 2, y + h / 2 - t / 2], [x + t, y + h / 2], [x + w - t, y + h / 2],
                            [x + w - t / 2, y + h / 2 - t / 2], [x + w - t / 2, y + h / 2 + t / 2],
                            [x + w - t, y + h / 2 + t / 2], [x + t, y + h / 2 + t / 2], [x + t / 2, y + h / 2 + t / 2]]);
        }
        if ((mask & 8) != 0) {
            dc.fillPolygon([[x + t / 2, y + h], [x + t, y + h - t], [x + w - t, y + h - t], [x + w - t / 2, y + h]]);
        }
        if ((mask & 32) != 0) {
            dc.fillPolygon([[x, y + t / 2], [x + t, y + t], [x + t, y + h / 2 - 1], [x, y + h / 2 - t / 2]]);
        }
        if ((mask & 2) != 0) {
            dc.fillPolygon([[x + w, y + t / 2], [x + w, y + h / 2 - t / 2], [x + w - t, y + h / 2 - 1], [x + w - t, y + t]]);
        }
        if ((mask & 16) != 0) {
            dc.fillPolygon([[x, y + h / 2 + t / 2], [x + t, y + h / 2 + 1], [x + t, y + h - t], [x, y + h - t / 2]]);
        }
        if ((mask & 4) != 0) {
            dc.fillPolygon([[x + w, y + h / 2 + t / 2], [x + w, y + h - t / 2], [x + w - t, y + h - t], [x + w - t, y + h / 2 + 1]]);
        }
    }

    function segAdvance(ch as String, dw as Number, spacing as Number) as Number {
        if (ch.equals(":")) { return (dw * 45) / 100 + spacing / 2; }
        if (ch.equals(",") || ch.equals(".")) { return (dw * 35) / 100 + spacing / 2; }
        return dw + spacing;
    }

    function segTextWidth(text as String, dw as Number, spacing as Number) as Number {
        var total = 0;
        for (var i = 0; i < text.length(); i++) {
            total += segAdvance(text.substring(i, i + 1), dw, spacing);
        }
        if (text.length() > 0) { total -= spacing; }
        return total;
    }

    // Draws a segmented string; ghost "8"s first when ghost >= 0.
    function drawSegText(dc as Graphics.Dc, x as Number, y as Number, text as String,
                         dw as Number, dh as Number, color as Number, ghost as Number,
                         spacing as Number, colonR as Number) as Number {
        var pos = new [text.length()] as Array<Number>;
        var cur = 0;
        for (var i = 0; i < text.length(); i++) {
            pos[i] = cur;
            cur += segAdvance(text.substring(i, i + 1), dw, spacing);
        }
        if (ghost >= 0) {
            for (var i = 0; i < text.length(); i++) {
                var gch = text.substring(i, i + 1);
                if (!gch.equals(":") && !gch.equals(",") && !gch.equals(".")) {
                    drawSegDigit(dc, x + (pos[i] as Number), y, dw, dh, "8", ghost);
                }
            }
        }
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        for (var i = 0; i < text.length(); i++) {
            var ch = text.substring(i, i + 1);
            var px = x + (pos[i] as Number);
            if (ch.equals(":")) {
                if (colonR >= 0) {
                    var r = colonR;
                    if (r == 0) {
                        r = (dw * 11) / 100;
                        if (r < 2) { r = 2; }
                    }
                    dc.fillCircle(px + r, y + (dh * 30) / 100, r);
                    dc.fillCircle(px + r, y + (dh * 70) / 100, r);
                }
            } else if (ch.equals(",") || ch.equals(".")) {
                var r2 = (dw * 10) / 100;
                if (r2 < 2) { r2 = 2; }
                dc.fillPolygon([[px, y + dh - 2 * r2], [px + 2 * r2, y + dh - 2 * r2], [px + r2, y + dh + r2]]);
            } else {
                drawSegDigit(dc, px, y, dw, dh, ch, color);
            }
        }
        return segTextWidth(text, dw, spacing);
    }

    // ---------- Casio weather icon (monochrome, 48x48 box on cx, cy) ----------

    function scVal(v as Number, pct as Number) as Number {
        return (v * pct) / 100;
    }

    function drawCasioCloud(dc as Graphics.Dc, x as Number, y as Number, color as Number, pct as Number) as Void {
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        dc.fillCircle(x - scVal(13, pct), y + scVal(3, pct), scVal(11, pct));
        dc.fillCircle(x + scVal(2, pct), y - scVal(4, pct), scVal(14, pct));
        dc.fillCircle(x + scVal(15, pct), y + scVal(3, pct), scVal(10, pct));
        dc.fillRoundedRectangle(x - scVal(22, pct), y + scVal(2, pct), scVal(44, pct), scVal(12, pct), scVal(6, pct));
    }

    function drawCasioSun(dc as Graphics.Dc, x as Number, y as Number, r as Number, color as Number) as Void {
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(3);
        dc.drawCircle(x, y, r);
        for (var i = 0; i < 8; i++) {
            var ang = i * Math.PI / 4.0;
            var x1 = x + ((r + 3) * Math.cos(ang)).toNumber();
            var y1 = y + ((r + 3) * Math.sin(ang)).toNumber();
            var x2 = x + ((r + 6) * Math.cos(ang)).toNumber();
            var y2 = y + ((r + 6) * Math.sin(ang)).toNumber();
            dc.drawLine(x1, y1, x2, y2);
        }
    }

    function drawCasioIcon(dc as Graphics.Dc, cx as Number, cy as Number, condition as Number, pct as Number) as Void {
        if (condition == Weather.CONDITION_CLEAR || condition == Weather.CONDITION_FAIR) {
            drawCasioSun(dc, cx, cy, scVal(11, pct), INK);
        } else if (condition == Weather.CONDITION_PARTLY_CLOUDY || condition == 23 || condition == 52) {
            drawCasioSun(dc, cx - scVal(15, pct), cy - scVal(10, pct), scVal(7, pct), INK);
            drawCasioCloud(dc, cx + scVal(3, pct), cy + scVal(5, pct), INK, pct);
        } else if (condition == Weather.CONDITION_RAIN || condition == 14 || condition == 15 ||
                   condition == 11 || condition == 24 || condition == 25 || condition == 26 ||
                   condition == 27 || condition == 31 || condition == 45 || condition == 49 ||
                   condition == 13) {
            drawCasioCloud(dc, cx, cy - scVal(6, pct), INK, pct);
            dc.setColor(INK, Graphics.COLOR_TRANSPARENT);
            dc.setPenWidth(3);
            for (var i = -1; i <= 1; i++) {
                dc.drawLine(cx + i * scVal(13, pct) + scVal(3, pct), cy + scVal(10, pct), cx + i * scVal(13, pct) - scVal(2, pct), cy + scVal(20, pct));
            }
        } else if (condition == Weather.CONDITION_SNOW || condition == 16 || condition == 17 ||
                   condition == 43 || condition == 48 || condition == 7 || condition == 18 ||
                   condition == 19 || condition == 21 || condition == 44 || condition == 46 ||
                   condition == 47 || condition == 50 || condition == 51) {
            drawCasioCloud(dc, cx, cy - scVal(6, pct), INK, pct);
            dc.setColor(INK, Graphics.COLOR_TRANSPARENT);
            for (var i = -1; i <= 1; i++) {
                dc.fillCircle(cx + i * scVal(13, pct), cy + scVal(14, pct), 3);
                dc.fillCircle(cx + i * scVal(13, pct) + scVal(6, pct), cy + scVal(21, pct), 2);
            }
        } else if (condition == Weather.CONDITION_THUNDERSTORMS || condition == 12 || condition == 28) {
            drawCasioCloud(dc, cx, cy - scVal(7, pct), INK, pct);
            dc.setColor(INK, Graphics.COLOR_TRANSPARENT);
            dc.fillPolygon([[cx + scVal(3, pct), cy + scVal(6, pct)], [cx - scVal(6, pct), cy + scVal(18, pct)], [cx, cy + scVal(18, pct)],
                            [cx - scVal(3, pct), cy + scVal(27, pct)], [cx + scVal(8, pct), cy + scVal(14, pct)], [cx + scVal(2, pct), cy + scVal(14, pct)]]);
        } else if (condition == 8 || condition == 9 || condition == 29 ||
                   condition == 33 || condition == 39) {
            dc.setColor(INK, Graphics.COLOR_TRANSPARENT);
            dc.setPenWidth(4);
            for (var i = 0; i < 3; i++) {
                var yy = cy - 8 + i * 9;
                dc.drawLine(cx - scVal(20, pct) + (i % 2) * scVal(6, pct), yy, cx + scVal(20, pct) - (i % 2) * scVal(6, pct), yy);
            }
        } else {
            drawCasioCloud(dc, cx, cy, INK, pct);
        }
    }

    // ---------- main draw ----------

    function onUpdate(dc as Graphics.Dc) as Void {
        var w = dc.getWidth();
        var h = dc.getHeight();
        var cx = w / 2;
        var cy = h / 2;

        if (dc has :setAntiAlias) { dc.setAntiAlias(true); }

        var now = Time.now();
        var clock = System.getClockTime();
        var info = Time.Gregorian.info(now, Time.FORMAT_SHORT);

        var low = _lowPower;
        if (System has :getDisplayMode) {
            if (System.getDisplayMode() == System.DISPLAY_MODE_LOW_POWER) {
                low = true;
            }
        }
        if (low) {
            dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
            dc.clear();
            drawLowPower(dc, cx, cy, clock, info);
            return;
        }

        // Black background, pale ink (flipped from the LCD version)
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();


        var hour12 = clock.hour % 12;
        if (hour12 == 0) { hour12 = 12; }
        var timeStr = pad2(hour12) + ":" + pad2(clock.min);

        var days = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"];
        var months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
                      "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"];
        var dateStr = (days[info.day_of_week - 1] as String) + " " + info.day + " " + (months[info.month - 1] as String);

        var temp = 0.0;
        var hasTemp = false;
        var condition = -1;
        if (Toybox has :Weather) {
            var cc = Weather.getCurrentConditions();
            if (cc != null) {
                if (cc.temperature != null) { temp = (cc.temperature as Float).toFloat(); hasTemp = true; }
                if (cc.condition != null) { condition = cc.condition as Number; }
            }
        }
        var steps = 0;
        var actInfo = ActivityMonitor.getInfo();
        if (actInfo != null && actInfo.steps != null) { steps = actInfo.steps as Number; }

        // Top row: date left, battery blocks right
        dc.setColor(INK, Graphics.COLOR_TRANSPARENT);
        dc.drawText(76, 76, _casioDate, dateStr,
                    Graphics.TEXT_JUSTIFY_LEFT | Graphics.TEXT_JUSTIFY_VCENTER);
        var battery = System.getSystemStats().battery;
        var filled = ((battery / 25.0) + 0.5).toNumber();
        if (filled < 0) { filled = 0; }
        if (filled > 4) { filled = 4; }
        var bw = 13;
        var bh = 16;
        var bx0 = 340 - (4 * bw + 3 * 3);
        for (var i = 0; i < 4; i++) {
            var bx = bx0 + i * (bw + 3);
            dc.setColor(INK, Graphics.COLOR_TRANSPARENT);
            dc.setPenWidth(2);
            dc.drawRectangle(bx, 64, bw, bh);
            if (i < filled) {
                dc.fillRectangle(bx + 2, 66, bw - 4, bh - 4);
            }
        }
        dc.setColor(INK, Graphics.COLOR_TRANSPARENT);
        dc.drawText(340, 86, _casioSmall, "BATT",
                    Graphics.TEXT_JUSTIFY_RIGHT | Graphics.TEXT_JUSTIFY_VCENTER);

        // Main time in DSEG7 Classic Bold (Casio LCD digits)
        dc.setColor(INK, Graphics.COLOR_TRANSPARENT);
        dc.drawText(cx, 155, _dsegTime, timeStr,
                    Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);

        // Plain divider line (sunrise/sunset feature removed)
        dc.setColor(INK, Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(2);
        dc.drawLine(48, 226, 368, 226);

        // Zones: blue printed labels, segmented times, thin dividers
        var labels = [zoneLabel("zone1Label", "DXB"), zoneLabel("zone2Label", "DEL"),
                      zoneLabel("zone3Label", "SIN"), zoneLabel("zone4Label", "MEL")];
        var z4 = propOffset("zone4OffsetMin", 600);
        var z4Auto = propBool("zone4AutoDst", true) || propNum("zone4OffsetMin", 600) == -999;
        var offsets = [propOffset("zone1OffsetMin", 240) * 60,
                       propOffset("zone2OffsetMin", 330) * 60,
                       propOffset("zone3OffsetMin", 480) * 60,
                       z4Auto ? melbourneOffset(now.value()) : z4 * 60];
        var colW = 84;
        var col0 = 40 + colW / 2;
        for (var i = 0; i < 4; i++) {
            var x = col0 + i * colW;
            dc.setColor(BLUE, Graphics.COLOR_TRANSPARENT);
            dc.drawText(x, 254, _casioLabel, labels[i] as String,
                        Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);
            var z = Time.Gregorian.utcInfo(new Time.Moment(now.value() + offsets[i]),
                                           Time.FORMAT_SHORT);
            // PM in a zone is marked by a red underline under its label.
            if (z.hour >= 12) {
                var labelW = dc.getTextWidthInPixels(labels[i] as String, _casioLabel);
                var ulY = 254 + dc.getFontHeight(_casioLabel) / 2 + 2;
                dc.setColor(RED, Graphics.COLOR_TRANSPARENT);
                dc.setPenWidth(2);
                dc.drawLine(x - labelW / 2, ulY, x + labelW / 2, ulY);
            }
            var h12 = ((z.hour + 11) % 12) + 1;
            var zStr = h12.toString() + ":" + pad2(z.min);
            dc.setColor(INK, Graphics.COLOR_TRANSPARENT);
            dc.drawText(x, 294, _dsegZone, zStr,
                        Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);
            if (i < 3) {
                dc.setColor(GREYLINE, Graphics.COLOR_TRANSPARENT);
                dc.setPenWidth(1);
                dc.drawLine(x + colW / 2, 234, x + colW / 2, 314);
            }
        }

        // Divider
        dc.setColor(INK, Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(2);
        dc.drawLine(56, 322, 360, 322);

        // Bottom row: temperature + unit + weather icon, steps right.
        // The temperature starts at the chord-safe inset for this row:
        // the glyph box is vertically centred on 351, so its bottom
        // edge is the binding constraint on a round screen. A fixed
        // x of 60 clipped the digit's lower left (photo, 26 Dec).
        var tempStr = hasTemp ? temp.toNumber().toString() : "--";
        var halfRow = dc.getFontHeight(_dsegVal) / 2.0;
        var edgeDy = (351 + halfRow) - cx;
        if (edgeDy < 0) { edgeDy = -edgeDy; }
        var edgeIn = cx * cx - edgeDy * edgeDy;
        var edgeHalf = (edgeIn > 0) ? Math.sqrt(edgeIn) : 0.0;
        var tempX = (cx - edgeHalf + 6).toNumber();
        if (tempX < 60) { tempX = 60; }
        // The temperature, unit and icon are laid out as one group.
        // If a minus sign widens the group past the icon's usual spot,
        // the whole group shifts left together, so the unit can never
        // be pushed into the icon (photo, 2 Jan).
        var tempW = dc.getTextWidthInPixels(tempStr, _dsegVal);
        var unitW = dc.getTextWidthInPixels("°C", _casioUnit);
        var iconCx = tempX + tempW + 6 + unitW + 24;
        if (iconCx > 182) {
            tempX -= iconCx - 182;
            if (tempX < 44) { tempX = 44; }
            iconCx = tempX + tempW + 6 + unitW + 24;
            if (iconCx > 190) { iconCx = 190; }
        }
        dc.setColor(INK, Graphics.COLOR_TRANSPARENT);
        dc.drawText(tempX, 351, _dsegVal, tempStr,
                    Graphics.TEXT_JUSTIFY_LEFT | Graphics.TEXT_JUSTIFY_VCENTER);
        dc.setColor(INK, Graphics.COLOR_TRANSPARENT);
        dc.drawText(tempX + tempW + 6, 342, _casioUnit, "°C",
                    Graphics.TEXT_JUSTIFY_LEFT | Graphics.TEXT_JUSTIFY_VCENTER);
        drawCasioIcon(dc, iconCx, 351, condition, 68);

        dc.setColor(GREYLINE, Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(1);
        dc.drawLine(cx, 326, cx, 372);

        var stepsStr = steps.toString();
        if (steps >= 1000) {
            var cs = withCommas(steps);
            var ci = cs.find(",");
            if (ci != null) {
                stepsStr = cs.substring(0, ci) + "." +
                           cs.substring(ci + 1, cs.length());
            }
        }
        dc.setColor(INK, Graphics.COLOR_TRANSPARENT);
        dc.drawText(336, 351, _dsegStep, stepsStr,
                    Graphics.TEXT_JUSTIFY_RIGHT | Graphics.TEXT_JUSTIFY_VCENTER);
    }

    // Always-on / low-power: black, segmented time in dim grey with
    // dark ghosts, date below in the mono font, shifted each minute
    // for burn-in protection.
    function drawLowPower(dc as Graphics.Dc, cx as Number, cy as Number,
                          clock as System.ClockTime, info as Time.Gregorian.Info) as Void {
        var shiftX = ((clock.min % 5) - 2) * 2;
        var shiftY = (((clock.min / 5) % 5) - 2) * 2;

        var lpHour12 = clock.hour % 12;
        if (lpHour12 == 0) { lpHour12 = 12; }
        var lpTimeStr = pad2(lpHour12) + ":" + pad2(clock.min);

        var days = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"];
        var months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
                      "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"];
        var lpDateStr = (days[info.day_of_week - 1] as String) + " " + info.day + " " + (months[info.month - 1] as String);

        var timeH = dc.getFontHeight(_dsegTime);
        var dateDim = dc.getTextDimensions(lpDateStr, _casioDate);
        var total = timeH + 8 + dateDim[1];
        var y = cy - total / 2 + shiftY;

        dc.setColor(0x6E7568, Graphics.COLOR_TRANSPARENT);
        dc.drawText(cx + shiftX, y + timeH / 2, _dsegTime, lpTimeStr,
                    Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);
        y += timeH + 8;
        dc.setColor(0x6E7568, Graphics.COLOR_TRANSPARENT);
        dc.drawText(cx + shiftX, y + dateDim[1] / 2, _casioDate, lpDateStr,
                    Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);
    }
}

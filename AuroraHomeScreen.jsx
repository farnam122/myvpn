import React, { useEffect, useRef } from "react";
import {
  View,
  Text,
  Pressable,
  ScrollView,
  StyleSheet,
  Animated,
  Easing,
  StatusBar,
} from "react-native";

/**
 * V2Rexo — Aurora Glass home screen
 *
 * Drop-in UI component for an Expo / React Native project.
 * It does not implement VPN networking. Connect the callbacks and live values
 * to your existing VPN service / state manager.
 *
 * Props:
 *   isConnected: boolean
 *   statusText: string
 *   selectedServer: { name, flag, protocol, ping } | null
 *   servers: Array<{ id, name, flag, protocol, ping }>
 *   downloadSpeed: string
 *   uploadSpeed: string
 *   ipAddress: string
 *   onToggleConnection: () => void
 *   onSelectServer: (server) => void
 *   onOpenSpeedTest: () => void
 *   onOpenSettings: () => void
 *   onOpenAllServers: () => void
 */
const DEFAULT_SERVERS = [
  { id: "nl", name: "هلند", flag: "🇳🇱", protocol: "VLESS", ping: "42 ms" },
  { id: "de", name: "آلمان", flag: "🇩🇪", protocol: "WireGuard", ping: "58 ms" },
  { id: "fi", name: "فنلاند", flag: "🇫🇮", protocol: "SS", ping: "76 ms" },
];

export default function AuroraHomeScreen({
  isConnected = false,
  statusText,
  selectedServer = DEFAULT_SERVERS[0],
  servers = DEFAULT_SERVERS,
  downloadSpeed = "0.0",
  uploadSpeed = "0.0",
  ipAddress = "—",
  onToggleConnection = () => {},
  onSelectServer = () => {},
  onOpenSpeedTest = () => {},
  onOpenSettings = () => {},
  onOpenAllServers = () => {},
}) {
  const pulse = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    const animation = Animated.loop(
      Animated.sequence([
        Animated.timing(pulse, {
          toValue: 1,
          duration: 1500,
          easing: Easing.inOut(Easing.ease),
          useNativeDriver: true,
        }),
        Animated.timing(pulse, {
          toValue: 0,
          duration: 1500,
          easing: Easing.inOut(Easing.ease),
          useNativeDriver: true,
        }),
      ])
    );
    animation.start();
    return () => animation.stop();
  }, [pulse]);

  const ringScale = pulse.interpolate({
    inputRange: [0, 1],
    outputRange: [0.94, 1.08],
  });
  const ringOpacity = pulse.interpolate({
    inputRange: [0, 1],
    outputRange: [0.35, 0.9],
  });

  const shownStatus =
    statusText || (isConnected ? "اتصال شما امن و برقرار است" : "برای اتصال امن آماده‌ایم");

  return (
    <View style={styles.root}>
      <StatusBar barStyle="light-content" backgroundColor="#04070D" />
      <ScrollView
        contentContainerStyle={styles.content}
        showsVerticalScrollIndicator={false}
      >
        <View style={styles.header}>
          <View>
            <Text style={styles.brand}>V2REXO</Text>
            <Text style={styles.tagline}>SECURE • PRIVATE • FAST</Text>
          </View>
          <View style={styles.statusPill}>
            <View
              style={[
                styles.statusDot,
                { backgroundColor: isConnected ? "#35D6A0" : "#7D91A9" },
              ]}
            />
            <Text style={styles.statusPillText}>
              {isConnected ? "CONNECTED" : "DISCONNECTED"}
            </Text>
          </View>
        </View>

        <View style={styles.hero}>
          <Text style={styles.eyebrow}>اتصال هوشمند</Text>
          <Text style={styles.heroTitle}>
            {isConnected ? "متصل هستید" : "آماده‌ی اتصال"}
          </Text>
          <Text style={styles.heroSubtitle}>{shownStatus}</Text>

          <View style={styles.orbitArea}>
            <Animated.View
              style={[
                styles.outerRing,
                { opacity: ringOpacity, transform: [{ scale: ringScale }] },
                isConnected && styles.connectedRing,
              ]}
            />
            <View style={styles.middleRing} />
            <Pressable
              accessibilityRole="button"
              accessibilityLabel={isConnected ? "قطع اتصال" : "اتصال"}
              onPress={onToggleConnection}
              style={({ pressed }) => [
                styles.connectButton,
                isConnected && styles.connectButtonActive,
                pressed && styles.pressed,
              ]}
            >
              <View style={styles.connectInner}>
                <Text style={styles.powerGlyph}>⏻</Text>
                <Text style={styles.connectLabel}>
                  {isConnected ? "قطع اتصال" : "اتصال"}
                </Text>
              </View>
            </Pressable>
          </View>

          <Text style={styles.tapHint}>
            {isConnected ? "برای قطع اتصال لمس کنید" : "برای شروع، دکمه را لمس کنید"}
          </Text>
        </View>

        <View style={styles.metricsRow}>
          <MetricCard label="دانلود" value={downloadSpeed} unit="Mbps" glyph="↓" />
          <MetricCard label="آپلود" value={uploadSpeed} unit="Mbps" glyph="↑" />
          <MetricCard label="IP فعلی" value={ipAddress} unit="" glyph="⌁" compact />
        </View>

        <View style={styles.sectionHeader}>
          <View>
            <Text style={styles.sectionTitle}>سرور انتخاب‌شده</Text>
            <Text style={styles.sectionCaption}>مسیر اتصال فعلی شما</Text>
          </View>
          <Pressable onPress={onOpenAllServers} hitSlop={10}>
            <Text style={styles.linkText}>همه سرورها ←</Text>
          </Pressable>
        </View>

        <Pressable
          onPress={onOpenAllServers}
          style={({ pressed }) => [styles.selectedServer, pressed && styles.pressed]}
        >
          <View style={styles.flagBox}>
            <Text style={styles.flag}>{selectedServer?.flag || "🌐"}</Text>
          </View>
          <View style={styles.serverInfo}>
            <Text style={styles.serverName}>
              {selectedServer?.name || "انتخاب سرور"}
            </Text>
            <Text style={styles.serverProtocol}>
              {selectedServer?.protocol || "پروتکل نامشخص"}
            </Text>
          </View>
          <View style={styles.pingBox}>
            <Text style={styles.pingValue}>{selectedServer?.ping || "—"}</Text>
            <Text style={styles.pingLabel}>PING</Text>
          </View>
          <Text style={styles.chevron}>‹</Text>
        </Pressable>

        <View style={styles.sectionHeader}>
          <View>
            <Text style={styles.sectionTitle}>سرورهای پیشنهادی</Text>
            <Text style={styles.sectionCaption}>انتخاب سریع لوکیشن</Text>
          </View>
        </View>

        {servers.slice(0, 3).map((server) => {
          const active = selectedServer?.id === server.id;
          return (
            <Pressable
              key={server.id}
              onPress={() => onSelectServer(server)}
              style={({ pressed }) => [
                styles.serverRow,
                active && styles.serverRowActive,
                pressed && styles.pressed,
              ]}
            >
              <Text style={styles.serverFlag}>{server.flag || "🌐"}</Text>
              <View style={styles.serverInfo}>
                <Text style={styles.serverName}>{server.name}</Text>
                <Text style={styles.serverProtocol}>{server.protocol}</Text>
              </View>
              <Text style={styles.serverPing}>{server.ping || "—"}</Text>
              {active ? <Text style={styles.selectedMark}>✓</Text> : null}
            </Pressable>
          );
        })}

        <View style={styles.bottomActions}>
          <ActionButton label="تست سرعت" icon="↗" onPress={onOpenSpeedTest} />
          <ActionButton label="تنظیمات" icon="⚙" onPress={onOpenSettings} />
        </View>

        <Text style={styles.footer}>V2REXO  •  AURORA GLASS</Text>
      </ScrollView>
    </View>
  );
}

function MetricCard({ label, value, unit, glyph, compact }) {
  return (
    <View style={styles.metricCard}>
      <Text style={styles.metricGlyph}>{glyph}</Text>
      <Text style={[styles.metricValue, compact && styles.metricCompact]} numberOfLines={1}>
        {value}
      </Text>
      {!!unit && <Text style={styles.metricUnit}>{unit}</Text>}
      <Text style={styles.metricLabel}>{label}</Text>
    </View>
  );
}

function ActionButton({ label, icon, onPress }) {
  return (
    <Pressable
      onPress={onPress}
      style={({ pressed }) => [styles.actionButton, pressed && styles.pressed]}
    >
      <Text style={styles.actionIcon}>{icon}</Text>
      <Text style={styles.actionText}>{label}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: "#04070D" },
  content: { paddingHorizontal: 18, paddingTop: 16, paddingBottom: 30 },
  header: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    marginBottom: 22,
  },
  brand: { color: "#F4F8FF", fontSize: 23, fontWeight: "900", letterSpacing: 2.2 },
  tagline: { color: "#6485A6", fontSize: 9, letterSpacing: 2, marginTop: 3 },
  statusPill: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#101A28",
    borderColor: "#1C3048",
    borderWidth: 1,
    borderRadius: 30,
    paddingHorizontal: 11,
    paddingVertical: 8,
  },
  statusDot: { width: 7, height: 7, borderRadius: 5, marginRight: 7 },
  statusPillText: { color: "#B7C9DB", fontSize: 9, fontWeight: "800", letterSpacing: 0.8 },
  hero: {
    alignItems: "center",
    backgroundColor: "#0A1422",
    borderColor: "#17314B",
    borderWidth: 1,
    borderRadius: 28,
    paddingTop: 22,
    paddingBottom: 18,
    overflow: "hidden",
  },
  eyebrow: { color: "#43CFE4", fontSize: 12, fontWeight: "700" },
  heroTitle: { color: "#FFFFFF", fontSize: 25, fontWeight: "900", marginTop: 8 },
  heroSubtitle: { color: "#91A8C0", fontSize: 11, marginTop: 7, textAlign: "center", paddingHorizontal: 18 },
  orbitArea: { width: 206, height: 206, alignItems: "center", justifyContent: "center", marginTop: 10 },
  outerRing: {
    position: "absolute",
    width: 190,
    height: 190,
    borderRadius: 100,
    borderWidth: 1.5,
    borderColor: "#1A8CFF",
  },
  connectedRing: { borderColor: "#36D9C5" },
  middleRing: {
    position: "absolute",
    width: 154,
    height: 154,
    borderRadius: 80,
    borderWidth: 1,
    borderColor: "#1A8CFF66",
    backgroundColor: "#0C2033",
  },
  connectButton: {
    width: 122,
    height: 122,
    borderRadius: 70,
    padding: 5,
    backgroundColor: "#1269B8",
    shadowColor: "#1A8CFF",
    shadowOpacity: 0.45,
    shadowRadius: 22,
    shadowOffset: { width: 0, height: 0 },
    elevation: 12,
  },
  connectButtonActive: { backgroundColor: "#087E83", shadowColor: "#38D6C7" },
  connectInner: {
    flex: 1,
    borderRadius: 65,
    borderWidth: 1,
    borderColor: "#7ACBFF88",
    backgroundColor: "#0A1B2C",
    alignItems: "center",
    justifyContent: "center",
  },
  powerGlyph: { color: "#FFFFFF", fontSize: 37, lineHeight: 43 },
  connectLabel: { color: "#DDF5FF", fontSize: 12, fontWeight: "800", marginTop: 2 },
  tapHint: { color: "#6F8EAA", fontSize: 10, marginTop: 2 },
  metricsRow: { flexDirection: "row", marginTop: 14, marginBottom: 24 },
  metricCard: {
    flex: 1,
    minHeight: 100,
    marginHorizontal: 4,
    padding: 11,
    borderRadius: 18,
    backgroundColor: "#0B1420",
    borderWidth: 1,
    borderColor: "#182A3D",
    alignItems: "center",
    justifyContent: "center",
  },
  metricGlyph: { color: "#36C9E2", fontSize: 17, fontWeight: "800" },
  metricValue: { color: "#F2F7FF", fontSize: 18, fontWeight: "800", marginTop: 4, maxWidth: "100%" },
  metricCompact: { fontSize: 12 },
  metricUnit: { color: "#7894AE", fontSize: 9, marginTop: 1 },
  metricLabel: { color: "#7894AE", fontSize: 10, marginTop: 5 },
  sectionHeader: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    marginBottom: 11,
    marginTop: 4,
  },
  sectionTitle: { color: "#F1F6FC", fontSize: 15, fontWeight: "800" },
  sectionCaption: { color: "#6F88A1", fontSize: 10, marginTop: 4 },
  linkText: { color: "#35BDE0", fontSize: 11, fontWeight: "700" },
  selectedServer: {
    flexDirection: "row",
    alignItems: "center",
    padding: 13,
    backgroundColor: "#0D1B2A",
    borderWidth: 1,
    borderColor: "#1B4D70",
    borderRadius: 19,
    marginBottom: 22,
  },
  flagBox: {
    width: 44,
    height: 44,
    borderRadius: 14,
    backgroundColor: "#14283B",
    alignItems: "center",
    justifyContent: "center",
  },
  flag: { fontSize: 25 },
  serverInfo: { flex: 1, marginLeft: 12 },
  serverName: { color: "#F1F6FC", fontSize: 13, fontWeight: "800" },
  serverProtocol: { color: "#7D96AF", fontSize: 10, marginTop: 4 },
  pingBox: { alignItems: "flex-end", marginRight: 12 },
  pingValue: { color: "#45D6B0", fontSize: 12, fontWeight: "800" },
  pingLabel: { color: "#66839D", fontSize: 8, marginTop: 3, letterSpacing: 1 },
  chevron: { color: "#6F9AB9", fontSize: 23 },
  serverRow: {
    flexDirection: "row",
    alignItems: "center",
    paddingVertical: 12,
    paddingHorizontal: 13,
    marginBottom: 8,
    borderRadius: 16,
    backgroundColor: "#0A121D",
    borderWidth: 1,
    borderColor: "#172638",
  },
  serverRowActive: { borderColor: "#1A8CFF", backgroundColor: "#0D1C2C" },
  serverFlag: { fontSize: 23, width: 35 },
  serverPing: { color: "#8BA6BE", fontSize: 11, marginRight: 12 },
  selectedMark: { color: "#35D6B0", fontSize: 15, fontWeight: "900" },
  bottomActions: { flexDirection: "row", marginTop: 13 },
  actionButton: {
    flex: 1,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    paddingVertical: 15,
    marginHorizontal: 4,
    borderRadius: 16,
    backgroundColor: "#101D2B",
    borderWidth: 1,
    borderColor: "#1D344B",
  },
  actionIcon: { color: "#35C5E4", fontSize: 17, marginRight: 8 },
  actionText: { color: "#D7E5F2", fontSize: 11, fontWeight: "700" },
  footer: { color: "#3F5C77", fontSize: 9, textAlign: "center", letterSpacing: 2, marginTop: 23 },
  pressed: { opacity: 0.75, transform: [{ scale: 0.985 }] },
});

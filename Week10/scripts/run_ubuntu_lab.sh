#!/usr/bin/env bash
# IT 123 Week 10: isolated Ubuntu firewall and WireGuard demonstration.
# Run as root. Creates and removes only dedicated Week 10 test resources.
set -Eeuo pipefail

NS=it123w10
HOST_IF=w10under0
PEER_IF=w10under1
SERVER_WG=w10wg0
CLIENT_WG=w10wg1
HOST_IP=198.18.10.1
PEER_IP=198.18.10.2
SERVER_TUNNEL=10.77.10.1
CLIENT_TUNNEL=10.77.10.2

KEY_DIR=''
WEB_DIR=''
SERVER_PIDS=()
NS_CREATED=0
HOST_IF_CREATED=0
WG_SERVER_CREATED=0
INBOUND_ALLOW=0
OUTBOUND_DENY=0
WG_UNDERLAY_ALLOW=0
WG_RESOURCE_ALLOW=0

cleanup() {
  local result=$?
  trap - EXIT
  trap - ERR
  set +e
  echo '=== CLEANUP OF TEMPORARY WEEK 10 RESOURCES ==='
  if (( OUTBOUND_DENY )); then ufw --force delete deny out on "$HOST_IF" to "$PEER_IP" port 18081 proto tcp; fi
  if (( INBOUND_ALLOW )); then ufw --force delete allow in on "$HOST_IF" from "$PEER_IP" to "$HOST_IP" port 18080 proto tcp; fi
  if (( WG_RESOURCE_ALLOW )); then ufw --force delete allow in on "$SERVER_WG" from "$CLIENT_TUNNEL" to "$SERVER_TUNNEL" port 18082 proto tcp; fi
  if (( WG_UNDERLAY_ALLOW )); then ufw --force delete allow in on "$HOST_IF" from "$PEER_IP" to "$HOST_IP" port 51820 proto udp; fi
  for pid in "${SERVER_PIDS[@]}"; do kill "$pid" 2>/dev/null; done
  if (( WG_SERVER_CREATED )); then ip link delete "$SERVER_WG" 2>/dev/null; fi
  if (( NS_CREATED )); then ip netns delete "$NS" 2>/dev/null; fi
  if (( HOST_IF_CREATED )); then ip link delete "$HOST_IF" 2>/dev/null; fi
  if [[ -n "$KEY_DIR" ]]; then
    rm -f -- "$KEY_DIR/server.key" "$KEY_DIR/client.key"
    rmdir -- "$KEY_DIR" 2>/dev/null
  fi
  if [[ -n "$WEB_DIR" ]]; then
    rm -f -- "$WEB_DIR/inbound/index.html" "$WEB_DIR/outbound/index.html" "$WEB_DIR/vpn/index.html"
    rmdir -- "$WEB_DIR/inbound" "$WEB_DIR/outbound" "$WEB_DIR/vpn" "$WEB_DIR" 2>/dev/null
  fi
  echo 'Temporary interfaces, namespace, servers, firewall rules, and private keys removed.'
  echo "LAB_EXIT_CODE=$result"
  exit "$result"
}
trap cleanup EXIT
trap 'echo "FAILED at line $LINENO: $BASH_COMMAND" >&2' ERR

if [[ $EUID -ne 0 ]]; then echo 'Run this script as root.' >&2; exit 1; fi
for tool in ip ufw wg curl python3; do command -v "$tool" >/dev/null; done
if ip netns list | grep -q "^$NS\b" || ip link show "$HOST_IF" >/dev/null 2>&1 || ip link show "$SERVER_WG" >/dev/null 2>&1; then
  echo 'Week 10 test resource names already exist; refusing to overwrite them.' >&2
  exit 1
fi
for port in 18080 18081 18082 51820; do
  if ss -H -tuln "( sport = :$port )" | grep -q .; then
    echo "Port $port is already listening; refusing to use it." >&2
    exit 1
  fi
done

echo '=== SETUP: ISOLATED CLIENT NETWORK ==='
date -u
ip netns add "$NS"
NS_CREATED=1
ip link add "$HOST_IF" type veth peer name "$PEER_IF"
HOST_IF_CREATED=1
ip link set "$PEER_IF" netns "$NS"
ip addr add "$HOST_IP/30" dev "$HOST_IF"
ip link set "$HOST_IF" up
ip netns exec "$NS" ip addr add "$PEER_IP/30" dev "$PEER_IF"
ip netns exec "$NS" ip link set "$PEER_IF" up
ip netns exec "$NS" ip link set lo up
ip -br addr show "$HOST_IF"
ip netns exec "$NS" ip -br addr show "$PEER_IF"

WEB_DIR=$(mktemp -d /tmp/it123w10-web.XXXXXX)
mkdir -p "$WEB_DIR/inbound" "$WEB_DIR/outbound" "$WEB_DIR/vpn"
printf 'WEEK10_INBOUND_OK\n' > "$WEB_DIR/inbound/index.html"
printf 'WEEK10_OUTBOUND_OK\n' > "$WEB_DIR/outbound/index.html"
printf 'WEEK10_VPN_RESOURCE_OK\n' > "$WEB_DIR/vpn/index.html"
python3 -m http.server 18080 --bind "$HOST_IP" --directory "$WEB_DIR/inbound" > /dev/null 2>&1 & SERVER_PIDS+=("$!")
ip netns exec "$NS" python3 -m http.server 18081 --bind "$PEER_IP" --directory "$WEB_DIR/outbound" > /dev/null 2>&1 & SERVER_PIDS+=("$!")
sleep 1
curl --noproxy '*' -fsS --max-time 3 "http://$HOST_IP:18080/"
ip netns exec "$NS" curl --noproxy '*' -fsS --max-time 3 "http://$PEER_IP:18081/"

expect_blocked() {
  local label=$1
  shift
  if "$@"; then
    echo "$label: UNEXPECTED SUCCESS" >&2
    exit 1
  else
    echo "$label: BLOCKED AS EXPECTED"
  fi
}

echo '=== TASK 1A: INBOUND FIREWALL RULE ==='
expect_blocked 'Inbound before allow rule' ip netns exec "$NS" curl --noproxy '*' -fsS --connect-timeout 2 --max-time 3 "http://$HOST_IP:18080/"
ufw allow in on "$HOST_IF" from "$PEER_IP" to "$HOST_IP" port 18080 proto tcp
INBOUND_ALLOW=1
echo 'Inbound rule configuration:'
ufw status numbered | grep -F '18080/tcp'
ip netns exec "$NS" curl --noproxy '*' -fsS --max-time 5 "http://$HOST_IP:18080/"
echo 'Inbound with allow rule: SUCCESS'
ufw --force delete allow in on "$HOST_IF" from "$PEER_IP" to "$HOST_IP" port 18080 proto tcp
INBOUND_ALLOW=0
expect_blocked 'Inbound after disabling allow rule' ip netns exec "$NS" curl --noproxy '*' -fsS --connect-timeout 2 --max-time 3 "http://$HOST_IP:18080/"

echo '=== TASK 1B: OUTBOUND FIREWALL RULE ==='
curl --noproxy '*' -fsS --max-time 5 "http://$PEER_IP:18081/"
ufw deny out on "$HOST_IF" to "$PEER_IP" port 18081 proto tcp
OUTBOUND_DENY=1
echo 'Outbound rule configuration:'
ufw status numbered | grep -F '18081/tcp'
expect_blocked 'Outbound with scoped deny' curl --noproxy '*' -fsS --connect-timeout 2 --max-time 3 "http://$PEER_IP:18081/"
echo 'Outbound deny rule enabled: access blocked without changing the system-wide outgoing policy.'
ufw --force delete deny out on "$HOST_IF" to "$PEER_IP" port 18081 proto tcp
OUTBOUND_DENY=0
curl --noproxy '*' -fsS --max-time 5 "http://$PEER_IP:18081/"
echo 'Outbound deny rule disabled: access restored.'

echo '=== TASK 2: WIREGUARD VPN ==='
KEY_DIR=$(mktemp -d /etc/wireguard/it123w10-keys.XXXXXX)
chmod 700 "$KEY_DIR"
umask 077
wg genkey > "$KEY_DIR/server.key"
wg genkey > "$KEY_DIR/client.key"
SERVER_PUBLIC=$(wg pubkey < "$KEY_DIR/server.key")
CLIENT_PUBLIC=$(wg pubkey < "$KEY_DIR/client.key")
ip link add "$SERVER_WG" type wireguard
WG_SERVER_CREATED=1
ip netns exec "$NS" ip link add "$CLIENT_WG" type wireguard
wg set "$SERVER_WG" private-key "$KEY_DIR/server.key" listen-port 51820 peer "$CLIENT_PUBLIC" allowed-ips "$CLIENT_TUNNEL/32"
ip netns exec "$NS" wg set "$CLIENT_WG" private-key "$KEY_DIR/client.key" peer "$SERVER_PUBLIC" allowed-ips "$SERVER_TUNNEL/32" endpoint "$HOST_IP:51820" persistent-keepalive 15
ip addr add "$SERVER_TUNNEL/30" dev "$SERVER_WG"
ip netns exec "$NS" ip addr add "$CLIENT_TUNNEL/30" dev "$CLIENT_WG"
ip link set "$SERVER_WG" up
ufw allow in on "$HOST_IF" from "$PEER_IP" to "$HOST_IP" port 51820 proto udp
WG_UNDERLAY_ALLOW=1
ufw allow in on "$SERVER_WG" from "$CLIENT_TUNNEL" to "$SERVER_TUNNEL" port 18082 proto tcp
WG_RESOURCE_ALLOW=1
python3 -m http.server 18082 --bind "$SERVER_TUNNEL" --directory "$WEB_DIR/vpn" > /dev/null 2>&1 & SERVER_PIDS+=("$!")
sleep 1
expect_blocked 'Protected resource before VPN connection' ip netns exec "$NS" curl --noproxy '*' -fsS --connect-timeout 2 --max-time 3 "http://$SERVER_TUNNEL:18082/"

ip netns exec "$NS" ip link set "$CLIENT_WG" up
ip netns exec "$NS" ping -c 2 -W 2 "$SERVER_TUNNEL"
ip netns exec "$NS" curl --noproxy '*' -fsS --max-time 5 "http://$SERVER_TUNNEL:18082/"
HANDSHAKE=$(wg show "$SERVER_WG" latest-handshakes | awk '{print $2}')
if [[ ! "$HANDSHAKE" =~ ^[0-9]+$ ]] || (( HANDSHAKE == 0 )); then
  echo 'No completed WireGuard handshake was recorded.' >&2
  exit 1
fi
echo "VPN connected: handshake timestamp $HANDSHAKE"
wg show "$SERVER_WG"
echo 'Protected resource over VPN: SUCCESS'

ip netns exec "$NS" ip link set "$CLIENT_WG" down
ip netns exec "$NS" ip -br link show "$CLIENT_WG"
expect_blocked 'Protected resource after VPN disconnect' ip netns exec "$NS" curl --noproxy '*' -fsS --connect-timeout 2 --max-time 3 "http://$SERVER_TUNNEL:18082/"
ip netns exec "$NS" ip link set "$CLIENT_WG" up
ip netns exec "$NS" curl --noproxy '*' -fsS --max-time 5 "http://$SERVER_TUNNEL:18082/"
echo 'VPN reconnected: protected resource available again'
echo '=== FIREWALL RULES DURING VPN TEST ==='
ufw status numbered
echo 'WEEK10_ALL_TESTS_PASSED'

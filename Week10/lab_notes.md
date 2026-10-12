# IT 123 - Week 10 firewall and VPN configuration

- **Date performed:** October 12, 2026
- **System:** Existing VirtualBox `ubuntu_server`, Ubuntu 26.04.1 LTS
- **Source:** Student-provided three-page *Week 10 - Laboratory Guide - Firewall and VPN Configuration (Windows OS)*
- **Scope:** Ubuntu adaptation, as requested. Windows Defender Firewall, Windows VPN settings, and the Windows-specific screenshots could not be performed on this Ubuntu VM.

## What was done

The VM already had UFW enabled with incoming traffic denied by default and outgoing traffic allowed. It also had live Week 7 DNS, DHCP, Apache, FTPS, and SSH services. A pre-existing VirtualBox snapshot named `Week10-before-firewall-vpn` was available before this run. I left the existing services and their UFW rules in place and used a temporary network namespace, `it123w10`, as an isolated test client inside the same VM.

The namespace is a separate Linux network stack, **not a second VM or an external VPN provider**. The underlying test link was `198.18.10.1/30` (server side) to `198.18.10.2/30` (client side). The WireGuard tunnel used `10.77.10.1/30` to `10.77.10.2/30`. No router port-forwarding or public VPN endpoint was created.

## Step 1 - Record the existing firewall and service state

The starting [UFW configuration](evidence/01-ufw-before.txt) was active with `deny (incoming)` and `allow (outgoing)`. SSH port 22 and Apache port 80 were already allowed, along with narrowly scoped Week 7 lab-service rules. [Baseline output](evidence/00-baseline.txt) records the interfaces, routes, service states, and WireGuard tool availability after installing `wireguard-tools`.

Before changing anything, the test script checks that its interface names and ports are free. It creates a virtual Ethernet pair and a test client namespace without changing the VM's NAT interface, default route, or Week 7 bridge.

## Step 2 - Create and test an inbound rule

A temporary HTTP test server listened on `198.18.10.1:18080`. The namespace client could not connect under UFW's default inbound deny policy. I added a UFW **allow inbound** rule restricted to the test interface and client address:

```bash
sudo ufw allow in on w10under0 from 198.18.10.2 to 198.18.10.1 port 18080 proto tcp
```

The client then received `WEEK10_INBOUND_OK`. After deleting the rule, the same request timed out again. The rule and both behaviors appear in [the live test output](evidence/02-live-tests.txt) and [the firewall screenshot](screenshots/01-firewall-tests.png).

## Step 3 - Create and test an outbound rule

Because this VM already allows outgoing traffic by default, an extra outbound *allow* rule would change nothing. To demonstrate a meaningful outbound rule without disrupting the whole VM, I added a **deny outbound** rule for only the test peer and port `18081/tcp`:

```bash
sudo ufw deny out on w10under0 to 198.18.10.2 port 18081 proto tcp
```

Before the rule, the Ubuntu server fetched `WEEK10_OUTBOUND_OK` from the test client. With the rule enabled, the request timed out. After deleting the rule, the request succeeded again. The VM's system-wide outgoing policy remained `allow` throughout.

## Step 4 - Set up and test a VPN

The guide's Windows built-in L2TP/IPsec example needs a provider endpoint and credentials, which were not supplied. I used **WireGuard** to make a real encrypted tunnel between the Ubuntu server and the isolated namespace. The private keys were generated inside the VM under `/etc/wireguard`, where this Ubuntu release's AppArmor profile permits WireGuard to read them. Keys were removed after the test and are absent from Git.

UFW temporarily permitted UDP `51820` only from `198.18.10.2` on the test interface. The protected HTTP resource listened on the tunnel address `10.77.10.1:18082` and was allowed only from tunnel client `10.77.10.2`. It was inaccessible before connecting the tunnel. With WireGuard up, the peer ping received **2 of 2 replies**, a current WireGuard handshake and traffic counters were observed, and the client retrieved `WEEK10_VPN_RESOURCE_OK`.

I brought the client WireGuard interface down. Its status showed `DOWN`, and the protected resource became inaccessible. Bringing it back up restored access. See the [VPN status screenshot](screenshots/02-vpn-connected-disconnected.png), [temporary VPN firewall rules](screenshots/03-vpn-firewall-rules.png), and [full live output](evidence/02-live-tests.txt).

This local tunnel did not route internet traffic, so it was **not** used to claim a changed public IP address. It proved tunnel establishment, encrypted data transfer, and access to a tunnel-only resource instead.

## Step 5 - Restore the VM and verify

The test script deleted its temporary UFW rules, HTTP servers, namespace, virtual interfaces, WireGuard keys, and active tunnel. It left `wireguard-tools` installed so the demonstration can be repeated. An exact comparison found [UFW before](evidence/01-ufw-before.txt) and [UFW after](evidence/03-ufw-after.txt) identical. [Final checks](evidence/04-final-state.txt) found no test namespace, interfaces, or key directory; SSH, Apache, DNS, DHCP, and FTPS remained active; and Apache returned HTTP 200. The [final-state screenshot](screenshots/04-final-state.png) shows these checks.

## Reproduce the lab

The tested [script](scripts/run_ubuntu_lab.sh) performs all steps and automatically cleans up, including when a step fails. On the Ubuntu VM, install `wireguard-tools`, copy the script to the VM, and run it as root:

```bash
sudo apt-get install -y wireguard-tools
sudo bash run_ubuntu_lab.sh
```

The script deliberately uses ports `18080`-`18082` and `51820`, and refuses to run if those ports or its test interface names are already in use. Its final success marker is `WEEK10_ALL_TESTS_PASSED` followed by `LAB_EXIT_CODE=0`. It is a temporary lab demonstration, not a persistent VPN service.

## Results and limits

| Check | Result |
|---|---|
| Inbound rule added / removed | HTTP allowed / blocked as expected |
| Outbound deny added / removed | HTTP blocked / allowed as expected |
| WireGuard handshake | Recorded with nonzero transfer counters |
| Protected resource before / during / after VPN | Blocked / accessible / blocked |
| VPN reconnect | Protected resource accessible again |
| Original UFW rules after cleanup | Exact match |
| Existing services | Five active; Apache HTTP 200 |

The work demonstrates Ubuntu equivalents of the guide's firewall and VPN concepts. It does not produce Windows Defender settings, a Windows VPN profile, an external VPN account, or a public-IP change. Moodle submission was not performed.

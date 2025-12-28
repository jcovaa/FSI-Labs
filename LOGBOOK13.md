# Lab 13 Report

The objective of this lab is to understand how packet sniffing and spoofing work in network security. The lab explores two major threats in network communication: the ability to intercept packets (sniffing) and the ability to forge packets (spoofing). By implementing sniffer programs using Scapy and understanding the underlying technologies, we gain in-depth knowledge of how these attacks work and how they can be used by both security experts and attackers.

## Lab Setup

### Environment Configuration

The lab environment consists of three machines connected to the same LAN using Docker containers:

- **Host A**: IP 10.9.0.5
- **Host B**: IP 10.9.0.6  
- **Attacker Container**: IP 10.9.0.1 (configured in host mode)

### Container Setup

1. Start the containers:

```bash
docker-compose build  # Build the container images
docker-compose up     # Start the containers

dockps
# Output shows container IDs and names:
fa95f3f358cf  hostA-10.9.0.5
8d60d14c695d  hostB-10.9.0.6
1b70bf4b9b03  seed-attacker
```

2. Access shells on containers:

```bash
# Get shell on Host A
docksh hostA-10.9.0.5

# Get shell on Host B
docksh hostB-10.9.0.6

# Get shell on attacker container (host mode)
docksh seed-attacker
```

3. Identify the network interface:

The attacker container runs in host mode, allowing it to see all network traffic. The network interface name is in the format `br-<network_id>`. We can find it using `ifconfig` or `docker network ls`:


![setup](docs/images/logbook13/task1_1/setup.png)
_Figure 1: Lab containers IDs and network bridge identification for packet sniffing._

## Solving the tasks

### Task 1.1.A: Sniffing Packets

**Objective:** The main goal of this task is to understand how packet sniffing works by implementing a simple sniffer using Python and the Scapy library to capture and analyze network packets. Demonstrate packet sniffing by generating traffic from Host A and Host B containers, and explain the different protocol layers of the sniffed packets.

#### Procedure

1. Create the sniffer program in the shared volumes directory:

The attacker container has a shared folder (`/volumes`) mounted from the VM. We write our sniffer code in the VM at `./volumes/sniffer.py`, making it accessible inside the container.

2. The sniffer program uses Scapy's `sniff()` function to capture packets:

```python
#!/usr/bin/env python3

from scapy.all import *

packet_count = 0 

def print_pkt(pkt):
    global packet_count
    packet_count += 1
    print(f"\n=== Packet #{packet_count} ===")
    pkt.show()

pkt = sniff(iface='br-925405a85591', filter='icmp', prn=print_pkt)
```

The `sniffer.py` script:
- Captures packets on the network interface `br-925405a85591`
- Filters for ICMP packets only
- Prints each captured packet's details using the `show()` method

3. Make the script executable and run it with root privileges (required for packet sniffing):

```bash
chmod a+x sniffer.py
sudo sniffer.py
```

4. Generate traffic from Host A:

From Host A container, send ICMP ping packets to Host B:

![ping_A_B](docs/images/logbook13/task1_1/ping_task_1_1.png)
_Figure 2: ICMP ping results showing successful connectivity from Host A (10.9.0.5) to Host B (10.9.0.6)._ 

5. Generate traffic from Host B:

From Host B container, send ICMP ping packets to Host A:

![ping_B_A](docs/images/logbook13/task1_1/ping_fromB_task1_1.png)
_Figure 3: ICMP ping results showing successful connectivity from Host B (10.9.0.6) to Host A (10.9.0.5)._ 


This confirmed bidirectional connectivity between hostA (`10.9.0.5`) and hostB (`10.9.0.6`).

6. Observe the sniffed packets:

The sniffer running on the attacker container captures both the ICMP echo-request and echo-reply packets.

#### Analysis of Packet Layers

When we examine the sniffed packets, we can observe multiple protocol layers in the network stack:

##### Packet #1: ICMP Echo Request (10.9.0.5 → 10.9.0.6)

![sniffed_echo_request](docs/images/logbook13/task1_1/packet_root_1_task1_1.png)
_Figure 4: Terminal output of sniffer.py showing the details of the captured ICMP Echo Request packet from HostA to HostB._

**Layer Explanation:**

1. **Ethernet Layer:**
   - `dst`: Destination MAC address (02:42:0a:09:00:06) - Host B's MAC
   - `src`: Source MAC address (02:42:0a:09:00:05) - Host A's MAC
   - `type`: IPv4 - indicates the next layer protocol

2. **IP Layer:**
   - `version`: IPv4 protocol version
   - `ihl`: Internet Header Length = 5 (20 bytes)
   - `tos`: Type of Service = 0x0 (no special handling)
   - `len`: Total packet length = 84 bytes
   - `id`: Packet identification = 972
   - `flags`: DF (Don't Fragment) flag is set
   - `ttl`: Time To Live = 64 hops
   - `proto`: icmp - indicates the next layer protocol
   - `chksum`: IP header checksum = 0x22c1
   - `src`: Source IP address = 10.9.0.5 (Host A)
   - `dst`: Destination IP address = 10.9.0.6 (Host B)

3. **ICMP Layer:**
   - `type`: echo-request (ping request)
   - `code`: 0 (standard echo request)
   - `chksum`: ICMP checksum = 0x200d
   - `id`: Identifier = 0x35 (used to match request/reply)
   - `seq`: Sequence number = 0x1 (first packet)

4. **Raw Data Layer (Payload):**
   - Contains the actual data payload of the ICMP packet
   - Includes timestamp and padding bytes

##### Packet #2: ICMP Echo Reply (10.9.0.6 → 10.9.0.5)

![sniffed_echo_reply](docs/images/logbook13/task1_1/packet_root_2_task1_1.png)
_Figure 5: Terminal output of sniffer.py showing the details of the captured ICMP Echo Reply packet from HostB to HostA._

**Key Differences in Echo Reply:**

- **Ethernet Layer**: Source and destination MAC addresses are swapped
- **IP Layer**: 
  - Source and destination IP addresses are swapped
  - Different packet ID (65298)
  - Different checksum (0x677a) due to address changes
- **ICMP Layer**:
  - `type`: echo-reply (response to ping)
  - Different checksum (0x280d)
  - Same `id` (0x35) and `seq` (0x1) to match with the request
- **Raw Data**: Identical payload as the request

**Summary of Layer Functions:**

- **Ethernet Layer:** Responsible for local delivery of frames between devices on the same network segment. It uses MAC addresses to identify source and destination hardware.
- **IP Layer:** Handles logical addressing and routing of packets across different networks. It uses IP addresses to deliver packets from source to destination, possibly across multiple hops.
- **ICMP Layer:** Used for network diagnostics and control, such as sending error messages and operational information (for example: ping requests and replies).
- **Raw Data Layer:** Contains the actual payload or data being transmitted



**Note:** The Scapy library makes use of privileged operations. If you try to run the sniffer script as a normal user inside the container, it will fail with a permission error because capturing packets requires root privileges.

![permission_error](docs/images/logbook13/task1_1/sniffer_py_without_root_task1_1.png)
_Figure 6: Terminal output showing PermissionError when running sniffer.py as an unprivileged user. This demonstrates that root privileges are required for packet sniffing with Scapy._

### Task 1.1.B: Sniffing with Filters

**Objective:** Learn how to use BPF (Berkeley Packet Filter) syntax to capture specific types of packets. Instead of capturing all packets, we can apply filters to sniff only the packets we're interested in.

#### BPF Filter Syntax

BPF filters allow us to specify criteria for packet capture using a simple yet powerful syntax. Common filter expressions include:

- **Protocol filters:** `icmp`, `tcp`, `arp`
- **Host filters:** `host <IP>`, `src host <IP>`, `dst host <IP>`
- **Port filters:** `port <number>`, `src port <number>`, `dst port <number>`
- **Network filters:** `net <CIDR>`
- **Logical operators:** `and`, `or`, `not`

For a comprehensive list of BPF filter options and examples, see the [BPF Reference Guide](https://fortinetweb.s3.amazonaws.com/docs.fortinet.com/v2/attachments/1a80aabb-b2dd-11ed-8e6d-fa163e15d75b/BPF_Reference_Guide.pdf).

#### Implementation

We created an enhanced sniffer program `sniffer_with_filters.py` that accepts different filter modes as command-line arguments:

```python
#!/usr/bin/env python3

from scapy.all import *
import sys

packet_count = 0

def print_pkt(pkt):
    global packet_count
    packet_count += 1
    print(f"\n=== Packet #{packet_count} ===")
    pkt.show()

def usage():
    print("Usage:")
    print("  sniffer_with_filters.py icmp")
    print("  sniffer_with_filters.py tcp")
    print("  sniffer_with_filters.py subnet")
    sys.exit(1)

if len(sys.argv) != 2:
    usage()

mode = sys.argv[1]

if mode == "icmp":
    bpf_filter = "icmp"

elif mode == "tcp":
    bpf_filter = "tcp and src host 10.9.0.5 and dst port 23"

elif mode == "subnet":
    bpf_filter = "net 128.230.0.0/16"

else:
    usage()

print(f"Starting sniffer with filter: {bpf_filter}")

pkt = sniff(iface='br-925405a85591', filter=bpf_filter, prn=print_pkt)
```

Make the script executable:

```bash
chmod a+x sniffer_with_filters.py
```

#### Filter 1: Capture Only ICMP Packets

**BPF Filter:** `icmp`

This filter captures only Internet Control Message Protocol packets (such as ping requests and replies).

**Running the sniffer:**

```bash
sniffer_with_filters.py icmp
```

**Generating traffic:**

From Host A (10.9.0.5), send 2 ping packets to Host B:

```bash
ping 10.9.0.6 -c 2
```

**Observed results:**

![Ping statistics](docs/images/logbook13/task1_1/imcp/ping.png)
_Figure 7: Ping command output from Host A to Host B (2 packets sent, 2 received)._

![ICMP echo-request sniffed](docs/images/logbook13/task1_1/imcp/pck1.png)
_Figure 8: Sniffer output showing the first ICMP Echo Request (packet 1) from Host A to Host B._

![ICMP echo-reply sniffed](docs/images/logbook13/task1_1/imcp/pck2.png)
_Figure 9: Sniffer output showing the first ICMP Echo Reply (packet 2) from Host B to Host A._

- The sniffer captures 2 ICMP echo-request packets (outgoing from Host A) and 2 ICMP echo-reply packets (incoming from Host B), which matches the expected behavior for 2 pings.
- Each packet shows the Ethernet, IP, and ICMP layers
- The filter correctly ignores all non-ICMP traffic (TCP, UDP, etc.)

#### Filter 2: Capture TCP Packets from a Specific IP to Port 23

**BPF Filter:** `tcp and src host 10.9.0.5 and dst port 23`

This filter captures only TCP packets that:
- Originate from IP address 10.9.0.5 (Host A)
- Are destined for port 23 (Telnet service)

**Running the sniffer:**

```bash
sniffer_with_filters.py tcp
```

**Generating traffic:**
From Host A (`10.9.0.5`), initiate a Telnet session (port 23) to Host B (`10.9.0.6`):
```bash
telnet 10.9.0.6 23
```

**Observed behavior:**

The connection succeeded, and Host B presented a login prompt:
![Telnet session login prompt](docs/images/logbook13/task1_1/telnet_login.png)
_Figure 10: Telnet session from Host A to Host B showing the login prompt and successful login._

This confirms that Host B is intentionally running a Telnet daemon (`telnetd`) as part of the SEED Lab environment, despite Telnet being disabled by default in real-world Ubuntu systems due to its insecurity.

Sniffer output analysis:
The sniffer captured 32 packets, revealing:
- The replies weren’t captured because the BPF filter `src host 10.9.0.5 and dst port 23` only matches packets sent by Host A to port 23.
- Plaintext user credentials: the username `seed` and password `dees` were transmitted as raw ASCII and appear in packet payloads, as shown in the figures below:

![Packet 24: Telnet password character 'd'](docs/images/logbook13/task1_1/24.png)
_Figure 11: Captured Telnet 24º packet showing the character 'd' of the password in the Raw.load field._

![Packet 25: Telnet password character 'e'](docs/images/logbook13/task1_1/25.png)
_Figure 12: Captured Telnet 25º packet showing the character 'e' of the password in the Raw.load field._

![Packet 26: Telnet password character 'e'](docs/images/logbook13/task1_1/26.png)
_Figure 13: Captured Telnet 26º packet showing the character 'e' of the password in the Raw.load field._

![Packet 27: Telnet password character 's'](docs/images/logbook13/task1_1/27.png)
_Figure 14: Captured Telnet 27º packet showing the character 's' of the password in the Raw.load field._

Telnet transmits credentials in plaintext, making them trivial to steal via sniffing (as demonstrated).


#### Filter 3: Capture Packets from/to a Specific Subnet

**BPF Filter:** `net 128.230.0.0/16`

This filter captures packets where either the source or destination address belongs to the 128.230.0.0/16 subnet (addresses from 128.230.0.0 to 128.230.255.255).

**Running the sniffer:**

```bash
sniffer_with_filters.py subnet
```

**Generating traffic:**

From Host A or Host B, attempt to ping an address in the target subnet:

```bash
ping 128.230.0.1 -c 2
```

**Observed results:**

![Ping statistics for subnet](docs/images/logbook13/task1_1/subnet/ping.png)
_Figure 15: Ping command output from Host A to 128.230.0.1 (2 packets sent, 2 received)._

![Sniffer output: ICMP echo-request to subnet](docs/images/logbook13/task1_1/subnet/pck1.png)
_Figure 16: Sniffer output showing the ICMP Echo Request from Host A to 128.230.0.1._

![Sniffer output: ICMP echo-reply from subnet](docs/images/logbook13/task1_1/subnet/pck2.png)
_Figure 17: Sniffer output showing the ICMP Echo Reply from 128.230.0.1 to Host A._

- The sniffer captured 4 packets: 2 outgoing echo-requests and 2 incoming echo-replies.
- The destination (128.230.0.1) is a live host and responds to ICMP.
- TTL decreased from 64 (source) to 61 (reply), indicating 3 router hops, confirming external routing.
- No local 10.9.0.0/24 traffic was captured, confirming the filter’s precision.

#### Summary of BPF Filter Syntax Used

| Filter Purpose | BPF Syntax | Description |
|----------------|------------|-------------|
| ICMP packets only | `icmp` | Captures all ICMP protocol packets |
| TCP from specific IP to port 23 | `tcp and src host 10.9.0.5 and dst port 23` | Captures TCP packets originating from 10.9.0.5 destined for port 23 |
| Packets from/to subnet | `net 128.230.0.0/16` | Captures packets where source or destination is in the specified subnet |


### **Task 1.2: Spoofing ICMP Packets**

#### Objective  
We demonstrate IP spoofing by constructing and sending an ICMP echo-request packet with a falsified source IP address, and to verify, we use Wireshark to capture that the receiver accepts the packet and responds to the spoofed address.

#### Implementation  
We wrote a Python script (`spoofing_ICMP_packets.py`) using Scapy to build a spoofed ICMP packet:

```python
#!/usr/bin/env python3

from scapy.all import *
a = IP()
a.src = "8.8.8.8"
a.dst = "10.9.0.6"
b = ICMP()
p = a/b

ls(a)


send(p, iface="br-23964aa1b13c")
```

The script explicitly sets the source IP to `8.8.8.8` (Google DNS), while targeting `hostB` (`10.9.0.6`), which is active on the LAN.

#### Execution & Verification  
- The script was executed with root privileges from the attacker container (`seed-attacker`).
- Traffic was captured using Wireshark on interface `br-23964aa1b13c` with filter `host 10.9.0.6`, to isolate all traffic involving the target (`hostB`).

![wireshark](docs/images/logbook13/task1_2/spoof.png)
_Figure 18: This screenshot shows the output of ls(a) from the script `spoofing_ICMP_packets.py`, displaying the fields of the IP header before sending the spoofed packet._


#### Wireshark Analysis  

![wireshark](docs/images/logbook13/task1_2/wireshark.png)
_Figure 19: Wireshark capture of spoofed ICMP traffic. Packets 3–4 show the spoofed echo-request and reply. Packets 1–2 and 5–6 are ARP resolution exchanges between the attacker and `hostB`._


The capture above shows six packets, of which the most relevant are:

| No. | Source       | Destination  | Protocol | Info |
|-----|--------------|--------------|----------|------|
| 3   | `8.8.8.8`    | `10.9.0.6`   | ICMP     | Echo (ping) request *(spoofed)* |
| 4   | `10.9.0.6`   | `8.8.8.8`    | ICMP     | Echo reply *(sent to spoofed IP)* |

The first two packets (1–2) and last two (5–6) are ARP exchanges resolving MAC addresses between the attacker (`10.9.0.1`) and `hostB` (`10.9.0.6`), confirming network connectivity prior to spoofing.

#### Observations  
- The spoofed ICMP echo-request (Packet #3) was successfully transmitted with source IP `8.8.8.8`.
- `hostB` accepted the packet and generated an ICMP echo-reply (Packet #4), directed to `8.8.8.8`.
- No reply reached the attacker, as expected, since `8.8.8.8` is external and unreachable in the lab environment.

#### Conclusion  
This experiment confirms that **IP spoofing is feasible at the network layer**: receivers process packets based on content, not source authenticity. The fact that `hostB` replied to `8.8.8.8` demonstrates a fundamental vulnerability exploited.


### Task 1.3: Traceroute

#### Objective  
The main purpose of this task is to estimate the number of routers (hops) between the attacker machine and a remote destination (8.8.8.8) by sending ICMP echo-request packets with incrementally increasing Time-to-Live (TTL) values, and analyzing the resulting ICMP Time-to-Live Exceeded and Echo Reply messages, replicating the behavior of the standard traceroute tool. TTL (Time To Live) is a number in a packet that limits how far it can travel. Each router it passes reduces the value by 1, when it reaches 0, the packet is dropped.

#### Implementation  
We implemented the following Python script `traceroute.py` using Scapy that:
- Initializes TTL to 1 and increments it after each attempt.
- For each TTL value, constructs and sends an ICMP echo-request packet to 8.8.8.8.
- Uses sr1() to wait for a reply (timeout = 2 seconds), sr1() stands for send and receive, it sends a packet then waits for a single matching response, and returns that response.
- Interprets responses:
    - None → timeout (router did not reply)
    - ICMP type 0 → destination reached (echo reply)
    - Otherwise → intermediate router (time exceeded or other ICMP)

The script stops upon reaching the destination or exceeding MAX_TTL = 70.

```python
#!/usr/bin/env python3

from scapy.all import IP, ICMP, sr1

a = IP()
a.dst = '8.8.8.8'
a.ttl = 1  
MAX_TTL = 70

print(f"Tracing route to {a.dst}")

while a.ttl <= MAX_TTL:
    b = ICMP()
    p = a/b
    reply = sr1(p, timeout=2, verbose=False)

    if reply is None:
        print(f"ttl={a.ttl}: Request Timed Out")
    elif reply.type == 0:
        print(f"ttl={a.ttl}: {reply.src}; Reached Destination ({a.dst})")
        break
    else:
        print(f"ttl={a.ttl}: {reply.src}")
        
    a.ttl += 1
``` 

#### Results: 
The tool successfully traced the route to Google DNS (8.8.8.8), identifying 17 hops:

![traceroute_terminal](docs/images/logbook13/task1_3/traceroute.png)
_Figure 20: Terminal output of traceroute.py showing the 17-hop path to 8.8.8.8_


#### Analysis  
- Hop 1 (10.0.2.2) is the default NAT gateway used by VirtualBox, confirming the SEED VM uses NAT networking.
- Hop 3 timeout: many routers are configured to suppress ICMP Time Exceeded messages for security or performance reasons.
- Hops 11–16 belong to Google’s backbone infrastructure (IP ranges 142.250.0.0/16, 142.251.0.0/16, 192.178.0.0/16), identifiable via WHOIS/public routing data (see [who.is](https://who.is/)).
- The destination is reached after **17 hops**.



## Task 1.4: Sniff-and-Then-Spoof

### Objective  
To implement a program that intercepts ICMP echo-request packets on the LAN and immediately sends forged echo-reply packets, making any host (even non-existent ones) appear reachable to the pinger.

### Implementation  
We wrote the `sniff_spoof.py` script also using Scapy that:
- Sniffs all ICMP traffic on interface `br-23964aa1b13c`.
- When an ICMP echo-request (`type=8`) is detected, it constructs and sends a spoofed echo-reply (`type=0`) with:
    - `src = original dst`, `dst = original src`
    - Matching `id` and `seq`
    - Optional payload copied from request

``` python
#!/usr/bin/env python3
from scapy.all import *

def spoof_reply(pkt):
    if ICMP in pkt and pkt[ICMP].type == 8:
        print(f"Detected Request from {pkt[IP].src} to {pkt[IP].dst}")
        

        ip = IP(src=pkt[IP].dst, dst=pkt[IP].src)
        
        icmp = ICMP(type=0, id=pkt[ICMP].id, seq=pkt[ICMP].seq)

        if Raw in pkt:
            payload = pkt[Raw].load
            spoof_pkt = ip/icmp/payload
        else:
            spoof_pkt = ip/icmp
       
        print(f"Spoofing Reply: {spoof_pkt[IP].src} to {spoof_pkt[IP].dst}\n")
        send(spoof_pkt, verbose=False)


print("Sniffing for ICMP requests...")
sniff(iface='br-23964aa1b13c', filter='icmp', prn=spoof_reply)
``` 

The program runs in the attacker container, which due to host networking and root privileges can monitor the entire `br-23964aa1b13c` bridge interface, allowing it to intercept traffic between other containers.

### Experimental Results

#### Case 1: `ping 1.2.3.4` (non-existent Internet IP)

![Terminal output of ping 1.2.3.4](docs/images/logbook13/task1_4/1234_ping.png)
_Figure 21: `ping 1.2.3.4` succeeding from `hostA`, impossible without active spoofing._

![Terminal output of sniff_spoof.py](docs/images/logbook13/task1_4/1234_spoof.png)
_Figure 22: Terminal output of `sniff_spoof.py` showing detection and spoofing of ICMP echo-requests to `1.2.3.4`._

![Wireshark capture for 1.2.3.4 spoof](docs/images/logbook13/task1_4/1234_wire.png)
_Figure 23: Wireshark capture confirming spoofed ICMP replies for `1.2.3.4`._


**Analysis**: The ping succeeded because our program spoofed replies, even though `1.2.3.4` does not exist.

---

#### Case 2: `ping 10.9.0.99` (non-existent LAN IP)

![Terminal output of ping 10.9.0.99](docs/images/logbook13/task1_4/109099_ping.png)
_Figure 24: `ping 10.9.0.99` failing with “Destination Host Unreachable”, caused by ARP failure, not ICMP spoofing._

![Terminal output of sniff_spoof.py for 10.9.0.99](docs/images/logbook13/task1_4/109099_spoof.png)
_Figure 25: Terminal output of `sniff_spoof.py` showing no spoofing activity for `10.9.0.99`._

![Wireshark capture for 10.9.0.99 ARP](docs/images/logbook13/task1_4/109099_wire.png)
_Figure 26: Wireshark capture showing only ARP requests for `10.9.0.99`, confirming no ICMP spoofing occurred._

**Analysis**: The ping to 10.9.0.99 failed with “Destination Host Unreachable”, and our sniff-and-spoof program detected no ICMP echo-requests. Wireshark confirmed that only ARP requests were sent but received no replies, indicating that the ping process failed. Since no ICMP packet was ever transmitted, our program had nothing to spoof. This behavior is expected. For local subnet targets, ARP resolution must succeed before ICMP can be sent.

---

#### Case 3: `ping 8.8.8.8` (real Internet IP)

![Terminal output of sniff_spoof.py for 8.8.8.8](docs/images/logbook13/task1_4/8888_ping.png)
_Figure 27: Terminal output of `sniff_spoof.py` showing detection and spoofing of ICMP echo-requests to `8.8.8.8`._

![Terminal output of ping 8.8.8.8](docs/images/logbook13/task1_4/8888_spoof.png)
_Figure 28: `ping 8.8.8.8` showing duplicate replies due to both spoofed and real responses._


![Wireshark capture for 8.8.8.8 spoof](docs/images/logbook13/task1_4/8888_wire.png)
_Figure 29: Wireshark capture confirming spoofed ICMP replies and duplicate replies for `8.8.8.8`._

**Analysis**: The ping succeeded and showed a duplicate reply (DUP!), confirming that both our spoofed reply and Google’s real reply were received and accepted by the OS.

### Routing Behavior Analysis

To interpret the sniff-and-spoof results, we used `ip route get` to determine how traffic is routed for each target and whether ICMP is generated.

![Screenshot of ip route get commands for 8.8.8.8, 10.9.0.9, and 1.2.3.4](docs/images/logbook13/task1_4/route.png)
_Figure 30: Output of `ip route get` for different targets, showing the routing path and interface used for each destination._

| Target | ip route get Output | Interpretation |
|--------|----------------------|----------------|
| 1.2.3.4 | `1.2.3.4 via 10.0.2.2 dev enp0s3` | Routed through the NAT gateway (`10.0.2.2`) on `enp0s3`. ICMP packets are sent, allowing our program to intercept and spoof replies. |
| 10.9.0.99 | `10.9.0.99 dev br-23964aa1b13c` | Considered local on `br-23964aa1b13c`. The system attempts direct delivery via ARP, since no host owns `10.9.0.99`, ARP fails, no ICMP is sent, and our program has nothing to spoof. |
| 8.8.8.8 | `8.8.8.8 via 10.0.2.2 dev enp0s3` | Same as `1.2.3.4`, external routing via gateway leads to ICMP generation and successful spoofing alongside real replies. |

**Key Insight**: The routing decision (local vs. via gateway) dictates whether ICMP is sent, only routed destinations trigger ICMP echo requests that our sniffer can intercept. Consequently:
- 1.2.3.4 and 8.8.8.8 succeed (routed → ICMP sent → spoofing possible)
- 10.9.0.99 fails (local → ARP fails → no ICMP)

#### Case 1 (1.2.3.4)
`ip route get 1.2.3.4` confirms routing via 10.0.2.2 (VirtualBox NAT), so ICMP traffic is generated, enabling our program to intercept and spoof, making the ping appear successful.

#### Case 2 (10.9.0.99)
`ip route get 10.9.0.99` shows the destination is local (`dev br-23964aa1b13c`), so the system uses ARP to resolve a MAC address for direct delivery. Since no device responds to “Who has 10.9.0.99?”, the ping fails before any ICMP is sent, and our program does not act.

#### Case 3 (8.8.8.8)
Like 1.2.3.4, `ip route get 8.8.8.8` routes via 10.0.2.2, so ICMP packets are sent. Our spoofed replies are injected alongside Google’s real replies, producing duplicate responses in the ping output.

### Overall Conclusion of this task

This task demonstrated that by combining packet sniffing and spoofing, an attacker can manipulate network responses to make any host appear reachable, even non-existent ones.

For Internet targets like `1.2.3.4`, our program successfully intercepted ICMP echo-requests and forged replies with matching identifiers, causing the ping command to report success. This proves that spoofing is effective even when the destination is a non-existing host on the Internet

For local targets like `10.9.0.99`, no ICMP packets were generated because the system could not resolve the target’s MAC address. As a result, our program had nothing to intercept, highlighting a limitation of pure ICMP spoofing for local hosts without additional techniques (ARP spoofing).

Most notably, for real Internet hosts like `8.8.8.8`, our program generated spoofed replies that arrived alongside (or before) the legitimate ones from Google. The ping output showed one duplicate reply (DUP!), confirming that two replies were received for the same sequence number. This demonstrates that:
  - Our spoofed reply was accepted by the operating system.
  - The OS does not validate whether only one host should respond, it accepts the first valid reply it receives.
  - In real-world attacks, this allows an attacker to inject false responses into active connections or hide their presence by mimicking legitimate traffic.

This exercise underscores how easily trust-based network protocols can be exploited, systems accept packets based on content (like ID and sequence), not origin/source authenticity. 





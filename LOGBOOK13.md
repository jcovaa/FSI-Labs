# Lab 13 Report

This lab objective is to understand how packet sniffing and spoofing work in network security. The lab explores two major threats in network communication: the ability to intercept packets (sniffing) and the ability to forge packets (spoofing). By implementing sniffer programs using Scapy and understanding the underlying technologies, we gain in-depth knowledge of how these attacks work and how they can be used by both security experts and attackers.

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
_Figure 1: Lab containers id's and network bridge identification for packet sniffing._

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


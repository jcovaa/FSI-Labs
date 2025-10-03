# Introduction
CVE ID that was chosen: CVE-2024-47176
CUPS is a modular printing system for Unix-like computer operating systems which allows a computer to act as a print server. A computer running CUPS is a host that can accept print jobs from client computers, process them, and send them to the appropriate printer. Cups-browsed contains network printing functionality including, auto-discovering print services and shared printers. Cups-browsed binds to INADDR_ANY:631 , service that listens to all network interfaces, on port 631, causing it to trust any packet from any source, and can cause the Get-Printer-Attributes IPP request to an attacker controlled URL.

## Important concepts

- **PPD (PostScript Printer Description)** — a driver/description file for a printer. CUPS often downloads a PPD when a new network printer is added.
- **foomatic‑rip** — a print filter/driver helper that processes print jobs according to the PPD; historically can invoke shell/filters and thus is dangerous if fed unsanitized input.


# Identification
CUPS is a modular printing system for Unix-like computer operating systems which allows a computer to act as a print server.

Improper input validation vulnerability in CUPS, specific to cups-browsed, on the port 631, accepting unauthorized packets.

Impacts CUPS print servers in Linux distributions, ChromeOS, Solaris - all with crups-browsed enabled.

Affects cups-browsed versions up to 2.0.1, which listens on UDP port 631 for network printer discovery.

# Cataloging
Discovered by evilsocket (Simone Margaritelli) and publicized on 26 September 2024 [1].

 It was discovered while checking which services were listening on UDP ports and was found that cups-browsed was listening on UDP port 631 for all interfaces.


CSVV score ranging from 5.3 to 8.4, considered critical by some vendors with a probability of exploitation in the next 30 days of 92.87%.

This vulnerability is caused by improper input validation and the binding to an unrestricted IP Address.

[1]: https://www.evilsocket.net/2024/09/26/Attacking-UNIX-systems-via-CUPS-Part-I/

# Exploit

Unauthenticated IPP request to the CUPS server via UDP/631 triggers auto-configuration from attacker URL (attacker-supplied attributes).

Malicious printer metadata injects command via the FoomaticRIPCommandLine attribute, enabling command injection during printing.

Exploitation chain may require victim-initiated print job to trigger remote code execution (RCE) [2]. 

[2]: https://www.hackthebox.com/blog/cve-2024-47176-cups-vulnerability-explained

Public PoCs and a Metasploit module exist for automated exploitation (multi/misc/cups_ipp_remote_code_execution) [3].

[3]: https://www.rapid7.com/blog/post/2024/11/29/metasploit-weekly-wrapup-11-29-2024

# Attacks

Evilsocket abused cups-browsed (listening UDP 0.0.0.0:631 as root, default-open) to inject a malicious IPP URL, which led to attacker-controlled IPP responses that got written into PPD files and ultimately caused arbitrary command execution via foomatic-rip.

This chain results in unauthenticated, remote code execution (RCE) on systems that run the vulnerable CUPS stack.

Evilsocket scanned the public IPv4 space with the UDP discovery probe, logged responses, and compiled a dataset of affected Linux hosts — observing hundreds of thousands of exposed devices (peaks ~200–300K concurrent), which demonstrated the large, internet‑scale attack surface [4].

[4]: https://www.evilsocket.net/2024/09/26/Attacking-UNIX-systems-via-CUPS-Part-I/

# Fixes/Countermeasures

## Patch:

Update cups-browsed to version 2.1.0, which contains the fix. The removal of the legacy CUPS browsing support also removed the vulnerability. Previously, the legacy implementation was listening for UDP packets on port 631 and by default it accepted packets from any source. This obsolete protocol was replaced by the use of DNS-SD and is no longer necessary for compatibility with CUPS from version 1.6.0 [5] [6] [7].

### Note:

DNS-SD (Domain Name System Service Discovery) is a protocol that enables devices and applications to discover services (like printers, web servers, etc.) on a network using standard DNS queries. 

This protocol improves security and scalability because clients can restrict searches to trusted domains, and announcements are handled using standardized DNS, not by insecure broadcasting like legacy CUPS browsing [8].


[5]:https://github.com/OpenPrinting/cups-browsed/releases

[6]:https://github.com/OpenPrinting/cups-browsed/commit/1d1072a0de573b7850958df614e9ec5b73ea0e0d#diff-dd6c3fa833a005ae69e798fa4eee183e887d92a565b1d0540241c6b4101bee89

[7]:https://ubuntu.com/blog/cups-remote-code-execution-vulnerability-fix-available

[8]: https://datatracker.ietf.org/doc/html/rfc6763#autoid-28


## Immediate mitigation/workaround steps include:

Disable/remove cups-browsed service if not necessary [9]. 

Commands:

 `sudo systemctl stop cups-browsed`

 `sudo systemctl disable cups-browsed`

[9]:https://access.redhat.com/security/vulnerabilities/RHSB-2024-002

Blocking UDP port 631 traffic using firewall rules such as [10]: 

`sudo ufw deny 631/udp` 


[10]:https://linuxsecurity.com/news/security-vulnerabilities/critical-cups-vulnerability-exposes-linux-systems-to-remote-hijacking

## Post-correction verification can be performed by checking the status of cups-browsed with:
`sudo systemctl status cups-browsed` to confirm the service is disabled or running a patched version [11].


[11]: https://cert.europa.eu/publications/security-advisories/2024-103/


## References

1 - https://www.evilsocket.net/2024/09/26/Attacking-UNIX-systems-via-CUPS-Part-I/

2 - https://www.hackthebox.com/blog/cve-2024-47176-cups-vulnerability-explained

3 - https://www.rapid7.com/blog/post/2024/11/29/metasploit-weekly-wrapup-11-29-2024

4 - https://www.evilsocket.net/2024/09/26/Attacking-UNIX-systems-via-CUPS-Part-I/

5 - https://github.com/OpenPrinting/cups-browsed/releases

6 - https://github.com/OpenPrinting/cups-browsed/commit/1d1072a0de573b7850958df614e9ec5b73ea0e0d#diff-dd6c3fa833a005ae69e798fa4eee183e887d92a565b1d0540241c6b4101bee89

7 - https://ubuntu.com/blog/cups-remote-code-execution-vulnerability-fix-available

8 - https://datatracker.ietf.org/doc/html/rfc6763#autoid-28

9 - https://access.redhat.com/security/vulnerabilities/RHSB-2024-002

10 - https://linuxsecurity.com/news/security-vulnerabilities/critical-cups-vulnerability-exposes-linux-systems-to-remote-hijacking

11 - https://cert.europa.eu/publications/security-advisories/2024-103/
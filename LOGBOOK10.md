# Lab 10 Report

This lab objective is to understand how the length extension attack works exploring how the concepts of Message Authentucation Codes (MACs) is calculated using one-way hash using a key and message.
The lab explores how an attacker can intercept a client request, expand the message, and calculate a correct MAC without knowing the key.

## Solving the tasks

### Task 1: Send Request to List Files

**Objective:** Send a benign request to the serve to see how the server responds to the request.

The main goal of this task is to understand how the server processes requests and generates MACs for authentication. By sending a benign request, we can observe the server's response and the MAC it generates.

Preparation:

1. Start the containers and get a shell on the container.

```
docker-compose build # Build the container image
docker-compose up # Start the container

dockps
docksh
```

Now we have a shell on the container and can run commands.
Then we obtained the UIDs and the MACs in the `key.txt` file.

![UIDs and MACs](/docs/images/logbook10/list_uids.png)
_Figure 1: List of the UIDs and MACs on the key.txt file_

Procedure:

1. Calculate the MAC

To calculate the MAC we will be using the following command:

```
echo -n "123456:myname=JohnDoe&uid=1001&lstcmd=1" | sha256sum
```

We need to use a chosen UID, key and a name. We decided to use the following values:

- uid: 1003
- key: 793zye
- myname: JoaoCova

We can the command and this is the following output:

![MAC Calculation](/docs/images/logbook10/calculate_mac.png)
_Figure 2: MAC calculation and result_

2. Construct the URL

With the MAC calculated, we can now construct the URL to send the request to the server. The URL format is as follows:

```
http://www.seedlab-hashlen.com/?myname=JoaoCova&uid=1003&lstcmd=1&mac=f90b62104c24e5b5565ce2aa28a805ac93ce605defb15066ec6438f4739a3da7
```

3. Send the request

We opened a web browser and sent the request to the server using the constructed URL. The server responded with the list of files for the specified UID.
This is the page that we got:

![Server Response Success](/docs/images/logbook10/we_page_success.png)
_Figure 3: Server response showing success message and list of files_

We can see a success message and the list of files within the the directory.

4. Using an invalid MAC

To test the server's response to an invalid MAC, we modified the MAC value in the URL to an incorrect one and sent the request again.
We just changed one character in the MAC to make it invalid (last character from '7' to '8').

```
f90b62104c24e5b5565ce2aa28a805ac93ce605defb15066ec6438f4739a3da8
```

This is the page that we got:

![Server Response Failure](/docs/images/logbook10/web_page_error.png)
_Figure 4: Server response showing error message due to invalid MAC_

We can see an error message indicating that the MAC is invalid.

### Task 2: Create Padding

**Objective:** Compute the padding for the message used in Task 1 according to the SHA-256 specification.

According to the lab specification (Section 3.2), SHA-256 pads messages to a multiple of 64 bytes using the following structure:
1. One byte `0x80` (`\x80`);
2. Zero or more `0x00` bytes;
3. An 8-byte big-endian field encoding the original message length in **bits**.

We compute the padding for the message used in Task 1:
```
M = "793zye:myname=JoaoCova&uid=1003&lstcmd=1"
```

#### Computation

- Length of `M`: **40 bytes** (see image bellow) 
- Bit-length: `40 × 8 = 320 = 0x140`  
- Required padding length: `64 − 40 = 24 bytes`  
  - `0x80` → 1 byte  
  - Zeros → `24 − 1 − 8 = 15` bytes  
  - Length field → `0x0000000000000140` (big-endian)

![Message Length Verification](/docs/images/logbook10/message_length.png)
_Figure 6: Verification of the message length using the `wc -c` command, confirming 40 bytes_



We used the following Python script `padding.py` to automate and confirm the calculation. 

``` python
#!/usr/bin/env python3
import struct

# === CONFIGURE THESE ===
KEY = "793zye"       
NAME = "JoaoCova"     
UID = "1003"          

# =======================
message = f"{KEY}:myname={NAME}&uid={UID}&lstcmd=1"
msg_bytes = message.encode()
msg_len_bytes = len(msg_bytes)
msg_len_bits = msg_len_bytes * 8

print(f"Message: '{message}'")
print(f"Length: {msg_len_bytes} bytes ({msg_len_bits} bits = 0x{msg_len_bits:X})")

# --- Compute SHA-256 padding ---
pad = b'\x80'                                     # Step 1
zeros_needed = (55 - msg_len_bytes) % 64          # Step 2
pad += b'\x00' * zeros_needed
pad += struct.pack('>Q', msg_len_bits)            # Step 3

# Output formats
hex_raw = pad.hex()
url_encoded = ''.join(f'%{b:02X}' for b in pad)
escape_raw = ''.join(f'\\x{b:02x}' for b in pad) 

print(f"Padding (raw, {len(pad)} bytes): {hex_raw}")
print(f"Padding (\\xXX format): {escape_raw}")
print(f"Padding (URL-encoded): {url_encoded}")

# Validation
total = msg_len_bytes + len(pad)
print(f"Padded length: {total} bytes → {'OK (multiple of 64)' if total % 64 == 0 else ' ERROR'}")
```


#### Results

![Padding Calculation Script Output](/docs/images/logbook10/padding_output.png)
_Figure 5: Output of the padding.py script

| Format | Value |
|--------|-------|
| **Raw (hex)** | `800000000000000000000000000000000000000000000140` |
| **`\xXX` format** | `\x80\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x01\x40` |
| **URL-encoded** | `%80%00%00%00%00%00%00%00%00%00%00%00%00%00%00%00%00%00%00%00%00%00%01%40` |

**Validation**: `40 + 24 = 64 bytes` → exactly one SHA-256 block.


### Task 3: The Length Extension Attack

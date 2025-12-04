# Lab 9 Report

This lab objective is to understand the concepts of secret-key encryption, pointing to encryption algorithms, encryption modes, paddings, and initial vector(IV).

## Solving the tasks

### Task 1: Frequency Analysis

**Objective:** Find out the original text using frequency analysis.

The main goal of task 1 is to decrypt a given ciphertext encrypted using a monoalphabetic chipher by analyzing the frequency of characters. The original text is an English article.

Frequency analysis involves counting the occurrences of each letter in the ciphertext and comparing them to the known frequency distribution of letters in the English language. By mapping the most frequent letters in the ciphertext to the most frequent letters in English, we can make educated guesses about the substitutions used in the cipher.

**Procedure:**

1. **Establish a reference for English letter frequencies:**

To perform frequency analysis, we first need a baseline of how often letters appear in typical English text. Based on linguistic studies, the most frequent single letters (1-grams) are E, T, A, O, I, N. Common bigrams (2-grams) include TH, HE, IN, ER, AN, RE. Trigrams (3-grams) often seen are THE, AND, ING, HER, ERE, ENT. These serve as our reference for mapping ciphertext frequencies.

2. **Analyze the ciphertext's frequency distribution:**

We use a script (`freq.py`) to compute the frequency of 1-grams, 2-grams, and 3-grams in the ciphertext. This provides a ranked list of the most common elements, which we compare against the English reference.

Running `./freq.py` yields:

```
-------------------------------------
1-gram (top 20):
n: 488
y: 373
v: 348
x: 291
u: 280
q: 276
m: 264
h: 235
t: 183
i: 166
p: 156
a: 116
c: 104
z: 95
l: 90
g: 83
b: 83
r: 82
e: 76
d: 59
-------------------------------------
2-gram (top 20):
yt: 115
tn: 89
mu: 74
nh: 58
vh: 57
hn: 57
vu: 56
nq: 53
xu: 52
up: 46
xh: 45
yn: 44
np: 44
vy: 44
nu: 42
qy: 39
vq: 33
vi: 32
gn: 32
av: 31
-------------------------------------
3-gram (top 20):
ytn: 78
vup: 30
mur: 20
ynh: 18
xzy: 16
mxu: 14
gnq: 14
ytv: 13
nqy: 13
vii: 13
bxh: 13
lvq: 12
nuy: 12
vyn: 12
uvy: 11
lmu: 11
nvh: 11
cmu: 11
tmq: 10
vhp: 10
```

3. **Iterative mapping and refinement:**

The decryption process is iterative: we propose mappings based on frequency matches, apply them to the ciphertext, inspect the resulting text for recognizable English patterns, and adjust mappings accordingly. This trial-and-error approach leverages context clues like common words, prefixes, and suffixes to validate or refute hypotheses.

**First Iteration:**

Observing the top 1-grams (n, y, v) and the top 3-gram (ytn), we hypothesize that these correspond to the most frequent English letters and trigram. Specifically, since E, T, H are the top 1-grams and THE is the top trigram, we map y → t, t → h, n → e. This is a logical starting point because ytn's frequency suggests it might represent THE.

To test this, we apply the substitution using the `tr` command:

```sh
$ tr 'ytn' 'THE' < ciphertext.txt > out.txt
```

Examining the output:

```
THE xqavhq Tzhu  xu qzupvd lHmaH qEEcq vgxzT hmrHT vbTEh THmq ixur qThvurE
vlvhpq Thme THE gvrrEh bEEiq imsE v uxuvrEuvhmvu Txx

THE vlvhpq hvaE lvq gxxsEupEp gd THE pEcmqE xb HvhfEd lEmuqTEmu vT mTq xzTqET
vup THE veevhEuT mceixqmxu xb Hmq bmic axcevud vT THE Eup vup mT lvq qHveEp gd
THE EcEhrEuaE xb cETxx TmcEq ze givasrxlu eximTmaq vhcavupd vaTmfmqc vup
[...]
```

The output shows promising patterns: words like "THE" appear correctly, and sequences resemble English structure. This confirms our initial mappings are likely correct, so we retain y → t, t → h, n → e for further iterations.

**Second Iteration:**

Next, we look at the second most frequent 3-gram, vup (30 occurrences), and note that v, u, p are among the top 1-grams. Given that v, u, p haven't been mapped yet, and considering common English trigrams like AND, we propose v → a, u → n, p → d, making vup → and.

Additionally, the 2-gram mu (74 occurrences) is prominent. Since u is now mapped to n, m might correspond to i or o, as in common bigrams like IN or ON. We test both possibilities.

Applying these mappings:

```sh
tr 'ytnvupm' 'THEANDO' < ciphertext.txt > out.txt
tr 'ytnvupm' 'THEANDI' < ciphertext.txt > out.txt
```

By comparing the outputs, we evaluate which version produces more coherent text, refining our understanding of m's mapping.

For instance, the mapping m → o leads to words like `THOq` and `lOTH`, while the mapping m → i leads those words to `THIq` and `lITH`, respectively. It is more likely that m → i is the correct mapping. We can even naively assume that `THIq` represents `THIS` and `lITH` represents `WITH`.

**Following Iterations:**

To test our educated guess, we run:

```sh
tr 'ytnvupmql' 'THEANDISW' < ciphertext.txt > out.txt
```

The text structure is starting to become clearer. We notice that `x` occurs in many two-letter words. We can infer that `x` must map to a vowel. Based on our current mappings, we can test x → o.

```sh
tr 'ytnvupmqlx' 'THEANDISWO' < ciphertext.txt > out.txt
```

It looks good.

Looking at the word `iOTS`, we can try the mapping i → l for it to represent the word `LOTS`.

```sh
tr 'ytnvupmqlxi' 'THEANDISWOL' < ciphertext.txt > out.txt
```

Looking at words `AWAhDS` and `WINNEh`, we try the mapping h → R to create words `AWARDS` and `WINNER`.

```sh
tr 'ytnvupmqlxih' 'THEANDISWOLR' < ciphertext.txt > out.txt
```

Looking at the word `WOzLD`, we naively map z → u to create the word `WOULD`.

```sh
tr 'ytnvupmqlxihz' 'THEANDISWOLRU' < ciphertext.txt > out.txt
```

Mapping `eATTERNS` to `PATTERNS`, we test e → p.

```sh
tr 'ytnvupmqlxihze' 'THEANDISWOLRUP' < ciphertext.txt > out.txt
```

`ArAINST` → `AGAINST` implies r → g.

```sh
tr 'ytnvupmqlxihzer' 'THEANDISWOLRUPG' < ciphertext.txt > out.txt
```

`DIREaTOR` → `DIRECTOR` implies a → c.

```sh
tr 'ytnvupmqlxihzera' 'THEANDISWOLRUPGC' < ciphertext.txt > out.txt
```

`REfEALED` → `REVEALED` implies f → v.

```sh
tr 'ytnvupmqlxihzeraf' 'THEANDISWOLRUPGCV' < ciphertext.txt > out.txt
```

`gETWEEN` → `BETWEEN` implies g → b.

```sh
tr 'ytnvupmqlxihzerafg' 'THEANDISWOLRUPGCVB' < ciphertext.txt > out.txt
```

`gILLgOARDS` highly implies that g → b.

```sh
tr 'ytnvupmqlxihzerafg' 'THEANDISWOLRUPGCVB' < ciphertext.txt > out.txt
```

`bAVORITE` implies b → f.

```sh
tr 'ytnvupmqlxihzerafgb' 'THEANDISWOLRUPGCVBF' < ciphertext.txt > out.txt
```

`CATEGORd` implies d → y.

```sh
tr 'ytnvupmqlxihzerafgbd' 'THEANDISWOLRUPGCVBFY' < ciphertext.txt > out.txt
```

`NOcINEE` implies c → m.

```sh
tr 'ytnvupmqlxihzerafgbdc' 'THEANDISWOLRUPGCVBFYM' < ciphertext.txt > out.txt
```

`oUST` and `oUBILANT` highly imply that o → j.

```sh
tr 'ytnvupmqlxihzerafgbdco' 'THEANDISWOLRUPGCVBFYMJ' < ciphertext.txt > out.txt
```

`EkTRA` implies that k → x.

```sh
tr 'ytnvupmqlxihzerafgbdcok' 'THEANDISWOLRUPGCVBFYMJX' < ciphertext.txt > out.txt
```

It is now beginning to become difficult to spot lowercase letters in the text.

```sh
$ echo {a..z} | tr -d "ytnvupmqlxihzerafgbdcok" | sed 's/ //g'
jsw
$ echo {A..Z} | tr -d "THEANDISWOLRUPGCVBFYMJX" | sed 's/ //g'
KQZ
```

Since the only lowercase letters that remain, corresponding to the uppercase letters `Q`, `K`, `Z`, are `j`, `s`, `w`, and based on these two words `EjUALLY` and `LIsELY`, we can conclude that j → q, s → k, and by lack of other candidates, w → z.

```sh
$ tr 'ytnvupmqlxihzerafgbdcokjsw' 'THEANDISWOLRUPGCVBFYMJXQKZ' < ciphertext.txt > out.txt
```

```sh
$ cat ./out.txt
[...]
BUT ALL OF THOSE FILMS HAVE HISTORICAL OSCARVOTING PATTERNS AGAINST THEM THE
SHAPE OF WATER HAS  NOMINATIONS MORE THAN ANY OTHER FILM AND WAS ALSO
NAMED THE YEARS BEST BY THE PRODUCERS AND DIRECTORS GUILDS YET IT WAS NOT
NOMINATED FOR A SCREEN ACTORS GUILD AWARD FOR BEST ENSEMBLE AND NO FILM HAS
WON BEST PICTURE WITHOUT PREVIOUSLY LANDING AT LEAST THE ACTORS NOMINATION
SINCE BRAVEHEART IN  THIS YEAR THE BEST ENSEMBLE SAG ENDED UP GOING TO
THREE BILLBOARDS WHICH IS SIGNIFICANT BECAUSE ACTORS MAKE UP THE ACADEMYS
LARGEST BRANCH THAT FILM WHILE DIVISIVE ALSO WON THE BEST DRAMA GOLDEN GLOBE
AND THE BAFTA BUT ITS FILMMAKER MARTIN MCDONAGH WAS NOT NOMINATED FOR BEST
DIRECTOR AND APART FROM ARGO MOVIES THAT LAND BEST PICTURE WITHOUT ALSO
EARNING BEST DIRECTOR NOMINATIONS ARE FEW AND FAR BETWEEN
```

This final substitution reveals the original plaintext, demonstrating the effectiveness of frequency analysis in breaking monoalphabetic ciphers.

**Final Mapping Table:**

| Ciphertext | Plaintext |
| ---------- | --------- |
| a          | C         |
| b          | F         |
| c          | M         |
| d          | Y         |
| e          | P         |
| f          | V         |
| g          | B         |
| h          | R         |
| i          | L         |
| j          | Q         |
| k          | X         |
| l          | W         |
| m          | I         |
| n          | E         |
| o          | J         |
| p          | D         |
| q          | S         |
| r          | G         |
| s          | K         |
| t          | H         |
| u          | N         |
| v          | A         |
| w          | Z         |
| x          | O         |
| y          | T         |
| z          | U         |

### Task 2: AES Encryption Modes

**Objective:** Generate a plaintext file and encrypt it using AES-128 in ECB, CBC, and CTR modes with OpenSSL, analyzing required flags and mode differences.

**Procedure:**

1. **Generate plaintext.txt:**

Create a file with at least 1000 bytes using a Python script.

```python
#!/usr/bin/env python3
text = "This is a secret message for cryptography lab. " * 100
with open("plaintext.txt", "w") as f:
    f.write(text[:1024])  # Exactly 1024 characters
```

Run and verify:

```sh
$ python3 generate_plaintext.py
$ wc -c plaintext.txt
1024 plaintext.txt
$ head -c 100 plaintext.txt
This is a secret message for cryptography lab. This is a secret message for cryptography lab. This is a sec
```

2. **Encryption:**

Use key: `00112233445566778899aabbccddeeff` and IV: `0102030405060708090a0b0c0d0e0f10` where required.

**AES-128-ECB:**

![ECB encription](docs/images/logbook9/enc_ecb.jpg)
_Figure 1: AES-128-ECB encrypted file_

- **Description:** Simplest AES mode; encrypts each 128-bit block independently with the same key.
- Flags: `-aes-128-ecb -e -in plaintext.txt -out cipher_ecb.bin -K <key>`
- Command:
  ```sh
  openssl enc -aes-128-ecb -e -in plaintext.txt -out cipher_ecb.bin \
    -K 00112233445566778899aabbccddeeff
  ```
- Difference: No IV; identical blocks produce identical ciphertext, insecure for patterns.

**AES-128-CBC:**

![CBC encription](docs/images/logbook9/enc_cbc.jpg)
_Figure 2: AES-128-CBC encrypted file_

- **Description:** AES mode with chaining; XORs each plaintext block with the previous ciphertext block (or IV) before encryption.
- Flags: `-aes-128-cbc -e -in plaintext.txt -out cipher_cbc.bin -K <key> -iv <IV>`
- Command:
  ```sh
  openssl enc -aes-128-cbc -e -in plaintext.txt -out cipher_cbc.bin \
    -K 00112233445566778899aabbccddeeff \
    -iv 0102030405060708090a0b0c0d0e0f10
  ```
- Difference: Uses IV and chaining; hides patterns but sequential; IV reuse weakens security.

**AES-128-CTR:**

![CTR encription](docs/images/logbook9/enc_ctr.jpg)
_Figure 3: AES-128-CTR encrypted file_

- **Description:** AES mode as stream cipher; generates keystream from counter (starting from IV) and XORs with plaintext. Encryption and decryption are identical due to XOR's reversibility.
- Flags: `-aes-128-ctr -e -in plaintext.txt -out cipher_ctr.bin -K <key> -iv <IV>`
- Command:
  ```sh
  openssl enc -aes-128-ctr -e -in plaintext.txt -out cipher_ctr.bin \
    -K 00112233445566778899aabbccddeeff \
    -iv 0102030405060708090a0b0c0d0e0f10
  ```
- Difference: No padding; parallelizable; IV reuse catastrophic.

3. **Decryption:**

![Decription](docs/images/logbook9/dec_all.jpg)
_Figure 4: Decrypting files from all modes_

All decrypted outputs match `plaintext.txt`.

**AES-128-ECB:**

- Flags: `-aes-128-ecb -d -in cipher_ecb.bin -out plain_ecb.txt -K <key>`
- Command:
  ```sh
  openssl enc -aes-128-ecb -d -in cipher_ecb.bin -out plain_ecb.txt \
    -K 00112233445566778899aabbccddeeff
  ```

**AES-128-CBC:**

- Flags: `-aes-128-cbc -d -in cipher_cbc.bin -out plain_cbc.txt -K <key> -iv <IV>`
- Command:
  ```sh
  openssl enc -aes-128-cbc -d -in cipher_cbc.bin -out plain_cbc.txt \
    -K 00112233445566778899aabbccddeeff \
    -iv 0102030405060708090a0b0c0d0e0f10
  ```

**AES-128-CTR:**

- Flags: `-aes-128-ctr -d -in cipher_ctr.bin -out plain_ctr.txt -K <key> -iv <IV>`
- Command:
  ```sh
  openssl enc -aes-128-ctr -d -in cipher_ctr.bin -out plain_ctr.txt \
    -K 00112233445566778899aabbccddeeff \
    -iv 0102030405060708090a0b0c0d0e0f10
  ```

**Main Difference Between CTR and Others:**

CTR is a stream cipher (no blocks, no padding, parallelizable, processes byte-by-byte with a keystream), while ECB and CBC are block ciphers (16-byte blocks, sequential in CBC, require padding). CTR encryption/decryption are identical (since XOR is reversible); IV reuse is catastrophic in CTR (repeats keystream, allowing plaintext recovery or key leakage), worse than in CBC (weakens but doesn't immediately break security).

**Key Concepts:**

- **Key**: Secret 128-bit value for AES transformation (e.g., `00112233445566778899aabbccddeeff`);
- **IV** (Initialization Vector): Non-secret 128-bit value for uniqueness (e.g., `0102030405060708090a0b0c0d0e0f10`);
- **AES (Advanced Encryption Standard)**: A symmetric block cipher standard that encrypts data in 128-bit blocks using keys of 128, 192, or 256 bits;
- **Padding**: Technique in block ciphers (ECB/CBC) to fill incomplete 16-byte blocks. Not needed in stream ciphers like CTR;
- **Keystream**: Pseudo-random byte sequence in stream ciphers (CTR) generated from key and IV, XORed with plaintext for encryption/decryption. Reuse (via IV) allows attackers to XOR ciphertexts and recover plaintexts or key.

### Task 5: Error Propagation – Corrupted Cipher Text

**Objective:** Analyze error propagation in AES modes (ECB, CBC, CTR) by corrupting one byte of ciphertext and observing decryption effects.

`Question:` How much informtion can you recover by decrypting the cor-
rupted file, if the encryption mode is ECB, CBC, and CTR respectively?

**ECB:** corruption of one byte of a ciphertext block makes that entire 16-byte plaintext block essentially unrecoverable. All other blocks decrypt correctly. Recoverable: everything except the 16-byte block containing the corrupted byte.
**CBC:** the plaintext block whose ciphertext was modified is completely corrupted (16 bytes). Additionally, the next plaintext block will have its first byte flipped (one byte corrupted). All subsequent blocks decrypt normally. Recoverable: everything except one full 16-byte block and one corrupted byte in the following block.
**CTR:** corruption of one ciphertext byte affects only the same byte in plaintext. Recoverable: everything except that single corrupted byte.

**Step-by-Step Reasoning Behind Error Propagation:**

Understanding error propagation requires analyzing how each AES encryption mode processes data and how block dependencies affect decryption when corruption occurs.

**1. Understanding AES Block Structure:**

AES operates on 128-bit (16-byte) blocks. When we corrupt byte 150 of the ciphertext:
- Byte 150 falls within block number ⌊150/16⌋ = 9 (the 10th block, counting from 0)
- Specifically, it's at position 150 mod 16 = 6 within that block
- Block 9 spans bytes 144-159 in the file

**2. ECB Mode Error Propagation Logic:**

In ECB mode, each plaintext block is encrypted independently:
```
Ciphertext Block = AES_Encrypt(Plaintext Block, Key)
Plaintext Block = AES_Decrypt(Ciphertext Block, Key)
```

When we corrupt byte 150 (position 6 in block 9):
- The entire ciphertext block 9 becomes invalid
- During decryption, AES_Decrypt receives corrupted input
- The AES decryption function produces completely scrambled output for block 9
- **However**, blocks 0-8 and blocks 10+ remain unaffected because ECB has no inter-block dependencies
- **Result:** Only 16 bytes (block 9) are corrupted; all other 1008 bytes are recovered perfectly

This demonstrates ECB's advantage: errors don't spread beyond the affected block. But this isolation also reveals ECB's security weakness, identical plaintext blocks produce identical ciphertext blocks, enabling pattern analysis attacks.

**3. CBC Mode Error Propagation Logic:**

CBC mode introduces chaining, where each plaintext block is XORed with the previous ciphertext block before encryption:
```
Ciphertext[i] = AES_Encrypt(Plaintext[i] ⊕ Ciphertext[i-1], Key)
Plaintext[i] = AES_Decrypt(Ciphertext[i], Key) ⊕ Ciphertext[i-1]
```
⊕ denotes bitwise XOR.

When byte 150 (position 6 in block 9) is corrupted:

**Effect on Block 9:**
- AES_Decrypt(Corrupted_Block_9, Key) produces scrambled data
- This scrambled data is then XORed with Ciphertext[8] (which is correct)
- **Result:** All 16 bytes of Plaintext block 9 are completely corrupted

**Effect on Block 10:**
- Ciphertext[9] (the corrupted block) is used in the XOR operation for decrypting block 10
- AES_Decrypt(Ciphertext[10], Key) is correct (block 10's ciphertext was not corrupted)
- But the final XOR uses corrupted Ciphertext[9]
- At byte position 6 (where corruption occurred): the XOR flips that specific bit
- **Result:** Only 1 byte in block 10 is corrupted, specifically, the byte at the same position as the original corruption

**Effect on Blocks 11+:**
- These blocks only depend on Ciphertext[10], Ciphertext[11], etc., which are all correct
- They decrypt normally
- **Result:** All subsequent blocks (960 bytes) are perfectly recovered

**Total CBC damage:** 16 bytes (block 9) + 1 byte (block 10) = 17 bytes corrupted; 1007 bytes recovered.

This limited error propagation is both a feature and a vulnerability. It provides some error resilience but also means an attacker can flip specific bits in known plaintext locations.

**4. CTR Mode Error Propagation Logic:**

CTR mode operates as a stream cipher by generating a keystream that's XORed with the plaintext:
```
Keystream[i] = AES_Encrypt(Counter[i], Key)
Ciphertext[i] = Plaintext[i] ⊕ Keystream[i]
Plaintext[i] = Ciphertext[i] ⊕ Keystream[i]
```

The critical insight: decryption regenerates the same keystream independently from the ciphertext itself. The keystream only depends on the key and counter values, not on ciphertext contents.

When byte 150 is corrupted:
- The decryption process generates Keystream[150] correctly (based on Counter[150] and Key)
- At position 150: Plaintext[150] = Corrupted_Ciphertext[150] ⊕ Keystream[150]
- Since Corrupted_Ciphertext[150] ≠ Original_Ciphertext[150], the result is wrong by exactly the XOR difference
- **For all other positions (0-149, 151-1023):** The keystream and ciphertext are both correct, so decryption succeeds perfectly

**Result:** Only 1 byte corrupted; 1023 bytes recovered perfectly.

This demonstrates CTR's remarkable error isolation, each byte is truly independent. However, this property also makes CTR extremely vulnerable to known-plaintext attacks: if an attacker knows Plaintext[150] and Ciphertext[150], they can recover Keystream[150] = Plaintext[150] ⊕ Ciphertext[150].

**5. Summary of Error Propagation Mechanisms:**

| Mode | Blocks Affected | Bytes Lost | Mechanism |
|------|----------------|------------|-----------|
| ECB  | 1 block (affected) | 16 bytes | No chaining; error isolated to decryption failure of corrupted block |
| CBC  | 2 blocks (current + next) | 17 bytes | Chaining causes full block corruption plus single-byte error in next block via XOR |
| CTR  | Same byte only | 1 byte | XOR-based stream cipher; keystream generated independently of ciphertext |

**6. Security Implications:**

- **ECB's isolation** prevents error propagation but also enables pattern-based cryptanalysis, never use ECB for real data
- **CBC's limited propagation** provides some error detection capability but allows bit-flipping attacks on known plaintext
- **CTR's minimal propagation** offers excellent parallelization and no padding, but makes it critically vulnerable to IV reuse (which would allow XORing two ciphertexts to reveal plaintext relationships)

Procedure:

1. Use the already created text file with 1024 bytes.

```
$ wc -c plaintext.txt
   1024 plaintext.txt
```

2. Using the same files encrypted files from Task 2.

`cipher_ecb.bin`, `cipher_cbc.bin`, `cipher_ctr.bin`

3. Corrupt one byte in each ciphertext file using bless hex editor.

We have to corrupt the `50 * G` byte (where G = group number), so the the byte to be corrupted is the `150` byte (50 \* 3 = 150).

3.1 Corrupt `cipher_ecb.bin` (AES-128-ECB):

![ECB corrupted](/docs/images/logbook9/corrupt_ecb.png)
_Figure 5: Corrupt byte 150 in cipher text with ECB mode_

The value to corrupt is on line 00000090, column 6. We changed `6D` to `6C`.

3.2 Corrupt `cipher_cbc.bin` (AES-128-CBC):

![CBC corrupted](/docs/images/logbook9/corrupt_cbc.png)
_Figure 6: Corrupt byte 150 in cipher text with CBC mode_

The value to corrupt is on line 00000090, column 6. We changed `99` to `98`.

3.3 Corrupt `cipher_ctr.bin` (AES-128-CTR):

![CTR corrupted](/docs/images/logbook9/corrupt_ctr.png)
_Figure 7: Corrupt byte 150 in cipher text with CTR mode_

The value to corrupt is on line 00000090, column 6. We changed `D3` to `D2`.

4. Decrypt the corrupted files.

4.1 Decrypt corrupted `cipher_ecb.bin`:

```
$ openssl enc -aes-128-ecb -d -in corrupt_ecb.bin -out decrypt_ecb.txt \
  -K 00112233445566778899aabbccddeeff
```

4.2 Decrypt corrupted `cipher_cbc.bin`:

```
$ openssl enc -aes-128-cbc -d -in corrupt_cbc.bin -
  out decrypt_cbc.txt \
  -K 00112233445566778899aabbccddeeff \
  -iv 0102030405060708090a0b0c0d0e0f10
```

4.3 Decrypt corrupted `cipher_ctr.bin`:

```
$ openssl enc -aes-128-ctr -d -in corrupt_ctr.bin -
  out decrypt_ctr.txt \
  -K 00112233445566778899aabbccddeeff \
  -iv 0102030405060708090a0b0c0d0
```

5. Check the decrypted files.

5.1 Check `decrypt_ecb.txt`:

![ECB decrypted](/docs/images/logbook9/plain_corrupt_ecb.png)
_Figure 8: Decrypted ECB file with corrupted content_

As expected, only the 16-byte block containing the corrupted byte is fully corrupted. The rest of the plaintext is intact.

As we can see in the image above, the text `s is a secret me` changed to `ThiÚ*ý(âtq¶whâ÷Ù`.

5.2 Check `decrypt_cbc.txt`:

![CBC decrypted](/docs/images/logbook9/plain_corrupt_cbc.png)
_Figure 9: Decrypted CBC file with corrupted content_

As expected, the 16-byte block containing the corrupted byte is fully corrupted. The rest of the plaintext is intact.

As we can see in the image above, the text `s is a secret me` changed to `ŒÚŸùàÖ~gÍÞà`.

5.3 Check `decrypt_ctr.txt`:

![CTR decrypted](/docs/images/logbook9/plain_corrupt_ctr.png)
_Figure 10: ecryptted CTR file with corrupted content_

As expected, only the single byte corresponding to the corrupted ciphertext byte is corrupted. The rest of the plaintext is intact.

As we can see in the image above, the text ` ` (space) changed to `!`.

**Conclusion:** This task validated the theoretical error propagation characteristics of different AES encryption modes when a single byte of ciphertext is corrupted:

- **ECB mode**: Corrupting one byte destroyed the entire 16-byte block containing it (bytes 144-159), while all other blocks remained intact. This confirms ECB's localized error propagation due to independent block encryption.

- **CBC mode**: The corruption destroyed its entire 16-byte block and flipped one corresponding byte in the next block (17 bytes total lost) due to CBC's chaining mechanism. All subsequent blocks decrypted correctly, demonstrating limited error propagation.

- **CTR mode**: Only the single corrupted byte was affected (space changed to `!`), with all other bytes decrypting perfectly. This confirms CTR's minimal error propagation as a stream cipher.

## Challenge

**Objective:** Decrypt a given ciphertext encrypted using the Vigenère cipher with a unknown key.

**Approach**

We developed a Python script to decrypt the given ciphertext using a provided key for the Vigenère cipher.

`chalenge.py`
```py
import string

ALFABETO = string.ascii_uppercase + string.digits
TAM = len(ALFABETO)

def vigenere_decrypt(ciphertext, key):
    resultado = []
    key = key.upper()
    key_index = 0

    for c in ciphertext:
        if c in ALFABETO:
            c_idx = ALFABETO.index(c)
            k_idx = ALFABETO.index(key[key_index % len(key)])

            p_idx = (c_idx - k_idx) % TAM
            resultado.append(ALFABETO[p_idx])

            key_index += 1
        else:
            resultado.append(c)

    return "".join(resultado)

ciphertext = "N516MHZIFBN5OEDSVKGIY9WD7T4MD9YBP6MJDWDPY0WFOF2MAOXBWDGNX6GPH62D8K3Q4FFA4AOHZIF8T7MFTTCZVMIW66TTCLK9JBP2O1W09JZ3LF90WZ39FXZ2DIBW5DJ9QK9Z7IF8YSS6OMWXGRJ9J27P01KON4MLCJ"
key = input("Digite a chave: ").upper()

plaintext = vigenere_decrypt(ciphertext, key)

print("\n=== TEXTO DECIFRADO ===")
print(plaintext)
```

Brute-forcing a key of length 5 with an alphabet of 36 characters (A-Z and 0-9) would require checking up to 36^5 = 60,466,176 possible combinations, which is computationally expensive and impractical.

**Attempted Keys**

Since the challenge hinted that the key was related to 'Fundamentos de Segurança Informática' (FSI), we tried several clever keys derived from the course name and related terms:

- **FUNDA**: Derived from 'fundamentos' in 'fundamentos de segurança informática'
- **SEGUR**: Derived from 'segurança' in 'fundamentos de segurança informática'
- **INFOR**: Derived from 'informática' in 'fundamentos de segurança informática'
- **FSINF**: Combination of FSI and INF
- **FSIGG**: Combination of FSI and GG (a playful variation)
- **JMMSR**: Initials of the course instructor

Finally, we discovered the correct key:

- **FSI25**: Combination of FSI and the current year

![Uprising Muse lyrics](/docs/images/logbook9/uprising_muse.png)

_Figure 11: Uprising Muse lyrics that answer the challenge question_

As we can see the lyrics of the song "Uprising" by Muse contain the answer for the question: `O que deve acontecer aos gatos gordos?`. The answer is the continuation of the lyrics. The decrypted text ends with `RISE UP AND TAKE THE POWER BACK IT’S TIME`, which in the song continues by saying that `the fat cats had a heart attack You know that their time's coming to an end We have to unify and watch our flag ascend`.

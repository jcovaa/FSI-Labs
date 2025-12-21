# Lab 11 Report

This lab objective is to understand how PKI works, how PKI is used to protect the Web, and how Man-in-the-Middle attacks can be defeated by PKI. Moreover, we will understand the root of trust in the public-key infrastructure, and what problems will arise if the root of trust is broken.

## Solving the tasks

### Task 1: Becoming a Certificate Authority (CA)

**Objective:** Make a root CA (self-signed) and generate a certificate for this CA that can be issue certificates to other entities.

The main goal of task 1 is to create digital certificates, that are not needed to be signed by a trusted third party (commercial CA), for example, VeriSign. To achieve this, we will create our own root CA that will be used to sign other certificates. Root CA's are usually pre-loaded into most operating systems, web browsers, and other software that rely on PKI. Root CA certificates are unconditionally trusted.

**Procedure:**

1. The configuration file `openssl.conf`

1.1 Copied the `/usr/lib/ssl/openssl.cnf` file to the working directory `~/.../Crypto_PKI` and renamed it to `myCA_openssl.cnf` using the following command:

```sh
cp /usr/lib/ssl/openssl.cnf myCA_openssl.cnf
```

1.2 Edited the file to change the default values for the root CA. The `CA_default` section is like this:

![CA_default with changes](/docs/images/logbook11/CA_default_changed.png)
_Figure 1: CA_default with unique_subject uncommented_

2. Creating the directories and files for the CA

Created the `demoCA` directory specified in the in `dir` inside the `CA_default` section of the configuration file. Inside that directory, created index.txt file and serial file with the initial value of 1000 using the following commands:

```sh
mkdir -p demoCA/certs demoCA/crl demoCA/newcerts
touch demoCA/index.txt
echo 1000 > demoCA/serial
```

3. Certificate Authority (CA)

Generate a self-signed certificate for our CA. We ran this command to gemerate the certificate:

```sh
openssl req -x509 -newkey rsa:4096 -sha256 -days 3650 \
-keyout ca.key -out ca.crt \
-subj "/CN=www.modelCA.com/O=Model CA LTD./C=US" \
-passout pass:dees
```

3. Inspect the CA certificate and key.

We can inspect the content of the X509 certificate and the RSA key by opening the file or running the following command:

```sh
openssl x509 -in ca.crt -text -noout
openssl rsa -in ca.key -text -noout
```

![CA certificate](/docs/images/logbook11/ca_crt_file.png)
_Figure 2: CA certificate partial content_

![CA key](/docs/images/logbook11/ca_key.png)
_Figure 3: CA key partial content_

4. Answering the questions

4.1 What part of the certificate indicates this is a CA's certificate?

We can look for the `X509v3 extensions` section and see if the value of `CA:TRUE` is present. Used the `grep` command to find this value. The following image shows this part of the certificate:

![CA:TRUE value](/docs/images/logbook11/ca_certificate_confirmation.png)
_Figure 4: CA:TRUE value in the certificate_

4.2 What part of the certificate indicates this is a self-signed certificate?

We can look for the `Issuer` and `Subject` fields in the certificate. If both fields have the same value, then it is a self-signed certificate. The following image shows this part of the certificate:

![Issuer and Subject fields](/docs/images/logbook11/certificate_issuer_subject.png)
_Figure 5: Issuer and Subject fields in the certificate_

As we can see in the image above, both fields have the same value, indicating that this is a self-signed certificate.

```sh
Issuer: CN = www.modelCA.com, O = Model CA LTD., C = US
Subject: CN = www.modelCA.com, O = Model CA LTD., C = US
```

4.3 In the RSA algorithm, we have a public exponent e, a private exponent d, a modulus n, and two secret numbers p and q, such that n = pq. Please identify the values for these elements in your certificate and key files.

The RSA public key is embedded in the certificate. The modulus (n) is listed under the `Modulus` field, and the public exponent (e) is shown as a decimal number.

```sh
Modulus:
         00:d4:f0:3a:05:cd:f9:99:98:8c:fb:5c:be:24:f7:
         51:ca:06:bc:22:a6:f8:a9:a2:d3:d1:d9:a6:65:2e:
         bb:b2:bf:db:d4:4e:d8:57:65:9e:83:cb:c3:fa:4c:

[...]

Exponent: 65537 (0x10001)
```

The RSA private key contains the private exponent (d) and the two secret prime numbers p and q, labeled as `prime1` and `prime2`. These values are confidential and are only present in the private key file. The n = p \* q relationship can be verified by multiplying the two prime numbers.

```sh
privateExponent:
   29:29:cb:3d:a6:04:b3:41:7f:37:74:45:39:a6:29:
   c4:71:2a:db:54:05:cb:dd:33:2f:64:f0:ba:ac:9f:
   12:3d:ee:84:0b:3d:dd:1f:42:d6:5d:84:a4:15:25:

[...]

prime1:
   00:f0:dd:c2:7e:62:e7:c0:c9:a4:3b:c0:d4:0c:07:
   09:60:ad:ef:da:50:2e:e3:80:5e:b4:27:2e:31:56:
   c4:b6:83:b2:d3:89:ee:87:6c:fa:56:d3:e5:fb:03:

[...]

prime2:
   00:e2:51:42:0f:6e:0a:09:7e:ca:75:ba:0d:fe:69:
   b7:20:31:c0:46:2a:71:b6:bd:7f:1a:a5:ad:e8:0f:
   73:1c:48:29:96:8b:e2:73:7c:51:91:fd:d2:4d:58:
```

### Task 2: Generating a Certificate Request for Your Web Server

**Objective:** Generate a Certificate Signing Request (CSR) for our web server.

The main goal of task 2 is to create a CSR that will be sent to the CA for signing. The CSR contains the server's public key and identity information and will be submitted to the CA for signing.

**Procedure:**

1. Generate server key and CSR

The command to generate the CSR is quite similar to the one used in creating the sel-signed certificate for the CA. The only difference is the -x509 option. Without it, the command generates a request. The following command generates a CSR for www.cova2025.com.

```sh
openssl req -newkey rsa:2048 -sha256 \
            -keyout server.key -out server.csr \
            -subj "/CN=www.cova2025.com/O=Cova2025 Inc./C=US" \
            -passout pass:dees
```

We can use the following command to look at the decoded content of the CSR file `server.csr`:

```sh
openssl req -in server.csr -text -noout
```

![CSR content](/docs/images/logbook11/server_csr_content.png)
_Figure 6: CSR content partial view_

We can use the following command to look at the decoded content of the server key file `server.key`:

```sh
openssl rsa -in server.key -text -noout
```

![Server key content](/docs/images/logbook11/server_key_content.png)
_Figure 7: Server key content partial view_

2. Add Subject Alternative Names (SANs)

To add SANs to the CSR, we need to create a configuration file that specifies the SANs. Using the following command, we generate the CSR with SANs:

```sh
openssl req -newkey rsa:2048 -sha256 \
            -keyout server.key -out server.csr \
            -subj "/CN=www.yoursite.com/O=Your Company/C=US" \
            -addext "subjectAltName=DNS:www.cova2025.com,DNS:www.cova2025A.com,DNS:www.cova2025B.com" \
            -passout pass:dees
```

We can now verify the content of the two files again using the same commands as before. The SANs should be visible in the CSR content.

![CSR with SANs content](/docs/images/logbook11/san_csr_content.png)
_Figure 8: CSR with SANs content partial view_

![Server key content with SAN](/docs/images/logbook11/san_key_content.png)
_Figure 9: Server key content partial view_

### Task 3: Generating a Certificate for your server

**Objective:** Sign the server's CSR with our CA.

The main goal of task 3 is to sign the server's CSR using our CA to produce a valid X509 certificate for the server.

**Procedure:**

1. Enable extension copying

To enable extension copying, we need to uncomment the `copy_extensions = copy` line in the `myCA_openssl.cnf` configuration file. This allows the extensions from the CSR to be copied to the signed certificate.

2. Sign the server certificate

The CSR file needs to have the CA's signature to form a cerificate.
To sign the server's CSR with our CA, we use the following command:

```sh
openssl ca -config myCA_openssl.cnf -policy policy_anything \
           -md sha256 -days 3650 \
           -in server.csr -out server.crt -batch \
           -cert ca.crt -keyfile ca.key
```

3. Verify certificate content

We can verify the content of the signed server certificate using the following command:

```sh
openssl x509 -in server.crt -text -noout
```

![Signed server certificate content](/docs/images/logbook11/signed_certificate.png)
_Figure 10: Signed server certificate content partial view_

### Task 4: Deploying Certificate in an Apache-Based HTTPS Website

**Objective:** Configure Apache to serve our site over HTTPS using the issued server certificate and private key.

The main goal of Task 4 is to configure the Apache web server to use the signed server certificate and private key to serve content over HTTPS. We also explore how browsers validate these certificates and how to establish trust by importing our Root CA .

**Step 1: Copy certificate and key into the container**

To make the certificate (`server.crt`) and private key (`server.key`) accessible to the container, we first place them in the shared volume folder on the host machine. Inside the container, this folder is mounted as `/volumes`. We then copy these files to the Apache `/certs` directory to keep them organized alongside the original bank32 files .

* **Host Command (in `Crypto_PKI`):**
```bash
cp server.crt server.key Labsetup/volumes/
cp ca.crt Labsetup/volumes/

```

* **Container Command (get shell first via `docksh <id>`):**
```bash
cp /volumes/server.crt /certs/
cp /volumes/server.key /certs/

```

**Step 2: Configure Apache VirtualHost**

We access the container shell and modify the Apache configuration file located at `/etc/apache2/sites-available/bank32_apache_ssl.conf`. We change the `ServerName` to `www.cova2025.com` and update the `SSLCertificateFile` and `SSLCertificateKeyFile` directives to point to our new files .

* **Container Command:**
```bash
nano /etc/apache2/sites-available/bank32_apache_ssl.conf

```

* **Edit the file:** Locate the `<VirtualHost *:443>` block and modify it as follows:
```apache
<VirtualHost *:443>
    DocumentRoot /var/www/bank32
    ServerName www.cova2025.com
    ServerAlias www.cova2025A.com
    ServerAlias www.cova2025B.com
    DirectoryIndex index.html
    SSLEngine On
    SSLCertificateFile /certs/server.crt
    SSLCertificateKeyFile /certs/server.key
</VirtualHost>

```

**Step 3: Start Apache and Setup DNS**

We start the Apache service. Since the private key is encrypted, we must enter the passphrase `dees` to unlock it . We also map the hostname to the container's IP on the host machine .

* **Container Command:**
```bash
service apache2 start
# Enter password: dees

```

* **Host Command (Open new terminal):**
```bash
sudo vim /etc/hosts
# Add this line:
# 10.9.0.80   www.cova2025.com

```

**Step 4: Browsing the Website**

When we visited `https://www.cova2025.com`, Firefox warned us that the connection was untrusted because the issuer (our custom CA) was unknown .

![Browser warning due to unknown CA](/docs/images/logbook11/browser_warning.jpg)
*Figure 11: Browser warning due to unknown CA*

We resolved this by importing `ca.crt` into Firefox's Certificate Authorities list and marking it as trusted . Upon refreshing, the site loaded with a secure padlock.

* **Action:** In Firefox, go to **Settings -> Privacy & Security -> Certificates -> View Certificates -> Import**. Select `ca.crt` and check "Trust this CA to identify web sites."

![Successful HTTPS connection after importing CA](/docs/images/logbook11/successful_connection.jpg)
*Figure 12: Successful HTTPS connection after importing CA*

### Task 5: Launching a Man-In-The-Middle Attack

**Objective:** Demonstrate how PKI defeats Man-In-The-Middle (MITM) attacks when the attacker cannot forge a valid certificate.

We simulate an attacker intercepting traffic to a popular social network site, `www.facebook.com`. The attacker controls the DNS (routing traffic to their malicious server) but does not possess a valid certificate for `www.facebook.com` .

![A Man-In-The-Middle (MITM attack)](/docs/images/logbook11/mitm.jpg)
*Figure 13: A Man-In-The-Middle (MITM attack)*

**Step 1: Configure the Malicious Server**

We add a new `VirtualHost` entry to the Apache configuration to handle requests for `www.facebook.com`. Since we do not have a real certificate for this domain, we configure it to use our existing certificate for `www.cova2025.com` (`server.crt` and `server.key`) .

* **Container Command:**

```bash
nano /etc/apache2/sites-available/bank32_apache_ssl.conf

```

* **Edit the file:** Add this block to the bottom of the file:

```apache
<VirtualHost *:443>
    DocumentRoot /var/www/bank32
    ServerName www.facebook.com
    SSLEngine On
    SSLCertificateFile /certs/server.crt
    SSLCertificateKeyFile /certs/server.key
</VirtualHost>

```

**Step 2: Start Attack (Reload & DNS Poisoning)**

There are several ways to get the user’s HTTPS request to land in our web server. One way is to attack the routing, so the user’s HTTPS request is routed to our web server. Another way is to attack DNS, so when the victim’s machine tries to find out the IP address of the target web server, it gets the IP address of our web server .

In this task, we simulate the attack-DNS approach. Instead of launching an actual DNS cache poisoning attack, we simply modify the victim’s machine’s `/etc/hosts` file to emulate the result of a DNS cache poisoning attack by mapping the hostname `www.facebook.com` to our malicious web server .

* **Container Command:**

```bash
service apache2 restart
# Enter password: dees

```

* **Host Command:**

```bash
sudo nano /etc/hosts
# Add this line:
# 10.9.0.80   www.facebook.com

```

**Step 3: Observation**

Browsing to `https://www.facebook.com` resulted in a `SSL_ERROR_BAD_CERT_DOMAIN` warning. The browser detected that the Common Name on the certificate (`www.cova2025.com`) did not match the URL (`www.facebook.com`), successfully blocking the attack .

![Browser detects MITM attack on Facebook due to domain mismatch](/docs/images/logbook11/mitm_fail.jpg)
*Figure 14: Browser detects MITM attack on Facebook due to domain mismatch*

### Task 6: Launching a Man-In-The-Middle Attack with a Compromised CA

**Objective:** Demonstrate the consequences of a compromised Root CA private key.

We assume the Root CA is compromised and its private key stolen. We design an experiment where we continue to use the **DNS poisoning attack simulated in Task 5** (mapping `www.facebook.com` to our malicious server in `/etc/hosts`) to intercept the victim's traffic. The goal is to show that by using a forged certificate signed by the compromised CA, we can bypass the browser's security warnings.

**Step 1: Forge a Certificate**

Using the "stolen" `ca.key` from Task 1, we generate a fake certificate specifically for `www.facebook.com`. We include the Subject Alternative Name (SAN) extension to ensure modern browsers accept the certificate.

* **Host Command (in `Crypto_PKI`):**

```bash
openssl req -newkey rsa:2048 -sha256 \
            -keyout facebook.key -out facebook.csr \
            -subj "/CN=www.facebook.com" \
            -addext "subjectAltName = DNS:www.facebook.com" \
            -passout pass:dees

openssl ca -config myCA_openssl.cnf -policy policy_anything \
           -md sha256 -days 3650 \
           -in facebook.csr -out facebook.crt -batch \
           -cert ca.crt -keyfile ca.key

```

**Step 2: Deploy the Forgery**

We transfer the forged files to the container and update the Apache configuration for `www.facebook.com` to use them.

* **Host Command:**

```bash
cp facebook.crt facebook.key Labsetup/volumes/

```

* **Container Command:**

```bash
cp /volumes/facebook.crt /certs/
cp /volumes/facebook.key /certs/

nano /etc/apache2/sites-available/bank32_apache_ssl.conf

```

* **Edit the file:** Find the `www.facebook.com` block created in Task 5 and update it:

```apache
SSLCertificateFile /certs/facebook.crt
SSLCertificateKeyFile /certs/facebook.key

```

**Step 3: Observation**

With the Apache server updated and the **DNS poisoning from Task 5 still active** (victim's machine routes `www.facebook.com` to `10.9.0.80`), we visit the website again.

* **Container Command:**

```bash
service apache2 restart
# Enter password: dees

```

The browser displayed a secure connection (Green Padlock) without any warnings. Because the browser trusts our Root CA (imported in Task 4), it automatically trusts the forged certificate we generated. This proves that a compromised CA allows an attacker to intercept encrypted traffic without detection.

![Successful MITM attack on Facebook with compromised CA](/docs/images/logbook11/mitm_success.jpg)
*Figure 15: Successful MITM attack on Facebook with compromised CA*

## Conclusion

This lab successfully demonstrated the critical role of Public Key Infrastructure (PKI) in securing web communications. By acting as a Certificate Authority (CA), we established a chain of trust that allowed a custom website to be served over HTTPS and trusted by the browser.

Through the Man-In-The-Middle (MITM) experiments, we confirmed two key security principles:

1. **PKI Defense:** Modern browsers effectively block simple MITM attacks by validating that the server's certificate matches the requested domain (CN/SAN check).
2. **Root of Trust Vulnerability:** If a Root CA's private key is compromised, the entire trust model collapses. We demonstrated that an attacker possessing this key can generate valid-looking certificates for any domain (e.g., `www.facebook.com`), allowing them to intercept encrypted traffic without detection.

Overall, the lab highlighted that while PKI provides robust security against impersonation, its integrity relies entirely on the secrecy and security of the Root CA's private keys.

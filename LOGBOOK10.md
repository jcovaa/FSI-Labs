# Lab 10 Report

This lab objective is to understand how PKI works, how PKI is used to protect the Web, and how Man-in-the-Middle attacks can be defeated by PKI. Moreover, we will understand the root of trust in the public-key infrastructure, and what problems will arise if the root of trust is broken.

## Solving the tasks

### Task 1: Becoming a Certificate Authority (CA)

**Objective:** Make a root CA (self-signed) and generate a certificate for this CA that can be issue certificates to other entities.

The main goal of task 1 is to create digital certificates, that are not needed to be signed by a trusted third party (commercial CA), for example, VeriSign. To achieve this, we will create our own root CA that will be used to sign other certificates. Root CA's are usually pre-loaded into most operating systems, web browsers, and other software that rely on PKI. Root CA certificates are unconditionally trusted.

**Procedure:**

1. The configuration file `openssl.conf`

1.1 Copied the `/usr/lib/ssl/openssl.cnf` file to the working directory `~/.../Crypto_PKI` and renamed it to `myCA_openssl.cnf` using the following command:

```
cp /usr/lib/ssl/openssl.cnf myCA_openssl.cnf
```

1.2 Edited the file to change the default values for the root CA. The `CA_default` section is like this:

![CA_default with changes](/docs/images/logbook10/CA_default_changed.png)
_Figure 1: CA_default with unique_subject uncommented_

2. Creating the directories and files for the CA

Created the `demoCA` directory specified in the in `dir` inside the `CA_default` section of the configuration file. Inside that directory, created index.txt file and serial file with the initial value of 1000 using the following commands:

```
mkdir -p demoCA/certs demoCA/crl demoCA/newCerts
touch demoCA/index.txt
echo 1000 > demoCA/serial
```

3. Certificate Authority (CA)

Generate a self-signed certificate for our CA. We ran this command to gemerate the certificate:

```
openssl req -x509 -newkey rsa:4096 -sha256 -days 3650 \
-keyout ca.key -out ca.crt \
-subj "/CN=www.modelCA.com/O=Model CA LTD./C=US" \
-passout pass:dees
```

3. Inspect the CA certificate and key.

We can inspect the content of the X509 certificate and the RSA key by opening the file or running the following command:

```
openssl x509 -in ca.crt -text -noout
openssl rsa -in ca.key -text -noout
```

![CA certificate](/docs/images/logbook10/ca_crt_file.png)
_Figure 2: CA certificate partial content_

![CA key](/docs/images/logbook10/ca_key.png)
_Figure 3: CA key partial content_

4. Answering the questions

4.1 What part of the certificate indicates this is a CA's certificate?

We can look for the `X509v3 extensions` section and see if the value of `CA:TRUE` is present. Used the `grep` command to find this value. The following image shows this part of the certificate:

![CA:TRUE value](/docs/images/logbook10/ca_certificate_confirmation.png)
_Figure 4: CA:TRUE value in the certificate_

4.2 What part of the certificate indicates this is a self-signed certificate?

We can look for the `Issuer` and `Subject` fields in the certificate. If both fields have the same value, then it is a self-signed certificate. The following image shows this part of the certificate:

![Issuer and Subject fields](/docs/images/logbook10/certificate_issuer_subject.png)
_Figure 5: Issuer and Subject fields in the certificate_

As we can see in the image above, both fields have the same value, indicating that this is a self-signed certificate.

```
Issuer: CN = www.modelCA.com, O = Model CA LTD., C = US
Subject: CN = www.modelCA.com, O = Model CA LTD., C = US
```

4.3 In the RSA algorithm, we have a public exponent e, a private exponent d, a modulus n, and two secret numbers p and q, such that n = pq. Please identify the values for these elements in your certificate and key files.

The RSA public key is embedded in the certificate. The modulus (n) is listed under the `Modulus` field, and the public exponent (e) is shown as a decimal number.

```
Modulus:
         00:d4:f0:3a:05:cd:f9:99:98:8c:fb:5c:be:24:f7:
         51:ca:06:bc:22:a6:f8:a9:a2:d3:d1:d9:a6:65:2e:
         bb:b2:bf:db:d4:4e:d8:57:65:9e:83:cb:c3:fa:4c:

[...]

Exponent: 65537 (0x10001)
```

The RSA private key contains the private exponent (d) and the two secret prime numbers p and q, labeled as `prime1` and `prime2`. These values are confidential and are only present in the private key file. The n = p \* q relationship can be verified by multiplying the two prime numbers.

```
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

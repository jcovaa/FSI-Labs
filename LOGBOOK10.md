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

### Task 3: The Length Extension Attack

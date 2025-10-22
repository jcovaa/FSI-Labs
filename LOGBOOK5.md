# Lab 5 Report

## Question 1 - Tasks 1 to 3

## Task 1

**Objective:** understand **shellcode** — machine code that spawns a shell `/bin/sh` when injected via buffer overflow.

The main goal of Task 1 is to verify that the provided shellcode correctly spawns a shell when executed from the stack. This confirms the shellcode works before using it in a buffer overflow exploit.

Before diving into the task, we need to disable certain countermeasures, including address space randomizer via:

```sh
$ sudo sysctl -w kernel.randomize_va_space=0
```

and configuring /bin/sh to link to zsh:

```sh
$ sudo ln -sf /bin/zsh /bin/sh
```

Procedure:

1. Run make to compile call_shellcode.c into two binaries, a32.out and a64.out, compiled with -m32 -z execstack and -z execstack flags respectively.

```
make
```

2. Execute both binaries with (separately):

```sh
./a32.out
./a64.out
```

3. We can observe that a new shell was launched in both cases

COLOCAR IMAGENS

**Conclusion:** The supplied shellcode successfully spawns an interactive shell on both 32-bit and 64-bit builds.

## Task 2

**Objective:** Understand the buffer-overflow vulnerability in `stack.c` and how input from `badfile` overflows the stack buffer in `bof()`.

1. Go to the code project were the Makefile is located `/.../code`.

2. Edit the Makefile value of L1 to correspond to the 100+8*G (G = 3) as asked on the guide.

```
FLAGS    = -z execstack -fno-stack-protector
FLAGS_32 = -m32
TARGET   = stack-L1 stack-L2 stack-L3 stack-L4 stack-L1-dbg stack-L2-dbg stack-L3-dbg stack-L4-dbg

L1 = 124  # L1 = 100 + 8 * 3
...
```

3. Compile the stack.c code using the Makefile configuration.

4. Two binaries were created: stack-L1 and stack-L1-dbg (used for debugging purposes).

COLOCAR IMAGENS



## Task 3

WRITE STUFF HERE

```sh
[10/22/25]seed@VM:~/.../code$ make stack-L1
[10/22/25]seed@VM:~/.../code$ python3 -c 'print("A"*517)' > badfile
[10/22/25]seed@VM:~/.../code$ gdb stack-L1-dbg
```

```c
gdb-peda$ break bof
gdb-peda$ run
gdb-peda$ next
gdb-peda$ p $ebp
$1 = (void *) 0xffffcb68
gdb-peda$ p &buffer
$2 = (char (*)[124]) 0xffffcae4
gdb-peda$
gdb-peda$ quit
```

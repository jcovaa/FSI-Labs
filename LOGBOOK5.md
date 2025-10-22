# Lab 5 Report

## Question 1 - Tasks 1 to 3

## Task 1

**Objective:** understand **shellcode** — machine code that spawns a shell `/bin/sh` when injected via buffer overflow.

The main goal of Task 1 is to verify that the provided shellcode correctly spawns a shell when executed from the stack. This confirms the shellcode works before using it in a buffer overflow exploit.

Procedure:

1. Run make to compile call_shellcode.c into two binaries, a32.out and a64.out, compiled with -m32 -z execstack and -z execstack flags respectively.

```
make
```

2. Execute both binaries with (separately):

```
./a32.out
./a64.out
```

3. We can observe that a new shell was launched in both cases

COLOCAR IMAGENS

## Task 2

https://prod.liveshare.vsengsaas.visualstudio.com/join?8D5F1BE268D5B26E811C15AD70E399A54C00



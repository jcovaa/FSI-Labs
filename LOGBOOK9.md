# Lab 9 Report

This lab objective is to understand the concepts of secret-key encryption, pointing to encryption algorithms, encryption modes, paddings, and initial vector(IV).

## Solving the tasks

### Task 1: Frequency Analysis

**Objective:** Find out the original text using frequency analysis.

The main goal of task 1 is to decrypt a given ciphertext encrypted using a monoalphabetic chipher by analyzing the frequency of characters. The original text is an English article.

Frequency analysis involves counting the occurrences of each letter in the ciphertext and comparing them to the known frequency distribution of letters in the English language. By mapping the most frequent letters in the ciphertext to the most frequent letters in English, we can make educated guesses about the substitutions used in the cipher.

Procedure:

1. Identify the most common letters in a common English text:

Our reference for the most common letters in English is as follows:

The most common 1-gram letters in English are: `E`, `T`, `A`, `O`, `I`, `N`

The most common 2-gram letters in English are: `TH`, `HE`, `IN`, `ER`, `AN`, `RE`

The most common 3-gram letters in English are: `THE`, `AND`, `ING`, `HER`, `ERE`, `ENT`

2. Analyze the frequency of letters in the given ciphertext.

2.1 First run `freq.py` to get the frequency of 1-grams, 2-grams, and 3-grams in the ciphertext.

```
./freq.py
```

The output is given is the following:

```
1-gram (top 20):
n: 488
y: 373
v: 348
x: 291
u: 280
[...]
-------------------------------------
2-gram (top 20):
yt: 115
tn: 89
mu: 74
nh: 58
vh: 57
[...]
-------------------------------------
3-gram (top 20):
ytn: 78
vup: 30
mur: 20
ynh: 18
xzy: 16
```

The method we used is by testing different mappings of the most frequent letters in the ciphertext to the most frequent letters in English. By iteratively refining our guesses based on the context of the decrypted text, we can eventually arrive at a coherent plaintext.

3. Iterations:

3.1 First Iteration:

In the first analysis, we can see that the most common 1-gram letters are `n`, `y`, `v`, and the most common 3-grams are `ytn`, so we can test, by the reference, that y->t, t->h, n->e.

Then replaced these letters in the ciphertext using:

```
tr 'ytn' 'THE' < ciphertext.txt > out.txt
```

3.2 Second Iteration:

The second most common 3-gram is `vup`, so we can test v->a, u->n, p->d. And `mu` is the the third most common 2-gram, so m->i or m->o.

Then replaced these letters in the ciphertext using:

```
tr 'ytnvupm' 'THEANDO' < ciphertext.txt > out.txt
tr 'ytnvupm' 'THEANDI' < ciphertext.txt > out.txt
```

3.3 Following iterations:

For the following iterations, we continued this process of mapping the most frequent letters and n-grams and tried to guess words by the context and the letters we have already mapped.
After several iterations of this process, we were able to reconstruct the original text.

```
tr 'ytnvupmxilqchsafbrdzgkejo' 'THEANDIOLWSMRKCVFGYUBXPQJ' < ciphertext.txt > out.txt
```

## Challenge

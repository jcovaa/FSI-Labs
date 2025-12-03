import string

# Alfabeto permitido: A-Z e 0-9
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

            # Decifragem = subtração modular
            p_idx = (c_idx - k_idx) % TAM
            resultado.append(ALFABETO[p_idx])

            key_index += 1
        else:
            # Mantém caracteres fora do alfabeto (se existirem)
            resultado.append(c)

    return "".join(resultado)

# ============================
# Entrada do utilizador
# ============================

ciphertext = input("Digite o texto cifrado: ").upper()
key = input("Digite a chave: ").upper()

plaintext = vigenere_decrypt(ciphertext, key)

print("\n=== TEXTO DECIFRADO ===")
print(plaintext)
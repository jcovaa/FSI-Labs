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
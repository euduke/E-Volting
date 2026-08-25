import json
from phe import paillier
from config import KEY_PATH, DATA_DIR

def load_keys():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not KEY_PATH.exists():
        public_key, private_key = paillier.generate_paillier_keypair(n_length=1024)
        data = {
            "public_key": {"n": str(public_key.n)},
            "private_key": {"p": str(private_key.p), "q": str(private_key.q)},
        }
        KEY_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return public_key, private_key

    data = json.loads(KEY_PATH.read_text(encoding="utf-8"))
    public_key = paillier.PaillierPublicKey(int(data["public_key"]["n"]))
    private_key = paillier.PaillierPrivateKey(
        public_key,
        int(data["private_key"]["p"]),
        int(data["private_key"]["q"]),
    )
    return public_key, private_key

def encrypt_vector(vector):
    public_key, _ = load_keys()
    return [str(public_key.encrypt(int(v)).ciphertext()) for v in vector]

def aggregate_ciphertexts(vectors):
    if not vectors:
        return []
    public_key, _ = load_keys()
    totals = [public_key.encrypt(0) for _ in vectors[0]]
    for vector in vectors:
        for i, ciphertext in enumerate(vector):
            value = paillier.EncryptedNumber(public_key, int(ciphertext), 0)
            totals[i] = totals[i] + value
    return [str(value.ciphertext()) for value in totals]

def decrypt_vector(ciphertexts):
    public_key, private_key = load_keys()
    return [
        int(private_key.decrypt(paillier.EncryptedNumber(public_key, int(c), 0)))
        for c in ciphertexts
    ]

def public_key_fingerprint():
    public_key, _ = load_keys()
    return str(public_key.n)[:16] + "…" + str(public_key.n)[-8:]

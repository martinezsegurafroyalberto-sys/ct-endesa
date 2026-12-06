"""Cifra la lista de CT sacada de tus planos para publicarla en data/planos.enc.json.

Uso:  CT_CLAVE='tu contraseña' python scripts/cifrar_planos.py lista_cts.json
La lista (sin cifrar) NO se sube nunca al repositorio; solo el resultado cifrado.
Formato de la lista: [{"num": "10419", "nombre": "CASTELAR", "lat": 37.38, "lon": -5.99,
                       "precision": "calle|lugar|zona|exacta", "ref_lugar": "...", "planos": ["..."]}]
"""
import base64, datetime, json, os, pathlib, sys
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ITER = 600_000


def main():
    clave = os.environ.get("CT_CLAVE")
    if not clave or len(sys.argv) != 2:
        raise SystemExit(__doc__)
    cts = json.loads(pathlib.Path(sys.argv[1]).read_text())
    datos = json.dumps({"fecha": datetime.date.today().isoformat(), "cts": cts}, ensure_ascii=False, separators=(",", ":")).encode()
    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(clave.encode())
    enc = AESGCM(key).encrypt(iv, datos, None)
    b = lambda x: base64.b64encode(x).decode()
    out = pathlib.Path(__file__).resolve().parent.parent / "data" / "planos.enc.json"
    out.write_text(json.dumps({"v": 1, "iter": ITER, "salt": b(salt), "iv": b(iv), "datos": b(enc)}))
    print(f"Cifrados {len(cts)} CT en {out}")


if __name__ == "__main__":
    main()

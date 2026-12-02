import os, json, time
import firebase_admin
from firebase_admin import credentials, firestore
import redis
from dotenv import load_dotenv

load_dotenv()

cred = credentials.Certificate("firebase-key.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

r = redis.Redis(
    host=os.getenv("REDIS_HOST"),
    port=int(os.getenv("REDIS_PORT")),
    password=os.getenv("REDIS_PASSWORD"),
    decode_responses=True,
)

# ---------- CRUD en Firebase ----------
def crear_leccion(id, datos):
    db.collection("lecciones").document(id).set(datos)
    print(f"CREADA: {id}")

def listar_lecciones():
    for d in db.collection("lecciones").stream():
        print("LEÍDA:", d.id, d.to_dict())

def actualizar_leccion(id, cambios):
    db.collection("lecciones").document(id).update(cambios)
    r.delete(f"leccion:{id}")
    print(f"ACTUALIZADA: {id}")

def borrar_leccion(id):
    db.collection("lecciones").document(id).delete()
    r.delete(f"leccion:{id}")
    print(f"BORRADA: {id}")

# ---------- Redis como caché ----------
def obtener_leccion(id):
    inicio = time.time()
    en_cache = r.get(f"leccion:{id}")
    if en_cache:
        print(f"[REDIS] {id} en {(time.time()-inicio)*1000:.1f} ms")
        return json.loads(en_cache)
    datos = db.collection("lecciones").document(id).get().to_dict()
    r.setex(f"leccion:{id}", 60, json.dumps(datos))
    print(f"[FIREBASE] {id} en {(time.time()-inicio)*1000:.1f} ms")
    return datos

if __name__ == "__main__":
    print("Redis:", r.ping())
    input("\n[Enter] para CREAR lecciones...")
    crear_leccion("a", {"letra": "A", "palabra": "ALTO", "nivel": 1})
    crear_leccion("e", {"letra": "E", "palabra": "ESCUELA", "nivel": 1})
    input("\n[Enter] para LEER...")
    listar_lecciones()
    input("\n[Enter] para ACTUALIZAR...")
    actualizar_leccion("a", {"palabra": "AVE"})
    input("\n[Enter] para consultar con REDIS (1ra vez Firebase, 2da Redis)...")
    print(obtener_leccion("a"))
    print(obtener_leccion("a"))
    input("\n[Enter] para BORRAR...")
    borrar_leccion("e")
    listar_lecciones()

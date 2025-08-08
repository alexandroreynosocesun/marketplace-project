from mongo import mongo_db

def test_connection():
    try:
        mongo_db.logs.insert_one({"test": "Conexión exitosa"})
        print("✅ Conexión a MongoDB exitosa y documento insertado.")
    except Exception as e:
        print("❌ Error al conectar a MongoDB:", e)

if __name__ == "__main__":
    test_connection()

# test_groq.py - Test indépendant de l'API Groq
import os
from dotenv import load_dotenv

# Charge le fichier .env
load_dotenv()

# Récupère la clé
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
print(f"🔑 Clé API trouvée: {GROQ_API_KEY[:15]}... (longueur: {len(GROQ_API_KEY) if GROQ_API_KEY else 0})")

if not GROQ_API_KEY:
    print("❌ Aucune clé API trouvée dans .env")
    exit(1)

# Test 1: Vérifier que la clé a le bon format
if GROQ_API_KEY.startswith("gsk_"):
    print("✅ Format de clé valide (commence par gsk_)")
else:
    print(f"❌ Format de clé invalide: devrait commencer par 'gsk_', commence par {GROQ_API_KEY[:5]}")
    exit(1)

# Test 2: Tenter d'installer groq si pas présent
try:
    from groq import Groq
    print("✅ Module groq installé")
except ImportError:
    print("❌ Groq non installé. Lance: pip install groq")
    exit(1)

# Test 3: Tester la connexion avec différents modèles
def test_groq_model(api_key, model_name):
    """Test un modèle Groq spécifique"""
    print(f"\n🔄 Test du modèle: {model_name}")
    try:
        client = Groq(api_key=api_key)
        
        completion = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "user", "content": "Dis simplement 'OK' en une phrase"}
            ],
            temperature=0.5,
            max_tokens=20
        )
        
        response = completion.choices[0].message.content
        print(f"✅ SUCCÈS avec {model_name}")
        print(f"   Réponse: {response[:100]}")
        return True
        
    except Exception as e:
        error_msg = str(e)
        print(f"❌ ÉCHEC avec {model_name}")
        
        if "401" in error_msg:
            print("   Cause: Clé API invalide")
        elif "404" in error_msg:
            print("   Cause: Modèle non trouvé")
        elif "429" in error_msg:
            print("   Cause: Trop de requêtes (quota)")
        else:
            print(f"   Erreur: {error_msg[:150]}")
        return False

# Liste des modèles Groq disponibles (gratuits)
# Liste des NOUVEAUX modèles Groq
modeles_a_tester = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "mixtral-8x7b-32768"
]

print("\n" + "="*50)
print("🚀 TEST DE L'API GROQ")
print("="*50)

resultats = {}
for modele in modeles_a_tester:
    resultats[modele] = test_groq_model(GROQ_API_KEY, modele)

# Résumé final
print("\n" + "="*50)
print("📊 RÉSUMÉ DES TESTS")
print("="*50)

for modele, success in resultats.items():
    status = "✅" if success else "❌"
    print(f"{status} {modele}")

# Vérification du compte (si possible)
print("\n💡 INFORMATIONS:")
print("   - Créez votre clé sur: https://console.groq.com/keys")
print("   - Vérifiez votre email de confirmation Groq")
print("   - Le compte gratuit permet 30 requêtes/minute")
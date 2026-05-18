# src/llm_client.py (version Groq uniquement - plus simple)
import os
import requests
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama3-70b-8192")

class LLMClient:
    def __init__(self):
        self.available = False
        self.client = None
        
        if GROQ_API_KEY and GROQ_API_KEY != "your_groq_api_key_here":
            try:
                from groq import Groq
                self.client = Groq(api_key=GROQ_API_KEY)
                self.available = True
                print(f"✅ Groq API disponible (modèle: {GROQ_MODEL})")
            except ImportError:
                print("❌ Groq non installé. pip install groq")
            except Exception as e:
                print(f"❌ Erreur Groq: {e}")
        else:
            print("❌ GROQ_API_KEY manquante dans .env")
    
    def generate(self, prompt: str, system_prompt: str = None) -> str:
        if not self.available:
            return "❌ Groq non disponible. Vérifiez votre clé API."
        
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            completion = self.client.chat.completions.create(
                model=GROQ_MODEL,
                messages=messages,
                temperature=float(os.getenv("AGENT_TEMPERATURE", 0.7)),
            )
            return completion.choices[0].message.content
        except Exception as e:
            return f"❌ Erreur: {str(e)}"
    
    def generate_simple(self, prompt: str) -> str:
        return self.generate(prompt)
    
    def pense(self, contexte: str, outils_disponibles: str) -> str:
        prompt = f"""
Tu es un agent IA spécialisé dans la logistique et le transport.

Outils disponibles:
{outils_disponibles}

Contexte: {contexte}

Que dois-je faire maintenant ? Réfléchis étape par étape.
"""
        return self.generate(prompt)
    
    def decide_action(self, thought: str, outils_disponibles: str) -> str:
        prompt = f"""
Tu es un agent IA logistique.

Outils disponibles:
{outils_disponibles}

Raisonnement: {thought}

Maintenant, retourne UNIQUEMENT l'action à exécuter.
Format: nom_outil(parametre="valeur")
Exemple: get_livraison_info(livraison_id="LIV-001")

Action:"""
        return self.generate(prompt)


if __name__ == "__main__":
    llm = LLMClient()
    if llm.available:
        print("Test:", llm.generate_simple("Dis bonjour"))
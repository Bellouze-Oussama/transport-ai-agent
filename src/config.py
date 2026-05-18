# src/config.py
import os
from dotenv import load_dotenv

# Charge le fichier .env à la racine
load_dotenv()

class Config:
    """Configuration du projet à partir des variables d'environnement"""
    
    # ========== LLM Configuration ==========
    LLM_MODE = os.getenv("LLM_MODE", "ollama")  # ollama ou groq
    
    # ========== Ollama ==========
    OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")
    
    # ========== Groq (optionnel) ==========
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama3-70b-8192")
    
    # ========== APIs Externes ==========
    OPENROUTESERVICE_API_KEY = os.getenv("OPENROUTESERVICE_API_KEY", "")
    
    # ========== Base de données ==========
    DATABASE_PATH = os.getenv("DATABASE_PATH", "database/erp.db")
    
    # ========== Agent ==========
    AGENT_MAX_ITERATIONS = int(os.getenv("AGENT_MAX_ITERATIONS", 5))
    AGENT_TEMPERATURE = float(os.getenv("AGENT_TEMPERATURE", 0.7))
    
    # ========== Logging ==========
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "logs/agent.log")
    
    @classmethod
    def display(cls):
        """Affiche la configuration (sans les clés sensibles)"""
        print("=" * 50)
        print("📋 CONFIGURATION ACTUELLE")
        print("=" * 50)
        print(f"LLM Mode: {cls.LLM_MODE}")
        print(f"Ollama Model: {cls.OLLAMA_MODEL}")
        print(f"Ollama URL: {cls.OLLAMA_URL}")
        print(f"Groq Model: {cls.GROQ_MODEL}")
        print(f"Database: {cls.DATABASE_PATH}")
        print(f"Max Iterations: {cls.AGENT_MAX_ITERATIONS}")
        print(f"Temperature: {cls.AGENT_TEMPERATURE}")
        print(f"Log Level: {cls.LOG_LEVEL}")
        
        # APIs status
        print(f"\n🔌 APIs Status:")
        print(f"   Groq: {'✅ Disponible' if cls.GROQ_API_KEY else '❌ Non configurée'}")
        print(f"   OpenRouteService: {'✅ Disponible' if cls.OPENROUTESERVICE_API_KEY else '❌ Non configurée'}")
        print("=" * 50)


# Test
if __name__ == "__main__":
    Config.display()
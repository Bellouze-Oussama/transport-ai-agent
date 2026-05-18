# src/agent.py
import time
from typing import Dict, Any
from src.db_client import DatabaseClient
from src.llm_client import LLMClient
from src.tools import TOOLS, list_all_tools, get_tool_description

class TransportAgent:
    """Agent IA pour la gestion de flotte de transport"""
    
    def __init__(self):
        self.db = DatabaseClient()
        self.llm = LLMClient()
        self.max_iterations = 5
        self.history = []
    
    def get_tools_description(self) -> str:
        """Retourne la description de tous les outils pour le LLM"""
        result = ""
        for name, tool in TOOLS.items():
            params = ", ".join(tool["parameters"]) if tool["parameters"] else ""
            result += f"- {name}({params}): {tool['description']}\n"
        return result
    
    def execute_tool(self, action: str) -> str:
        """
        Exécute un outil à partir d'une chaîne de caractères
        
        Args:
            action: Format "nom_outil(param1=valeur1, param2=valeur2)"
        
        Returns:
            Résultat de l'exécution
        """
        try:
            # Parsing simple de l'action
            if "(" not in action:
                tool_name = action.strip()
                params = []
            else:
                tool_name = action.split("(")[0]
                params_str = action.split("(")[1].rstrip(")")
                if params_str:
                    # Parser les paramètres (format: nom="valeur" ou nom=valeur)
                    params = []
                    for p in params_str.split(","):
                        if "=" in p:
                            key, val = p.split("=", 1)
                            key = key.strip()
                            val = val.strip().strip('"').strip("'")
                            params.append((key, val))
                else:
                    params = []
            
            # Chercher l'outil
            if tool_name not in TOOLS:
                return f"❌ Outil inconnu: {tool_name}"
            
            tool = TOOLS[tool_name]
            params_dict = {p[0]: p[1] for p in params}
            
            # Appeler la fonction avec les paramètres
            result = tool["function"](**params_dict)
            return result
            
        except Exception as e:
            return f"❌ Erreur execution {action}: {str(e)}"
    
    def analyser(self, requete: str) -> str:
        """
        Analyse une requête utilisateur avec le workflow ReAct
        
        Args:
            requete: La demande de l'utilisateur
        
        Returns:
            Réponse finale
        """
        print(f"\n🔍 REQUÊTE: {requete}")
        print("-" * 60)
        
        contexte = f"Requête utilisateur: {requete}\n"
        
        for iteration in range(self.max_iterations):
            print(f"\n🔄 Itération {iteration + 1}/{self.max_iterations}")
            
            # 1. THOUGHT (réfléchir)
            print("💭 Thought: Réflexion en cours...")
            thought = self.llm.pense(contexte, self.get_tools_description())
            print(f"   {thought[:200]}...")
            
            # 2. ACTION (décider)
            print("⚡ Action: Décision...")
            action = self.llm.decide_action(thought, self.get_tools_description())
            print(f"   {action}")
            
            # 3. OBSERVATION (exécuter)
            print("👁️ Observation: Exécution...")
            start_time = time.time()
            observation = self.execute_tool(action)
            duration = int((time.time() - start_time) * 1000)
            print(f"   {observation[:200]}...")
            
            # Mettre à jour le contexte
            contexte += f"\nAction: {action}\nObservation: {observation}\n"
            
            # Enregistrer dans l'historique
            self.db.log_action(action.split("(")[0], None, observation[:100], duration)
            
            # Vérifier si la tâche est terminée
            if "terminé" in observation.lower() or "réponse finale" in observation.lower():
                print("\n✅ Tâche terminée")
                break
        
        # 4. RÉPONSE FINALE
        print("\n" + "=" * 60)
        print("📝 RÉPONSE FINALE:")
        
        final_prompt = f"""
À partir de ce contexte:
{contexte}

Génère une réponse finale claire et professionnelle pour l'utilisateur.
Résume ce qui a été fait et les résultats obtenus.
"""
        
        final_response = self.llm.generate(final_prompt)
        print(final_response)
        
        return final_response
    
    def monitoring(self) -> str:
        """Monitoring automatique de toutes les livraisons"""
        print("\n🔍 MONITORING AUTOMATIQUE")
        print("-" * 40)
        
        alertes = self.execute_tool("get_alertes()")
        stats = self.execute_tool("get_stats()")
        
        print(alertes)
        print(stats)
        
        # Analyse des alertes
        if "alerte" in alertes.lower():
            print("\n⚠️ Alertes détectées - Analyse approfondie...")
            # Ici on pourrait déclencher une analyse automatique
        
        return alertes + "\n" + stats
    
    def commande_rapide(self, commande: str) -> str:
        """Exécute une commande rapide (sans LLM)"""
        cmd_map = {
            "stats": "get_stats()",
            "alertes": "get_alertes()",
            "liste": "get_all_livraisons()",
            "historique": "get_historique_agent(limit=5)"
        }
        
        if commande in cmd_map:
            return self.execute_tool(cmd_map[commande])
        elif commande.startswith("livraison "):
            liv_id = commande.split(" ")[1]
            return self.execute_tool(f'get_livraison_info(livraison_id="{liv_id}")')
        else:
            return f"Commande inconnue. Commandes: stats, alertes, liste, historique, livraison <ID>"


# Test
if __name__ == "__main__":
    agent = TransportAgent()
    
    print("=" * 60)
    print("🤖 AGENT TRANSPORT IA - PRÊT")
    print("=" * 60)
    
    if agent.llm.available:
        print("\n✅ LLM disponible - Mode Agent complet")
    else:
        print("\n⚠️ LLM non disponible - Mode commandes rapides seulement")
        print("   Lance 'ollama serve' et 'ollama pull mistral' pour le mode complet")
    
    print("\nCommandes disponibles:")
    print("  - stats : Statistiques")
    print("  - alertes : Alertes actives")
    print("  - liste : Toutes les livraisons")
    print("  - livraison LIV-001 : Info détaillée")
    print("  - analyser <requête> : Analyse IA (si LLM dispo)")
    print("  - monitoring : Scan complet")
    print("  - quit : Quitter")
    
    while True:
        try:
            cmd = input("\n> ").strip()
            if cmd == "quit":
                break
            elif cmd.startswith("analyser"):
                requete = cmd[8:].strip()
                if agent.llm.available:
                    agent.analyser(requete)
                else:
                    print("❌ Mode analyse nécessite LLM. Lance 'ollama serve'")
            elif cmd == "monitoring":
                agent.monitoring()
            else:
                print(agent.commande_rapide(cmd))
        except KeyboardInterrupt:
            print("\nAu revoir!")
            break
        except Exception as e:
            print(f"Erreur: {e}")
    
    agent.db.close()
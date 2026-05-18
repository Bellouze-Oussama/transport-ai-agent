"""
Transport AI Agent - Point d'entree principal (CLI)

Usage:
    python -m src.main                  # Mode interactif
    python -m src.main chat "ta requete"
    python -m src.main monitor
    python -m src.main stats
    python -m src.main list
    python -m src.main info LIV-001
"""
import argparse
import sys

from dotenv import load_dotenv

load_dotenv()

from src.agent import TransportAgent


def print_banner() -> None:
    print("=" * 60)
    print("  TRANSPORT AI AGENT - Gestion intelligente de flotte")
    print("=" * 60)


def cmd_chat(agent: TransportAgent, query: str) -> None:
    if not agent.llm.available:
        print("LLM non disponible. Verifie ta cle GROQ_API_KEY dans .env")
        sys.exit(1)
    agent.analyser(query)


def cmd_monitor(agent: TransportAgent) -> None:
    agent.monitoring()


def cmd_stats(agent: TransportAgent) -> None:
    print(agent.commande_rapide("stats"))


def cmd_list(agent: TransportAgent) -> None:
    print(agent.commande_rapide("liste"))


def cmd_info(agent: TransportAgent, livraison_id: str) -> None:
    print(agent.commande_rapide(f"livraison {livraison_id}"))


def cmd_history(agent: TransportAgent) -> None:
    print(agent.commande_rapide("historique"))


def interactive_loop(agent: TransportAgent) -> None:
    print_banner()
    if agent.llm.available:
        print("LLM Groq disponible - mode agent complet")
    else:
        print("LLM non disponible - commandes rapides uniquement (configure GROQ_API_KEY dans .env)")

    print("\nCommandes disponibles :")
    print("  stats                  Statistiques de la flotte")
    print("  list                   Toutes les livraisons")
    print("  info <ID>              Detail d'une livraison (ex: info LIV-001)")
    print("  alertes                Alertes actives")
    print("  history                Historique des actions de l'agent")
    print("  monitor                Scan automatique complet")
    print("  chat <requete>         Analyse IA d'une requete (necessite LLM)")
    print("  exit                   Quitter")

    while True:
        try:
            raw = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAu revoir.")
            break

        if not raw:
            continue
        if raw in ("exit", "quit"):
            print("Au revoir.")
            break

        parts = raw.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else ""

        try:
            if cmd == "stats":
                cmd_stats(agent)
            elif cmd == "list":
                cmd_list(agent)
            elif cmd == "info" and arg:
                cmd_info(agent, arg)
            elif cmd == "alertes":
                print(agent.commande_rapide("alertes"))
            elif cmd == "history":
                cmd_history(agent)
            elif cmd == "monitor":
                cmd_monitor(agent)
            elif cmd == "chat" and arg:
                cmd_chat(agent, arg)
            else:
                print(f"Commande inconnue ou argument manquant : {raw}")
        except Exception as exc:
            print(f"Erreur : {exc}")

    agent.db.close()


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="transport-agent",
        description="Agent IA pour la gestion de flotte de transport.",
    )
    sub = parser.add_subparsers(dest="command")

    p_chat = sub.add_parser("chat", help="Analyse IA d'une requete en langage naturel")
    p_chat.add_argument("query", help="La requete a analyser")

    sub.add_parser("monitor", help="Scan automatique des livraisons et alertes")
    sub.add_parser("stats", help="Statistiques de la flotte")
    sub.add_parser("list", help="Liste toutes les livraisons")
    sub.add_parser("history", help="Historique des actions de l'agent")

    p_info = sub.add_parser("info", help="Detail d'une livraison")
    p_info.add_argument("livraison_id", help="Identifiant de la livraison (ex: LIV-001)")

    args = parser.parse_args()
    agent = TransportAgent()

    try:
        if args.command == "chat":
            cmd_chat(agent, args.query)
        elif args.command == "monitor":
            cmd_monitor(agent)
        elif args.command == "stats":
            cmd_stats(agent)
        elif args.command == "list":
            cmd_list(agent)
        elif args.command == "info":
            cmd_info(agent, args.livraison_id)
        elif args.command == "history":
            cmd_history(agent)
        else:
            interactive_loop(agent)
    finally:
        try:
            agent.db.close()
        except Exception:
            pass


if __name__ == "__main__":
    main()

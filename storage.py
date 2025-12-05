# storage.py
from typing import List, Optional
from datetime import date
from models import Client, CarteCredit, Film, Categorie, Acteur, Employe

class InMemoryStorage:
    def __init__(self):
        self.clients: List[Client] = []
        self.films: List[Film] = []
        self.employes: List[Employe] = []

    # --- clients ---
    def add_client(self, client: Client) -> None:
        if self.find_client_by_email(client.courriel):
            raise ValueError(f"Courriel déjà utilisé: {client.courriel}")
        self.clients.append(client)

    def find_client_by_email(self, email: str) -> Optional[Client]:
        for c in self.clients:
            if c.courriel.lower() == email.lower():
                return c
        return None

    def remove_client(self, client: Client) -> None:
        self.clients.remove(client)

    def update_client(self, client: Client, **kwargs) -> None:
        # modification simple en place (ex: nom, prenom, courriel)
        # si courriel change, vérifier unicité
        new_email = kwargs.get('courriel')
        if new_email and new_email != client.courriel:
            if self.find_client_by_email(new_email):
                raise ValueError("Courriel déjà utilisé.")
            client.courriel = new_email
        for k, v in kwargs.items():
            if hasattr(client, k) and k != 'courriel':
                setattr(client, k, v)

    # --- employes ---
    def add_employe(self, e: Employe) -> None:
        # code_utilisateur unique
        if any(emp.code_utilisateur == e.code_utilisateur for emp in self.employes):
            raise ValueError("Code utilisateur déjà utilisé.")
        self.employes.append(e)

    def authenticate_employe(self, code_utilisateur: str, mot_de_passe_plain: str) -> Optional[Employe]:
        for emp in self.employes:
            if emp.code_utilisateur == code_utilisateur and emp.check_password(mot_de_passe_plain):
                return emp
        return None

    # --- films (exemples hardcodés possibles) ---
    def add_film(self, film: Film) -> None:
        self.films.append(film)

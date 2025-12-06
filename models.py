# models.py
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import date
from typing import List
import hashlib

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

@dataclass
class Personne:
    nom: str
    prenom: str
    sexe: str

    def __str__(self):
        return f"{self.prenom} {self.nom}"

@dataclass
class CarteCredit:
    
    numero: str
    date_expiration: date
    code_secret: str

    @classmethod
    def create(cls, numero: str, date_expiration: date, code_secret: str):
        """Méthode de classe pour créer une CarteCredit facilement."""
        return cls(numero=numero, date_expiration=date_expiration, code_secret=code_secret)

    

@dataclass
class Client(Personne):
    date_inscription: date
    courriel: str
    mot_de_passe_hash: str
    cartes: List[CarteCredit] = field(default_factory=list)

    @classmethod
    def create(cls, nom, prenom, sexe, date_inscription, courriel, mot_de_passe_plain):
        hashed = hash_password(mot_de_passe_plain)
        return cls(nom=nom, prenom=prenom, sexe=sexe,
                   date_inscription=date_inscription,
                   courriel=courriel,
                   mot_de_passe_hash=hashed)

    def check_password(self, password_plain: str) -> bool:
        return self.mot_de_passe_hash == hash_password(password_plain)

@dataclass
class Acteur(Personne):
    nom_personnage: str
    debut_emploi: date
    fin_emploi: date
    cachet: float
    films: List['Film'] = field(default_factory=list)

@dataclass
class Categorie:
    nom: str
    description: str

@dataclass
class Film:
    nom: str
    duree_minutes: int
    description: str
    categories: List[Categorie] = field(default_factory=list)
    acteurs: List[Acteur] = field(default_factory=list)

@dataclass
class Employe(Personne):
    date_embauche: date
    code_utilisateur: str
    mot_de_passe_hash: str
    type_acces: str  # 'full' or 'read'

    @classmethod
    def create(cls, nom, prenom, sexe, date_embauche, code_utilisateur, mot_de_passe_plain, type_acces='read'):
        hashed = hash_password(mot_de_passe_plain)
        return cls(nom=nom, prenom=prenom, sexe=sexe,
                   date_embauche=date_embauche,
                   code_utilisateur=code_utilisateur,
                   mot_de_passe_hash=hashed,
                   type_acces=type_acces)

    def check_password(self, password_plain: str) -> bool:
        return self.mot_de_passe_hash == hash_password(password_plain)

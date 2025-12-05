# gui.py
import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QMainWindow, QDialog, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QTableWidget, QTableWidgetItem, QMenuBar
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt
from storage import InMemoryStorage
from models import Client, Employe, Film, Categorie, Acteur
from datetime import date

# --- Login dialog ---
class LoginDialog(QDialog):
    def __init__(self, storage: InMemoryStorage):
        super().__init__()
        self.setWindowTitle("Connexion Employé")
        self.storage = storage
        self.resize(300, 150)
        layout = QVBoxLayout()

        layout.addWidget(QLabel("Code utilisateur"))
        self.code_input = QLineEdit()
        layout.addWidget(self.code_input)

        layout.addWidget(QLabel("Mot de passe"))
        self.pwd_input = QLineEdit()
        self.pwd_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.pwd_input)

        btn_layout = QHBoxLayout()
        btn_login = QPushButton("Se connecter")
        btn_login.clicked.connect(self.try_login)
        btn_layout.addWidget(btn_login)
        btn_cancel = QPushButton("Quitter")
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancel)

        layout.addLayout(btn_layout)
        self.setLayout(layout)
        self.authenticated_user = None

    def try_login(self):
        code = self.code_input.text().strip()
        pwd = self.pwd_input.text()
        emp = self.storage.authenticate_employe(code, pwd)
        if emp:
            self.authenticated_user = emp
            self.accept()
        else:
            QMessageBox.warning(self, "Erreur", "Code utilisateur ou mot de passe invalide.")

# --- Create/Edit Client dialog ---
class ClientDialog(QDialog):
    def __init__(self, storage: InMemoryStorage, client: Client = None):
        super().__init__()
        self.setWindowTitle("Créer / Modifier client")
        self.storage = storage
        self.client = client
        self.resize(400, 250)

        layout = QVBoxLayout()
        self.nom_input = QLineEdit(client.nom if client else "")
        self.prenom_input = QLineEdit(client.prenom if client else "")
        self.email_input = QLineEdit(client.courriel if client else "")
        self.pwd_input = QLineEdit()
        self.pwd_input.setEchoMode(QLineEdit.EchoMode.Password)

        layout.addWidget(QLabel("Prénom"))
        layout.addWidget(self.prenom_input)
        layout.addWidget(QLabel("Nom"))
        layout.addWidget(self.nom_input)
        layout.addWidget(QLabel("Courriel"))
        layout.addWidget(self.email_input)
        layout.addWidget(QLabel("Mot de passe (8 caractères min)"))
        layout.addWidget(self.pwd_input)

        btn_layout = QHBoxLayout()
        btn_ok = QPushButton("OK")
        btn_ok.clicked.connect(self.on_ok)
        btn_cancel = QPushButton("Annuler")
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_ok)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def on_ok(self):
        prenom = self.prenom_input.text().strip()
        nom = self.nom_input.text().strip()
        email = self.email_input.text().strip()
        pwd = self.pwd_input.text()

        if not (prenom and nom and email):
            QMessageBox.warning(self, "Erreur", "Tous les champs doivent être remplis.")
            return
        if self.client is None and len(pwd) < 8:
            QMessageBox.warning(self, "Erreur", "Mot de passe doit avoir au moins 8 caractères.")
            return

        # If creating
        if self.client is None:
            if self.storage.find_client_by_email(email):
                QMessageBox.warning(self, "Erreur", "Courriel déjà utilisé.")
                return
            new_client = Client.create(
                nom=nom, prenom=prenom, sexe="N/A",
                date_inscription=date.today(),
                courriel=email,
                mot_de_passe_plain=pwd
            )
            try:
                self.storage.add_client(new_client)
            except ValueError as e:
                QMessageBox.warning(self, "Erreur", str(e))
                return
        else:
            # editing
            try:
                self.storage.update_client(self.client, nom=nom, prenom=prenom, courriel=email)
            except ValueError as e:
                QMessageBox.warning(self, "Erreur", str(e))
                return

        self.accept()

# --- Main window ---
class MainWindow(QMainWindow):
    def __init__(self, storage: InMemoryStorage, user: Employe):
        super().__init__()
        self.storage = storage
        self.user = user
        self.setWindowTitle("Gestion Clients / Films")
        self.resize(800, 600)

        # Menu bar: Déconnexion / Quitter
        menu_bar = QMenuBar(self)
        file_menu = menu_bar.addMenu("Fichier")

        logout_action = QAction("Déconnexion", self)
        logout_action.triggered.connect(self.logout)
        file_menu.addAction(logout_action)

        quit_action = QAction("Quitter", self)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        self.setMenuBar(menu_bar)

        central = QWidget()
        v = QVBoxLayout()

        # Clients table
        v.addWidget(QLabel("Clients :"))
        self.clients_table = QTableWidget(0, 3)
        self.clients_table.setHorizontalHeaderLabels(["Prénom", "Nom", "Courriel"])
        v.addWidget(self.clients_table)

        btn_layout = QHBoxLayout()
        self.btn_create = QPushButton("Créer client")
        self.btn_create.clicked.connect(self.create_client)
        btn_layout.addWidget(self.btn_create)

        self.btn_edit = QPushButton("Modifier client")
        self.btn_edit.clicked.connect(self.edit_client)
        btn_layout.addWidget(self.btn_edit)

        self.btn_delete = QPushButton("Supprimer client")
        self.btn_delete.clicked.connect(self.delete_client)
        btn_layout.addWidget(self.btn_delete)

        v.addLayout(btn_layout)

        # Films summary (simple)
        v.addWidget(QLabel("Films (exemple) :"))
        self.films_table = QTableWidget(0, 3)
        self.films_table.setHorizontalHeaderLabels(["Nom", "Durée (min)", "Catégories"])
        v.addWidget(self.films_table)

        central.setLayout(v)
        self.setCentralWidget(central)

        # Apply access control
        if self.user.type_acces == 'read':
            self.btn_create.setEnabled(False)
            self.btn_edit.setEnabled(False)
            self.btn_delete.setEnabled(False)

        self.refresh_clients()
        self.refresh_films()

    def logout(self):
        # Ferme la fenêtre et réaffiche le login
        self.close()
        dlg = LoginDialog(self.storage)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            mw = MainWindow(self.storage, dlg.authenticated_user)
            mw.show()

    def refresh_clients(self):
        self.clients_table.setRowCount(0)
        for c in self.storage.clients:
            r = self.clients_table.rowCount()
            self.clients_table.insertRow(r)
            self.clients_table.setItem(r, 0, QTableWidgetItem(c.prenom))
            self.clients_table.setItem(r, 1, QTableWidgetItem(c.nom))
            self.clients_table.setItem(r, 2, QTableWidgetItem(c.courriel))

    def refresh_films(self):
        self.films_table.setRowCount(0)
        for f in self.storage.films:
            r = self.films_table.rowCount()
            self.films_table.insertRow(r)
            cats = ", ".join([cat.nom for cat in f.categories])
            self.films_table.setItem(r, 0, QTableWidgetItem(f.nom))
            self.films_table.setItem(r, 1, QTableWidgetItem(str(f.duree_minutes)))
            item = QTableWidgetItem(cats)
            self.films_table.setItem(r, 2, item)

            # Infobulles acteurs si disponibles
            if hasattr(f, "acteurs") and f.acteurs:
                actors_text = ", ".join([a.nom for a in f.acteurs])
                for col in range(3):
                    idx_item = self.films_table.item(r, col)
                    if idx_item:
                        idx_item.setToolTip(f"Acteurs : {actors_text}")

    def get_selected_client(self):
        idx = self.clients_table.currentRow()
        if idx < 0:
            return None
        email_item = self.clients_table.item(idx, 2)
        if not email_item:
            return None
        email = email_item.text()
        return self.storage.find_client_by_email(email)

    def create_client(self):
        dlg = ClientDialog(self.storage)
        if dlg.exec():
            self.refresh_clients()

    def edit_client(self):
        client = self.get_selected_client()
        if not client:
            QMessageBox.information(self, "Info", "Sélectionnez un client.")
            return
        dlg = ClientDialog(self.storage, client=client)
        if dlg.exec():
            self.refresh_clients()

    def delete_client(self):
        client = self.get_selected_client()
        if not client:
            QMessageBox.information(self, "Info", "Sélectionnez un client.")
            return
        confirm = QMessageBox.question(self, "Confirmer", f"Supprimer {client.prenom} {client.nom} ?")
        if confirm == QMessageBox.StandardButton.Yes:
            self.storage.remove_client(client)
            self.refresh_clients()

# --- Bootstrapping demo data and run ---
def main():
    app = QApplication(sys.argv)
    storage = InMemoryStorage()

    # add demo employees
    storage.add_employe(Employe.create("Admin", "Super", "M", date(2024,1,1), "admin", "Passw0rdrw", type_acces='full'))
    storage.add_employe(Employe.create("Lecture", "Utilisateur", "F", date(2024,1,1), "reader", "Passw0rdr", type_acces='read'))

    # sample clients (hardcoded)
    storage.add_client(Client.create("Arel", "LSL", "M", date.today(), "arel.lsl@example.com", "password123"))
    storage.add_client(Client.create("Josée", "Bon", "F", date.today(), "josée.bon@example.com", "password123"))

    # sample films (simple) + acteurs pour infobulles
    cat1 = Categorie("Action", "Film d'action")
    cat2 = Categorie("Comédie", "Film comique")
    f1 = Film("Fast Example", 120, "Exemple action", categories=[cat1])
    f2 = Film("Funny Example", 90, "Exemple comédie", categories=[cat2])

    # acteurs de démonstration (facultatif, pour voir les infobulles)
    a1 = Acteur("Diesel", "Vin", "M", "Dominic Toretto", date(2001,1,1), date(2023,1,1), 5000000)
    a2 = Acteur("Johnson", "Dwayne", "M", "Luke Hobbs", date(2011,1,1), date(2023,1,1), 4000000)
    f1.acteurs = [a1, a2]
    a3 = Acteur("Stiller", "Ben", "M", "Funny Guy", date(2005,5,5), date(2020,5,5), 2000000)
    f2.acteurs = [a3]

    storage.add_film(f1)
    storage.add_film(f2)

    login = LoginDialog(storage)
    if login.exec() == QDialog.DialogCode.Accepted:
        user = login.authenticated_user
        mw = MainWindow(storage, user)
        mw.show()
        sys.exit(app.exec())

if __name__ == "__main__":
    main()

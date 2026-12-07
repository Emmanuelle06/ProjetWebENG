""" Routes centralisees pour le sit eatfast """
import hashlib
from flask import Flask, render_template, request, redirect, flash, session, url_for
from flask import Response, abort
from BD import db
from vendeur import bp_vendeur
from acheteur import bp_acheteur
from menu import bp_menu, calculer_quantite_panier
from notifications import bp_notifications
from BD.inserer_repas import inserer_donnees_test, inserer_acheteur_test


app = Flask(__name__, static_url_path='', template_folder='templates')
# cest la ou la bd sera enregistré
app.config['DATABASE'] = 'BD/eatfast.sqlite'
app.register_blueprint(bp_vendeur, url_prefix='/vendeur')
app.register_blueprint(bp_acheteur)
app.register_blueprint(bp_menu)
app.register_blueprint(bp_notifications)
app.secret_key = "b37bbe5bbd0b222206d7a811ad4c612cf5267966bb993cd250db389deaf7c279"


db.init_app(app)
with app.app_context():
    db.init_db()
    inserer_donnees_test(db.get_db())
    inserer_acheteur_test(db.get_db())


@app.errorhandler(400)
@app.errorhandler(401)
@app.errorhandler(403)
@app.errorhandler(404)
@app.errorhandler(405)
def gerer_erreurs(e):
    """Pour les erreurs 400, 401, 403, 404 et 405"""
    message = ""

    if e.code == 400:
        message = "Cette requête n'est pas valide. Veuillez réessayer."
    elif e.code == 401:
        message = "Vous devez être connecté pour accéder à cette page."
    elif e.code == 403:
        message = "Accès refusé. Vous n'avez pas les permissions nécessaires."
    elif e.code == 404:
        message = "La page que vous recherchez est introuvable."
    elif e.code == 405:
        message = "La méthode utilisée pour accéder à cette page n'est pas autorisée."

    return render_template(
        "erreurs/erreur.jinja",
        code=e.code,
        message=message
    ), e.code


@app.errorhandler(500)
def erreur_serveur(e):
    """Pour les erreurs 500"""

    app.logger.exception(e)

    message = "Une erreur interne est survenue. Veuillez retourner à la page d'accueil."

    return render_template(
        "erreurs/erreur.jinja",
        code=500,
        message=message
    ), 500

@app.route("/", methods=["GET", "POST"])
def index():
    """Fonction page accueil"""
    if session.get("statut") == "vendeur":
        return redirect(url_for("vendeur.afficher_commandes"))
    if session.get("statut") == "acheteur":
        return redirect('/menu')

    if request.method == "GET":
        session.pop("id_utilisateur", default=None)
        session.pop("statut", default=None)
        return render_template("accueil.jinja")

    nom_utilisateur = request.form.get("username", "").strip()
    mot_de_passe = request.form.get("password", "")

    mot_de_passe_hache = hashlib.sha512(mot_de_passe.encode()).hexdigest()

    base_de_donnees = db.get_db()
    utilisateur = base_de_donnees.execute(
        """SELECT id, statut FROM utilisateur
           WHERE username = ? AND mot_de_passe = ? AND actif = True""",
        (nom_utilisateur, mot_de_passe_hache)
    ).fetchone()

    if utilisateur is None:
        return render_template("accueil.jinja",
                               nom_utilisateur=nom_utilisateur,
                               message_erreur="Nom d'utilisateur ou mot de passe incorrect. \nVeuillez réessayer!")

    session.clear()
    session["id_utilisateur"] = utilisateur["id"]
    session["statut"] = utilisateur["statut"]
    session["username"] = nom_utilisateur
    session["avatar"] = utilisateur["avatar"] if "avatar" in utilisateur and utilisateur["avatar"] else "avatar.jpg"
    if utilisateur["statut"] == "acheteur":
        return redirect('/menu', 303)

    if utilisateur["statut"] == "vendeur":
        return redirect('/vendeur', 303)

    return redirect('/', 303)


@app.route('/inscription-vendeur', methods=["GET", "POST"])
def inscription_vendeur():
    """Inscription vendeur"""
    if request.method == "GET":
        return render_template("inscription_vendeur.jinja")

    nom_restaurant = request.form.get("nom_restaurant", "").strip()
    nom_utilisateur = request.form.get("nom_utilisateur", "").strip()
    adresse = request.form.get("adresse", "").strip()
    telephone = request.form.get("telephone", "").strip()
    mot_de_passe = request.form.get("mot_de_passe", "").strip()
    confirmation_mot_de_passe = request.form.get(
        "confirmation_mot_de_passe", "").strip()
    condition = request.form.get("condition", "").strip()

    classe_nom_restaurant = ""
    classe_nom_utilisateur = ""
    classe_adresse = ""
    classe_telephone = ""
    classe_mot_de_passe = ""
    classe_confirmation_mot_de_passe = ""
    classe_condition = ""

    message_nom_utilisateur = "Veuillez saisir un nom d'utilisateur."

    a_erreur = False

    if nom_restaurant == "":
        a_erreur = True
        classe_nom_restaurant = "is-invalid"
    else:
        classe_nom_restaurant = "is-valid"

    if nom_utilisateur == "":
        a_erreur = True
        classe_nom_utilisateur = "is-invalid"
        message_nom_utilisateur = "Veuillez saisir un nom d'utilisateur."
    else:
        base_de_donnees = db.get_db()
        existe_deja = base_de_donnees.execute(
            "SELECT id FROM utilisateur WHERE username = ?", (nom_utilisateur,)
        ).fetchone()
        if existe_deja is not None:
            a_erreur = True
            classe_nom_utilisateur = "is-invalid"
            message_nom_utilisateur = "Ce nom d'utilisateur existe déjà."
        else:
            classe_nom_utilisateur = "is-valid"

    if adresse == "":
        a_erreur = True
        classe_adresse = "is-invalid"

    else:
        classe_adresse = "is-valid"

    if len(telephone) != 10 or not telephone.isdigit():
        a_erreur = True
        classe_telephone = "is-invalid"
    else:
        classe_telephone = "is-valid"

    if mot_de_passe == "":
        a_erreur = True
        classe_mot_de_passe = "is-invalid"
    else:
        classe_mot_de_passe = "is-valid"

    if confirmation_mot_de_passe == "" or confirmation_mot_de_passe != mot_de_passe:
        a_erreur = True
        classe_confirmation_mot_de_passe = "is-invalid"
    else:
        classe_confirmation_mot_de_passe = "is-valid"
    if condition != "on":
        a_erreur = True
        classe_condition = "is-invalid"
    else:
        classe_condition = "is-valid"

    if a_erreur:
        return render_template("inscription_vendeur.jinja", nom_restaurant=nom_restaurant,
                               nom_utilisateur=nom_utilisateur,
                               adresse=adresse, telephone=telephone,
                               classe_nom_restaurant=classe_nom_restaurant,
                               classe_nom_utilisateur=classe_nom_utilisateur,
                               message_nom_utilisateur=message_nom_utilisateur,
                               classe_adresse=classe_adresse, classe_telephone=classe_telephone,
                               classe_mot_de_passe=classe_mot_de_passe,
                               classe_confirmation_mot_de_passe=classe_confirmation_mot_de_passe,
                               classe_condition=classe_condition)
    else:
        mot_de_passe_hache = hashlib.sha512(mot_de_passe.encode()).hexdigest()

        base_de_donnees = db.get_db()

        base_de_donnees.execute("""INSERT INTO utilisateur (username, mot_de_passe, statut)
                                VALUES (:username, :mot_de_passe, :statut)""",
                                {
                                    "username": nom_utilisateur,
                                    "mot_de_passe": mot_de_passe_hache,
                                    "statut": "vendeur"
                                }
                                )
        id_utilisateur = base_de_donnees.execute(
            "SELECT last_insert_rowid()").fetchone()[0]

        base_de_donnees.execute("""INSERT INTO vendeur (id,nom_restaurant, adresse_postale, telephone, condition)
                                VALUES (:id, :nom_restaurant, :adresse, :telephone, :condition)""",
                                {
                                    "id": id_utilisateur,
                                    "nom_restaurant": nom_restaurant,
                                    "adresse": adresse,
                                    "telephone": telephone,
                                    "condition": True
                                }
                                )
        base_de_donnees.commit()

        flash("Compte vendeur crée avec succès", "success")
        return redirect("/", 303)


@app.route('/image-repas/<int:id_repas>')
def image_repas(id_repas):
    """Sert l'image d'un repas stockée en BLOB dans la BD"""
    base_de_donnees = db.get_db()
    ligne = base_de_donnees.execute(
        "SELECT image FROM repas WHERE id_repas = :id_repas",
        {"id_repas": id_repas}
    ).fetchone()

    if ligne is None or ligne["image"] is None:
        abort(404)

    return Response(ligne["image"], mimetype="image/jpeg")


@app.route('/inscription-acheteur', methods=["GET", "POST"])
def inscription_acheteur():
    """Inscription acheteur"""
    if request.method == "GET":
        return render_template("inscription_acheteur.jinja")

    nom = request.form.get("nom", "").strip()
    prenom = request.form.get("prenom", "").strip()
    nom_utilisateur = request.form.get("nom_utilisateur", "").strip()
    adresse = request.form.get("adresse", "").strip()
    telephone = request.form.get("telephone", "").strip()
    mot_de_passe = request.form.get("mot_de_passe", "").strip()
    confirmation_mot_de_passe = request.form.get(
        "confirmation_mot_de_passe", "").strip()
    condition = request.form.get("condition", "").strip()

    classe_nom = ""
    classe_prenom = ""
    classe_nom_utilisateur = ""
    classe_adresse = ""
    classe_telephone = ""
    classe_mot_de_passe = ""
    classe_confirmation_mot_de_passe = ""
    classe_condition = ""

    message_nom_utilisateur = "Veuillez saisir un nom d'utilisateur."

    a_erreur = False

    if nom == "":
        a_erreur = True
        classe_nom = "is-invalid"
    else:
        classe_nom = "is-valid"

    if prenom == "":
        a_erreur = True
        classe_prenom = "is-invalid"
    else:
        classe_prenom = "is-valid"

    if nom_utilisateur == "":
        a_erreur = True
        classe_nom_utilisateur = "is-invalid"
        message_nom_utilisateur = "Veuillez saisir un nom d'utilisateur."
    else:
        base_de_donnees = db.get_db()
        existe_deja = base_de_donnees.execute(
            "SELECT id FROM utilisateur WHERE username = ?", (nom_utilisateur,)
        ).fetchone()
        if existe_deja is not None:
            a_erreur = True
            classe_nom_utilisateur = "is-invalid"
            message_nom_utilisateur = "Ce nom d'utilisateur existe déjà."
        else:
            classe_nom_utilisateur = "is-valid"

    if adresse == "":
        a_erreur = True
        classe_adresse = "is-invalid"

    else:
        classe_adresse = "is-valid"

    if len(telephone) != 10 or not telephone.isdigit():
        a_erreur = True
        classe_telephone = "is-invalid"
    else:
        classe_telephone = "is-valid"

    if mot_de_passe == "":
        a_erreur = True
        classe_mot_de_passe = "is-invalid"
    else:
        classe_mot_de_passe = "is-valid"

    if confirmation_mot_de_passe == "" or confirmation_mot_de_passe != mot_de_passe:
        a_erreur = True
        classe_confirmation_mot_de_passe = "is-invalid"
    else:
        classe_confirmation_mot_de_passe = "is-valid"
    if condition != "on":
        a_erreur = True
        classe_condition = "is-invalid"
    else:
        classe_condition = "is-valid"

    if a_erreur:
        return render_template("inscription_acheteur.jinja", nom=nom,
                               prenom=prenom,
                               nom_utilisateur=nom_utilisateur,
                               adresse=adresse, telephone=telephone,
                               classe_nom=classe_nom,
                               classe_prenom=classe_prenom,
                               classe_nom_utilisateur=classe_nom_utilisateur,
                               message_nom_utilisateur=message_nom_utilisateur,
                               classe_adresse=classe_adresse, classe_telephone=classe_telephone,
                               classe_mot_de_passe=classe_mot_de_passe,
                               classe_confirmation_mot_de_passe=classe_confirmation_mot_de_passe,
                               classe_condition=classe_condition)
    else:
        mot_de_passe_hache = hashlib.sha512(mot_de_passe.encode()).hexdigest()

        base_de_donnees = db.get_db()

        base_de_donnees.execute("""INSERT INTO utilisateur (username, mot_de_passe, statut)
                                VALUES (:username, :mot_de_passe, :statut)""",
                                {
                                    "username": nom_utilisateur,
                                    "mot_de_passe": mot_de_passe_hache,
                                    "statut": "acheteur"
                                }
                                )
        id_utilisateur = base_de_donnees.execute(
            "SELECT last_insert_rowid()").fetchone()[0]

        base_de_donnees.execute("""INSERT INTO acheteur (id,nom,prenom, adresse_postal,
                                telephone, condition)
                                VALUES (:id, :nom, :prenom, :adresse, :telephone, :condition)""",
                                {
                                    "id": id_utilisateur,
                                    "nom": nom,
                                    "prenom": prenom,
                                    "adresse": adresse,
                                    "telephone": telephone,
                                    "condition": True
                                }
                                )
        base_de_donnees.commit()

        flash("Compte acheteur crée avec succès", "success")
        return redirect("/", 303)


@app.route('/deconnexion')
def deconnexion():
    """Fonction deconnexion"""
    session.clear()
    return redirect('/')


@app.route('/passer-commande', methods=["POST"])
def passer_commande():
    """ Fonction pour passer une commande"""
    if "id_utilisateur" not in session:
        abort(401)

    if session["panier"]:
        cout_total = 0
        for repas in session["panier"]:
            cout_total += repas["prix"] * repas["quantite"]
        acheteur = db.get_acheteur(session["id_utilisateur"])
        if not acheteur:
            abort(401)

        if acheteur["credit"] < cout_total:
            flash("Crédit insuffisant", "danger")
            return redirect("/menu")

        id_commande = db.add_commande({
            "id_acheteur": session["id_utilisateur"],
            "statut": "attente",
            "cout_total": cout_total
        })

        if id_commande:
            vendeurs = []

            for repas in session["panier"]:
                resultat = db.commande_repas({
                    "id_commande": id_commande,
                    "id_repas": repas["id"],
                    "quantite": repas["quantite"],
                    "prix_unitaire": repas["prix"]
                })
                if not resultat:
                    break
                repas_bd = db.get_repas(repas["id"])
                if not repas_bd:
                    resultat = False
                    break

                id_vendeur = repas_bd["id_vendeur"]

                if id_vendeur not in vendeurs:
                    vendeurs.append(id_vendeur)
            if resultat:
                for id_vendeur in vendeurs:
                    resultat = db.add_commande_vendeur(id_commande, id_vendeur)

                    if not resultat:
                        break

            if resultat:
                nouv_credit = acheteur["credit"] - cout_total
                db.modif_credit(
                    session["id_utilisateur"],
                    nouv_credit
                )
                session["panier"] = []
                calculer_quantite_panier()
                flash("Commande passée avec succès.", "success" )
    return redirect("/menu")

@app.route('/supprimer', methods=["POST"])
def supprimer_profil():
    if "id_utilisateur" not in session:
        return redirect("/")

    id_utilisateur = session["id_utilisateur"]
    db.desactiver_compte(id_utilisateur)

    session.clear()
    flash("Votre compte a été désactivé.", "success")

    return redirect("/", 303)


if __name__ == "__main__":
    app.run(debug=True)

"""Gère les routes et l'affichage du vendeur."""
import hashlib
from flask import Blueprint, render_template, request, session, redirect,flash, abort,url_for,Response,jsonify
from BD import db

bp_vendeur = Blueprint('vendeur', __name__)

@bp_vendeur.route('/ajout-repas', methods=['GET', 'POST'])
def creer_repas():
    "Methode pour creer un repas"
    if "id_utilisateur" not in session:
        flash("Vous devez être connecté pour ajouter un repas.", "warning")
        return redirect("/")
    if session.get("statut") != "vendeur":
        abort(403)
    else:
        classe_titre = ""
        classe_prix = ""
        classe_description = ""
        classe_dispo = ""
        classe_photo = ""


        message_prix = ""
        message_description = ""
        message_dispo = ""
        message_photo = ""


        nom_repas = ""
        prix_repas = ""
        desc_repas = ""
        dispo = False

        valide = True
        if request.method == 'POST':
            nom_repas = request.form.get("titre", "").strip()
            prix_repas = request.form.get("prix", "").strip()
            desc_repas = request.form.get("description", "").strip()
            if request.form.get("dispo"):
                dispo = request.form.get("dispo")
            else:
                dispo = False
            photo = request.files.get("photo")

            if not nom_repas:
                classe_titre = "is-invalid"
                valide = False

            prix = None
            if not prix_repas:
                classe_prix = "is-invalid"
                message_prix = "Veuillez saisir un prix valide."
                valide = False
            else:
                prix = float(prix_repas)
                if prix < 0:
                    classe_prix = "is-invalid"
                    message_prix = "Veuillez saisir un prix valide."
                    valide = False

            if not desc_repas:
                classe_description = "is-invalid"
                message_description = "Veuillez saisir un prix valide."
                valide = False


            if not photo or photo.filename == "":
                classe_photo = "is-invalid"
                message_photo = "Veuillez sélectionner une photo."
                valide = False
            if valide:
                image_blob = photo.read()
                repas_a_ajouter = {
                    "nom": nom_repas,
                    "prix": prix,
                    "description": desc_repas,
                    "disponibilite": dispo,
                    "image" : image_blob,
                    "id_vendeur": session["id_utilisateur"]
                    }

                condition = db.add_repas(repas_a_ajouter)
                if condition is True:
                    flash("Repas créé avec succès", "success")
                    return render_template('vendeur/page_vendeur.jinja')

        return render_template('vendeur/ajout-repas.jinja', classe_titre=classe_titre,
            classe_prix=classe_prix,
            classe_description=classe_description,
            classe_dispo=classe_dispo,
            classe_photo=classe_photo,
            message_prix=message_prix,
            message_description=message_description,
            message_dispo=message_dispo,
            message_photo=message_photo,
            nom_repas=nom_repas,
            prix_repas = prix_repas,
            desc_repas=desc_repas,
            dispo=dispo
            )


def obtenir_profil(id_utilisateur):
    """ Methode pour obtenir un profil"""
    base_de_donnees = db.get_db()

    utilisateur = base_de_donnees.execute(
        """
        SELECT utilisateur.username,
               vendeur.nom_restaurant,
               vendeur.telephone,
               vendeur.adresse_postale
        FROM utilisateur
        JOIN vendeur ON utilisateur.id = vendeur.id
        WHERE utilisateur.id = ?
        """,
        (id_utilisateur,)
    ).fetchone()

    return utilisateur

@bp_vendeur.route('/profil')
def profil():
    """ Methode pour un profil"""
    if "id_utilisateur" not in session:
        return redirect("/")
    id_utilisateur = session["id_utilisateur"]
    utilisateur = obtenir_profil(id_utilisateur)

    if utilisateur is None:
        session.clear()
        return redirect("/")

    repas = db.obtenir_mes_repas(id_utilisateur)

    return render_template("vendeur/profil.jinja", utilisateur=utilisateur,repas=repas)

@bp_vendeur.route('/profil/modifier', methods=["GET", "POST"])
def modifier_profil():
    """ Methode pour modifier un profil"""
    if "id_utilisateur" not in session:
        return redirect("/")

    if session.get("statut") != "vendeur":
        abort(403)

    id_utilisateur = session["id_utilisateur"]
    utilisateur = obtenir_profil(id_utilisateur)

    if utilisateur is None:
        session.clear()
        return redirect("/")

    if request.method == "GET":
        return render_template(
            "vendeur/modifier_profil.jinja",
            utilisateur=utilisateur
        )

    nom_utilisateur = request.form.get("nom_utilisateur", "").strip()
    nom_restaurant = request.form.get("nom_restaurant", "").strip()
    telephone = request.form.get("telephone", "").strip()
    adresse = request.form.get("adresse", "").strip()
    nouveau_mdp = request.form.get("nouveau_mdp", "")
    confirmation_mdp = request.form.get("confirmation_mdp", "")

    classe_nom_utilisateur = ""
    classe_nom = ""
    classe_telephone = ""
    classe_adresse = ""
    classe_mdp = ""
    message_mdp = ""

    message_nom_utilisateur = ""
    a_erreur = False

    if nom_utilisateur == "":
        classe_nom_utilisateur = "is-invalid"
        message_nom_utilisateur = "Veuillez saisir un nom d'utilisateur."
        a_erreur = True
    else:
        base_de_donnees = db.get_db()

        utilisateur_existant = base_de_donnees.execute(
            """
            SELECT id
            FROM utilisateur
            WHERE username = ? AND id != ?
            """,
            (nom_utilisateur, id_utilisateur)
        ).fetchone()

        if utilisateur_existant is not None:
            classe_nom_utilisateur = "is-invalid"
            message_nom_utilisateur = "Ce nom d'utilisateur existe déjà."
            a_erreur = True
        else:
            classe_nom_utilisateur = "is-valid"

    if nom_restaurant == "":
        classe_nom = "is-invalid"
        a_erreur = True
    else:
        classe_nom = "is-valid"

    if len(telephone) != 10 or not telephone.isdigit():
        classe_telephone = "is-invalid"
        a_erreur = True
    else:
        classe_telephone = "is-valid"

    if adresse == "":
        classe_adresse = "is-invalid"
        a_erreur = True
    else:
        classe_adresse = "is-valid"

    if nouveau_mdp != "" or confirmation_mdp != "":
        if nouveau_mdp != confirmation_mdp:
            a_erreur = True
            classe_mdp = "is-invalid"
            message_mdp = "Les mots de passe ne correspondent pas."
        else:
            classe_mdp = "is-valid"

    if a_erreur:
        utilisateur = dict(utilisateur)
        utilisateur["username"] = nom_utilisateur
        utilisateur["nom_restaurant"] = nom_restaurant
        utilisateur["telephone"] = telephone
        utilisateur["adresse_postale"] = adresse

        return render_template(
            "vendeur/modifier_profil.jinja",
            utilisateur=utilisateur,
            classe_nom_utilisateur=classe_nom_utilisateur,
            classe_nom=classe_nom,
            classe_telephone=classe_telephone,
            classe_adresse=classe_adresse,
            message_nom_utilisateur=message_nom_utilisateur,
            classe_mdp=classe_mdp,
            message_mdp=message_mdp)

    base_de_donnees = db.get_db()

    base_de_donnees.execute(
        """
        UPDATE utilisateur
        SET username = ?
        WHERE id = ?
        """,
        (nom_utilisateur, id_utilisateur)
    )

    base_de_donnees.execute(
        """
        UPDATE vendeur
        SET nom_restaurant = ?, telephone = ?, adresse_postale = ?
        WHERE id = ?
        """,
        (nom_restaurant, telephone, adresse, id_utilisateur)
    )
    if nouveau_mdp != "":
        mdp_hache = hashlib.sha512(nouveau_mdp.encode()).hexdigest()
        base_de_donnees.execute(
            """
            UPDATE utilisateur
            SET mot_de_passe = ?
            WHERE id = ?
            """,
            (mdp_hache, id_utilisateur)
        )

    base_de_donnees.commit()

    session["username"] = nom_utilisateur

    flash("Profil modifié avec succès.", "success")

    return redirect(url_for("vendeur.profil"), 303)




@bp_vendeur.route('/repas/<int:id_repas>/image')
def image_repas(id_repas):
    """ Methode pour obtenir l'image du repas"""
    if "id_utilisateur" not in session:
        abort(403)

    if session.get("statut") == "vendeur":
        id_vendeur = session["id_utilisateur"]
        repas = db.obtenir_repas(id_repas, id_vendeur)
    else:
        repas = db.obtenir_repas_par_id(id_repas)

    if repas is None or repas["image"] is None:
        abort(404)

    image = bytes(repas["image"])
    type_image = None
    if image.startswith(b"\x89PNG\r\n\x1a\n"):
        type_image = "image/png"
    elif image.startswith(b"\xff\xd8\xff"):
        type_image = "image/jpeg"
    elif image.startswith(b"RIFF") and image[8:12] == b"WEBP":
        type_image = "image/webp"
    else:
        abort(404)

    return Response(image, mimetype=type_image)


@bp_vendeur.route('/profil/repas/<int:id_repas>/disponibilite', methods=['POST'])
def changer_disponibilite(id_repas):
    """ Methode pour changer la disponibilite du repas"""
    if "id_utilisateur" not in session:
        return redirect("/")

    id_vendeur = session["id_utilisateur"]

    repas = db.obtenir_repas(id_repas, id_vendeur)

    if repas is None:
        abort(404)

    if repas["disponibilite"] == "on":
        disponibilite = "off"
    else:
        disponibilite = "on"

    db.modifier_disponibilite(id_repas, id_vendeur, disponibilite)

    return redirect(url_for('vendeur.profil'))


@bp_vendeur.route('/profil/repas/<int:id_repas>/supprimer', methods=['POST'])
def supprimer_mon_repas(id_repas):
    """ Methode pour supprimer un repas"""
    if "id_utilisateur" not in session:
        return redirect("/")

    id_vendeur = session["id_utilisateur"]

    repas = db.obtenir_repas(id_repas, id_vendeur)

    if repas is None:
        abort(404)

    db.supprimer_repas(id_repas, id_vendeur)

    flash("Le repas a été supprimé.", "success")

    return redirect(url_for('vendeur.profil'))


@bp_vendeur.route('/modifier-repas/<int:id_repas>', methods=['GET', 'POST'])
def modifier_repas(id_repas):
    """ Methode pour modifier un repas"""
    if "id_utilisateur" not in session:
        flash("Vous devez être connecté.", "warning")
        return redirect("/")
    if session.get("statut") != "vendeur":
        abort(403)

    repas = db.obtenir_repas(id_repas, session["id_utilisateur"])
    if repas is None:
        abort(404)

    classe_titre = ""
    classe_prix = ""
    classe_description = ""
    message_prix = ""

    # Au premier affichage, le formulaire contient les valeurs actuelles
    nom_repas = repas["nom"]
    prix_repas = repas["prix"]
    desc_repas = repas["description"]
    dispo = str(repas["disponibilite"]).lower() in ["1", "true", "on"]

    if request.method == 'POST':
        valide = True
        nom_repas = request.form.get("titre", "").strip()
        prix_repas = request.form.get("prix", "").strip()
        desc_repas = request.form.get("description", "").strip()
        dispo = request.form.get("dispo") is not None
        photo = request.files.get("photo")

        if not nom_repas:
            classe_titre = "is-invalid"
            valide = False

        prix = None
        if not prix_repas:
            classe_prix = "is-invalid"
            message_prix = "Veuillez saisir un prix valide."
            valide = False
        else:
            prix = float(prix_repas)
            if prix < 0:
                classe_prix = "is-invalid"
                message_prix = "Veuillez saisir un prix valide."
                valide = False

        if not desc_repas:
            classe_description = "is-invalid"
            valide = False

        if valide:
            image_blob = None
            if photo and photo.filename != "":
                image_blob = photo.read()

            repas_modifie = {
                "id_repas": id_repas,
                "nom": nom_repas,
                "prix": prix,
                "description": desc_repas,
                "disponibilite": dispo,
                "image": image_blob,
                "id_vendeur": session["id_utilisateur"]
            }

            if db.modifier_repas(repas_modifie):
                flash("Repas modifié avec succès", "success")
                return redirect(url_for("vendeur.profil"))
            flash("Erreur lors de la modification.", "danger")

    return render_template('vendeur/ajout-repas.jinja',
        modification=True,
        classe_titre=classe_titre,
        classe_prix=classe_prix,
        classe_description=classe_description,
        classe_photo="",
        message_prix=message_prix,
        message_photo="",
        nom_repas=nom_repas,
        prix_repas=prix_repas,
        desc_repas=desc_repas,
        dispo=dispo)

def preparer_commandes_vendeur(lignes):
    """Methode qui regroupe les repas par commande pour chaque tableau."""
    commandes = {}

    for ligne in lignes:
        id_commande = ligne["id_commande"]

        if id_commande not in commandes:
            commandes[id_commande] = {
                "id_commande": id_commande,
                "numero_commande": ligne["numero_commande"],
                "nom_acheteur": ligne["nom_acheteur"],
                "statut": ligne["statut"],
                "repas": []
            }

        commandes[id_commande]["repas"].append({
            "nom": ligne["nom"],
            "quantite": ligne["quantite"]
        })

    return list(commandes.values())

@bp_vendeur.route('', methods=["GET"])
def afficher_commandes():
    """Methode qui permets d'afficher les commandes sur la page du vendeur """
    if "id_utilisateur" not in session:
        abort(401)

    if session.get("statut") != "vendeur":
        abort(403)

    lignes = db.obtenir_commandes_vendeur(session["id_utilisateur"])

    commandes = preparer_commandes_vendeur(lignes)

    commandes_attente = []
    commandes_cours = []
    commandes_terminees = []

    for commande in commandes:
        if commande["statut"] == "attente":
            commandes_attente.append(commande)

        elif commande["statut"] == "cours":
            commandes_cours.append(commande)

        elif commande["statut"] == "terminer":
            commandes_terminees.append(commande)

    return render_template(
        "vendeur/page_vendeur.jinja",
        commandes_attente=commandes_attente,
        commandes_cours=commandes_cours,
        commandes_terminees=commandes_terminees
    )

@bp_vendeur.route('/commande/statut', methods=["POST"])
def modifier_statut_commande():
    """Modifie le statut d'une commande déplacée dans le Kanban."""
    if "id_utilisateur" not in session or session.get("statut") != "vendeur":
        return jsonify({"succes": False, "message": "Accès refusé"}), 401

    id_commande = request.form.get("id_commande")
    statut = request.form.get("statut")

    if not id_commande or statut not in ["attente", "cours", "terminer"]:
        return jsonify({"succes": False, "message": "Informations invalides"}), 400

    try:
        id_commande = int(id_commande)
    except ValueError:
        return jsonify({"succes": False, "message": "Commande invalide"}), 400

    resultat = db.modifier_statut_commande(
        id_commande,
        session["id_utilisateur"],
        statut
    )

    if not resultat:
        return jsonify({"succes": False, "message": "Modification impossible"}), 400

    return jsonify({"succes": True})

/**
 * Recupère et active le deplacement de toutes les commandes
 */

/* global envoyerRequeteAjax */

"use strict";

const colonnes = document.querySelectorAll(".kanban-zone");
const zoneAttente = document.getElementById("repas-a-realiser");
const pointNouvelle = document.getElementById("point-nouvelle-commande");

colonnes.forEach(function (colonne) {

    new Sortable(colonne, {
        group: "commandes",
        animation: 150,
        draggable: ".kanban-carte",

        onEnd: async function (evenement) {

            document.getElementById("compteur-attente").textContent =
                document.querySelectorAll("#repas-a-realiser .kanban-carte").length;

            document.getElementById("compteur-cours").textContent =
                document.querySelectorAll("#repas-en-cours .kanban-carte").length;

            document.getElementById("compteur-terminer").textContent =
                document.querySelectorAll("#repas-prets .kanban-carte").length;

            try {
                await envoyerRequeteAjax(
                    "/vendeur/commande/statut",
                    "POST",
                    {
                        id_commande: evenement.item.dataset.idCommande,
                        statut: evenement.to.dataset.statut
                    }
                );
            } catch (erreur) {
                console.log("Erreur lors de la modification du statut :", erreur);
                location.reload();
            }

        }
    });

});

async function verifierNouvellesCommandes() {
    if (document.hidden) {
        return;
    }

    try {
        const reponse = await fetch(location.href);
        const page = new DOMParser().parseFromString(await reponse.text(), "text/html");
        let ajoutees = 0;

        page.querySelectorAll("#repas-a-realiser .kanban-carte").forEach(function (carte) {
            const id = carte.dataset.idCommande;
            if (!document.querySelector(`.kanban-carte[data-id-commande="${id}"]`)) {
                zoneAttente.prepend(carte);
                ajoutees++;
            }
        });

        if (ajoutees > 0) {
            document.getElementById("compteur-attente").textContent =
                document.querySelectorAll("#repas-a-realiser .kanban-carte").length;
            pointNouvelle.classList.remove("d-none");
        }
    } catch (erreur) {
        console.log("Erreur lors de la vérification :", erreur);
    }
}

zoneAttente.closest(".card").addEventListener("mouseenter", function () {
    pointNouvelle.classList.add("d-none");
});

setInterval(verifierNouvellesCommandes, 5000);
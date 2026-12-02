/**
 * Met à jour automatiquement l'historique des commandes de l'acheteur
 */

"use strict";

const historique = document.getElementById("historique-commandes");

async function rafraichirHistorique() {
    if (document.hidden || document.querySelector(".modal.show")) {
        return;
    }

    const reponse = await fetch(location.href);
    const page = new DOMParser().parseFromString(await reponse.text(), "text/html");
    const nouveau = page.getElementById("historique-commandes")?.innerHTML;

    if (nouveau && nouveau !== historique.innerHTML) {
        historique.innerHTML = nouveau;
    }
}

setInterval(rafraichirHistorique, 5000);
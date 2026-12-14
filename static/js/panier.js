"use strict";


if (ouvrirPanier) {
    const boutonPanier = document.getElementById("boutonPanier");

    if (boutonPanier) {
        boutonPanier.click();
    }
}

document.querySelectorAll("button[data-action]").forEach(bouton =>{
    bouton.addEventListener("click", async function () {
        const idRepas = this.dataset.id;
        const action = this.dataset.action;

        const reponse = await fetch(`/modifier-quantite/${idRepas}`,{
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({action: action})
        });
        const donnees = await reponse.json();

        document.getElementById("quantite-panier").textContent = 
            donnees.quantite_panier;

        document.getElementById("cout-total").textContent = donnees.cout;

        const repas = donnees.panier.find(repas => repas.id == idRepas);

        const carte = document.getElementById(`repas-${idRepas}`)
        if(repas){
            carte.querySelector("p[data-id]").textContent = repas.quantite;
        } else{
            carte.remove()
        }
    })
})
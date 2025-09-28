import sqlite3


def relance():
    conn = sqlite3.connect('LCER2.db')
    cur = conn.cursor()
    cur.execute('SELECT * FROM Client WHERE debit <> 0.0')
    conn.commit()
    liste = cur.fetchall()
    cur.close()
    conn.close()

    for client in liste:
        print(f"{client[1]} a une dette de {client[4]} €")

def analyse():
    conn = sqlite3.connect('LCER2.db')
    cur = conn.cursor()
    cur.execute('SELECT SUM(p.prix) FROM Achat AS a JOIN Produit AS p ON a.idp = p.idp')
    conn.commit()
    at = cur.fetchall()
    print(f"Chiffre d'affaire total: {at}€")
    nc= input("Entrez le nom du client pour oternir son total d'achats ")
    cur.execute('SELECT idc FROM Client WHERE nom=?',(nc,))
    ncp=cur.fetchone()
    if ncp is None:
        print(f"Aucun client trouvé avec le nom {nc}.")
        cur.close()
        conn.close()
        return
    idc= ncp[0]
    cur.execute('SELECT SUM(p.prix) AS somme_achat, COUNT(*) AS nb_client FROM Achat AS a JOIN Produit AS p ON a.idp= p.idp WHERE a.idc= ?',(idc,))
    somme, nb = cur.fetchone()
    print (f"Le CLient '{nc}' a pour somme d'achat : {somme}€ et un nombre de produit achetés de : {nb}")
    cur.close()
    conn.close()

def expedition():
    conn = sqlite3.connect('LCER2.db')
    cur = conn.cursor()
    cur.execute('SELECT a.ida, a.idp,p.stock FROM Achat AS a JOIN Produit AS p ON a.idp= p.idp WHERE a.expedie = "non" ORDER BY a.ida ASC')
    conn.commit()
    achat = cur.fetchone()
    if achat is None :
        print('Aucun achat à expédier')
    else:
        ida, idp, stock = achat 
        if stock ==0:
            print(f"Impossible d'expedier le produit {ida}: stock du pruduit épuisé.")
        else:
            cur.execute('UPDATE Produit SET stock= stock -1 WHERE idp = ?', (idp,))
            cur.execute('UPDATE Achat SET expedie = "oui" WHERE ida = ?', (ida,))
            conn.commit()
            print(f"L'achat {ida} a été expédié !")
    cur.close()
    conn.close()


def achat():
    conn = sqlite3.connect('LCER2.db')
    cur = conn.cursor()
    nom_c=input("Nom de client : ").strip()
    cur.execute("SELECT idc FROM Client WHERE nom= ?", (nom_c,))
    ncp= cur.fetchone()
    if ncp is None:
        print(f"Aucun client troouvé avec le nom : '{nom_c}'.") 
        return 
    idc=ncp[0]
    print("Produit disponibles :")
    cur.execute("SELECT idp, nom, prix, stock FROM Produit")
    for idp, nom, prix, stock in cur.fetchall():
        print(f"-id {idp} : {nom},{prix} € (stock : {stock})")
    try:
        idp_ch = int(input("Entrez l'id du produit que vous voulez acheter : "))
    except ValueError:
        print("Entrée invalide.")
        cur.close()
        conn.close()
        return
    cur.execute("SELECT prix, stock FROM Produit WHERE idp = ?", (idp_ch,))
    prod = cur.fetchone()
    if prod is None:
        print(f"Aucun produit trouvé avec l'id {idp_ch}.")
        cur.close()
        conn.close()
        return
    prix, stock = prod
    if stock == 0 :
        print(f"Stock épuisé pour ce produit !")
        return
    cur.execute("INSERT INTO Achat (idp, idc, expedie) VALUES (?, ?, 'non')", (idp_ch, idc))
    cur.execute("UPDATE Client SET debit = debit + ? WHERE idc = ?", (prix, idc))
    conn.commit()
    print(f"Achat validé : Le client {nom_c} a acheté le produit {idp_ch} ({prix} €). Débit mis à jour.")
    cur.close()
    conn.close()



def paiement():
    conn = sqlite3.connect('LCER2.db')
    cur = conn.cursor()
    nom_c = input("Nom du client : ").strip()
    cur.execute("SELECT idc, debit FROM Client WHERE nom = ?", (nom_c,))
    c = cur.fetchone()
    if c is None:
        print(f" Aucun client trouvé avec le nom '{nom_c}'.")
        cur.close()
        conn.close()
        return
    idc, debit = c
    print(f"Débit actuel de {nom_c} : {debit} €")
    try:
        montant = float(input("Montant du paiement : "))
    except ValueError:
        print("Montant invalide !")
        cur.close()
        conn.close()
        return
    if montant > debit:
        print("Le montant du paiement ne peut pas dépasser le débit !")
        cur.close()
        conn.close()
        return
    n_debit = debit - montant
    cur.execute("UPDATE Client SET debit = ? WHERE idc = ?", (n_debit, idc))
    conn.commit()
    print(f"Paiement de {montant} € effectué. Nouveau débit : {n_debit} €.")
    cur.close()
    conn.close()

def menu():
    while True:
        print("""\
------------------------------------------
Bienvenue chez LCER
Entrez un entier :
  0 : Sortir du menu et du programme
Menu dirigeant :
  1 : Relance pour le paiement d'un débit
  2 : Analyse des ventes
  3 : Expédition d'un achat
Menu clients :
  4 : Achat d'un produit
  5 : Paiement du débit
------------------------------------------
""")
        n = int(input('Entrez votre choix : '))
        if n == 0:
            return
        elif n == 1:
            relance()
        elif n == 2:
            analyse()
        elif n == 3:
            expedition()
        elif n == 4:
            achat()
        elif n == 5:
            paiement()
        else:
            print('Choix non disponible')

menu()
#########################################################################################

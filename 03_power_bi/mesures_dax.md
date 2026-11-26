# Mesures DAX et colonnes calculées — Power BI (phase 3)

Modèle : `fact_compte` (grain = 1 compte) au centre ; dimensions `dim_client`, `dim_categorie_compte`, `dim_devise`, `dim_motif_cloture`, `dim_produit`, `dim_date` ; `dim_client` relié à `dim_secteur`, `dim_ligne_metier`, `dim_agence`. Mode de stockage : Importer (connexion PostgreSQL, base `churn_dwh`, schéma `dwh` uniquement).

Relations (plusieurs-à-un, filtre dans le sens dimension -> fait) :
`fact_compte[client_key]` -> `dim_client[client_key]`, idem `categorie_key`, `devise_key`, `produit_key`, `motif_key` ;
`fact_compte[date_ouverture_key]` -> `dim_date[date_key]` (**active**) ;
`fact_compte[date_cloture_key]` -> `dim_date[date_key]` (**inactive**, activée par `USERELATIONSHIP`) ;
`dim_client[secteur_key]`, `[lob_key]`, `[agence_key]` -> dimensions correspondantes.

Règles de création dans Power BI Desktop : une **colonne** se crée par clic droit sur la table > *Nouvelle colonne* ; une **mesure** par clic droit sur la table > *Nouvelle mesure*. Une mesure ne peut pas référencer directement une colonne sans agrégation. Créer d'abord les objets dont les autres dépendent (ordre ci-dessous).

## Colonnes calculées (table `dim_client`)

```dax
Age approx =
IF ( NOT ISBLANK ( dim_client[birth_period] ), 2024 - dim_client[birth_period] )
```
```dax
Tranche age =
SWITCH (
    TRUE (),
    ISBLANK ( dim_client[Age approx] ), "Inconnu",
    dim_client[Age approx] < 25, "< 25",
    dim_client[Age approx] < 35, "25-34",
    dim_client[Age approx] < 45, "35-44",
    dim_client[Age approx] < 55, "45-54",
    dim_client[Age approx] < 65, "55-64",
    "65+"
)
```
```dax
Tranche age ordre =
SWITCH (
    TRUE (),
    ISBLANK ( dim_client[Age approx] ), 7,
    dim_client[Age approx] < 25, 1,
    dim_client[Age approx] < 35, 2,
    dim_client[Age approx] < 45, 3,
    dim_client[Age approx] < 55, 4,
    dim_client[Age approx] < 65, 5,
    6
)
```
`Tranche age` est ensuite triée par `Tranche age ordre` (Outils de colonne > Trier par colonne), sinon l'ordre est alphabétique.

```dax
Anciennete client (ans) =
IF (
    NOT ISBLANK ( dim_client[cust_opening_date] ),
    DATEDIFF ( dim_client[cust_opening_date], DATE ( 2024, 2, 19 ), YEAR )
)
```
`birth_period` est un début de tranche de 5 ans (l'âge est donc approximatif). La date de référence 2024-02-19 est la dernière date d'ouverture/clôture de compte du jeu de données.

## Mesures de volume (table `fact_compte`, sauf mention)

```dax
Nb comptes = COUNTROWS ( fact_compte )
```
```dax
Nb comptes clos = CALCULATE ( COUNTROWS ( fact_compte ), fact_compte[churn] = 1 )
```
```dax
Nb clients avec compte = DISTINCTCOUNT ( fact_compte[client_key] )
```
Se filtre avec les segments produit/devise (contrairement aux mesures de `dim_client`).

Table `dim_client` :
```dax
Nb clients = COUNTROWS ( dim_client )
```
```dax
Nb clients sans compte =
CALCULATE ( COUNTROWS ( dim_client ), dim_client[a_un_compte] = FALSE () )
```
`Nb clients` et `Nb clients sans compte` ne réagissent pas aux segments produit/devise : un client sans compte n'a ni produit ni devise.

## Taux de churn (attention au grain)

```dax
Taux churn compte = DIVIDE ( [Nb comptes clos], [Nb comptes] )
```
Format pourcentage. Grain = compte. Valeur de contrôle sur l'ensemble : 148 215 / 410 309 = 36,12 %.

```dax
Nb clients churn =
CALCULATE ( DISTINCTCOUNT ( fact_compte[client_key] ), fact_compte[churn] = 1 )
```
```dax
Taux churn client = DIVIDE ( [Nb clients churn], [Nb clients avec compte] )
```
Format pourcentage. Un client est « churné » s'il a au moins un compte clos. Grain = client avec compte. Ne pas diviser par `Nb clients` : les clients sans compte ne peuvent pas churner.

## Indicateurs de valeur et d'ancienneté

```dax
Solde moyen (comptes actifs) =
CALCULATE ( AVERAGE ( fact_compte[solde] ), fact_compte[churn] = 0 )
```
Le solde est vide pour 67,8 % des comptes clos : la moyenne n'est fiable que sur les comptes actifs. Ne pas l'utiliser comme variable explicative du churn (fuite de cible).

Table `fact_compte` :
```dax
Montant moyen = AVERAGE ( fact_compte[montant] )
```
Table `dim_client` :
```dax
Salaire moyen = AVERAGE ( dim_client[salary] )
```
```dax
Anciennete moyenne (ans) = AVERAGE ( dim_client[Anciennete client (ans)] )
```

## Évolution dans le temps

```dax
Clotures par periode =
CALCULATE (
    COUNTROWS ( fact_compte ),
    fact_compte[churn] = 1,
    USERELATIONSHIP ( fact_compte[date_cloture_key], dim_date[date_key] )
)
```
À utiliser avec `dim_date[annee]`, `[mois]` ou `[lundi_semaine]` en axe.

```dax
Ouvertures par periode =
CALCULATE (
    COUNTROWS ( fact_compte ),
    NOT ISBLANK ( fact_compte[date_ouverture_key] )
)
```
La date d'ouverture de compte est vide pour 67,8 % des comptes clos : ne pas en déduire un taux de churn par cohorte d'ouverture.

## Pages du rapport (captures dans `captures/`, sans ligne client)

| Page | Contenu |
|---|---|
| **HOME** | Titre du projet, navigation entre pages |
| **Vue d'ensemble** | Cartes (Nb clients churn, Nb comptes, Nb comptes clos, Nb clients sans compte, Taux churn compte) ; courbe `Clotures par periode` par mois et par année ; barres `Nb comptes clos` par `product_line` avec **drill-down** vers `product_group` ; segments produit, période, devise |
| **Analyse du churn** | `Taux churn compte` par ancienneté du client, par `Tranche age`, par ligne de produit ; segments produit et devise ; infobulle de page |
| **Segmentation client** | `Nb clients avec compte` par `nature_client` ; tableau de profil (`Nb clients`, `Salaire moyen`, `Anciennete moyenne (ans)`, `Taux churn client`) ; `Taux churn client` par `score_kyc` ; segment nature client et ancienneté |
| **Tooltip** (masquée) | Infobulle de page : `Nb comptes` et `Taux churn compte` |

Navigation (boutons), segments, infobulles de page et drill-down sont en place. Le `.pbix` est remis aux tuteurs hors GitHub.

## Constats à vérifier en phase 4

- Plus des trois quarts des comptes clos n'ont pas de produit renseigné (`SANS_PRODUIT`) : `product_line` et `product_group` sont à traiter comme variables à risque de fuite de cible et comparées par ablation.
- Les clôtures sont très concentrées dans le temps (quelques semaines concentrent la moitié des clôtures) : à traiter dans l'analyse de la série temporelle.

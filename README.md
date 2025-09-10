# FLORIA

Bienvenue dans le projet **FLORIA**, un service déployé sur Argo. Ce service permet de d'inférer nos modèles FLORIA ML de manière journalière selon un cron workflow démarré sur ADONIS intégration.

## Table des matières

- [Fonctionnalités](#fonctionnalités)
- [Prérequis](#prérequis)
- [Installation](#installation)
- [Déploiement](#déploiement)
- [Utilisation](#utilisation)
- [Mise à Disposition](#mise-à-disposition)

## Fonctionnalités

- [Fonctionnalité 1] : [Data Calculations](./Docker_files/additional_calculations)
- [Fonctionnalité 2] : [Machine Learning inferences](./Docker_files/inference_ml)
- [Fonctionnalité 3] : [Tile Selection](./Docker_files/select_tiles)
- [Fonctionnalité 4] : [Output Agregation](./Docker_files/merge)

## Prérequis

Avant de commencer, assurez-vous d'avoir installé les outils nécessaires et d'avoir accès aux services suivants :

- [Docker](https://www.docker.com/)
- [curl]/[wget]
- Accès SSO K8s intégration : [Argo](http://argo.floria.datavalo-services.local/) and [S3 Storage](http://minio-console.floria.datavalo-services.local/)
- Accès Dhemeter : [GitLab](https://gitlab.thalesdigital.io/tec-center-datavalo-ia/datavalo/services-techniques/agregateur/agregateur-de-donnees-environnementales.git)
- Acces JFrog : [Artifactory](https://artifactory.thalesdigital.io/ui/repos/tree/General/private-docker-aes-datavalo/floria)
- Acces ADONIS GCP : ...

## Installation

Clonez le dépôt sur votre machine locale :

```git clone https://gitlab.thalesdigital.io/tec-center-datavalo-ia/datavalo/services-techniques/sco-floria.git```

### Installation via Makefile Instructions

#### 1. `make build`
- **Purpose**: Cette commande construit les images Docker définies dans le `Makefile`.
- **Utilisation**: Exécutez `make build` dans votre terminal pour créer les images `additional_calculations_image` et `inference_ml_image`.

#### 2. `make clean`
- **But**: Supprime les images Docker construites localement pour libérer de l'espace.
- **Utilisation**: Exécutez `make clean` pour retirer les images `additional_calculations_image` et `inference_ml_image` de votre système local. Cette commande ne générera pas d'erreur si les images ne sont pas présentes.

## Déploiement

#### 1. `make tag`
- **But**: Cette commande tague les images Docker construites avec le nom de la registry spécifiée.
- **Utilisation**: Exécutez `make tag` après avoir construit les images. Cela ajoutera le préfixe de votre registry à chaque image.

#### 2. `make push`
- **But**: Pousse les images Docker taguées vers le registre spécifié.
- **Utilisation**: Exécutez `make push` après avoir tagué les images pour les envoyer dans votre registry Docker. Assurez-vous d'être connecté à la registry avant d'exécuter cette commande.

#### 3. (optionnal) `make all`
- **But**: Cette commande exécute les étapes de construction, de tag et de poussée en une seule commande.
- **Utilisation**: Exécutez `make all` pour automatiser le processus complet de création, de tag et de déploiement des images Docker.

## Utilisation

- Une fois les images construites, on peut appliquer le workflow : [FLORIA](argo_workflows/floria.yml)
- Celui-ci est instancié de manière journalière par : [DAILY](argo_workflows/daily_floria.yml)
- Ces workflows sont instanciés depuis Argo intégration : [Argo](http://argo.floria.datavalo-services.local/)
- Les sorties peuvent être récupérées depuis minio S3 intégration : [S3 Storage](http://minio-console.floria.datavalo-services.local/)
- Les sorties FLORIA peuvent être utilisées et visualisées au travers du notebook suivant instancié dans un environnement jupyter : [PLOTS](notebooks/floria_plots.ipynb)

## Mise à Disposition

Afin de mettre à disposition les résultats sur ADONIS : il faudra pousser notre image cartographique via `curl/wget` ou via `notebooks` en utilisant l'adresse de stockage des données sur la plateforme Adonis GCP : [PLOTS](notebooks/floria_plots.ipynb)


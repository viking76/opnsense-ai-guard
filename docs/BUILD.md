# Contraintes de build

## Périmètre

Ces contraintes concernent uniquement les scripts utilisés pour construire l’ISO. Elles ne concernent pas le fonctionnement du pare-feu, de Suricata ou de l’IA une fois le système installé.

## Point d’entrée unique

- Le build doit disposer d’un script master unique.
- Le langage Rust est privilégié pour ce master et pour les nouveaux scripts de build.
- Nom provisoire de l’interface : `oag-build`.
- Le master doit lancer les autres scripts de build dans l’ordre nécessaire.
- L’utilisateur ne doit pas appeler directement les scripts internes.

## Commandes principales

- construction de l’ISO ;
- exécution des tests ;
- vérification des artefacts ;
- nettoyage des fichiers de build.

## Exigences

- lire un manifeste décrivant les versions, les dépendances, les options et la cible x86_64 ;
- orchestrer les étapes de configuration, compilation, intégration, assemblage, test et vérification ;
- fournir des journaux et des codes d’erreur explicites ;
- s’arrêter proprement en cas d’échec ;
- garantir un build reproductible avec les mêmes entrées et les mêmes versions.

## Réutilisation des scripts existants

Les scripts shell ou Perl existants d’OPNsense ou de FreeBSD peuvent être réutilisés s’ils sont encapsulés par le master build. Rust est privilégié pour les nouveaux scripts et utilitaires de build.

## Points à confirmer

- système de la machine de build ;
- nom définitif de l’interface master ;
- version d’OPNsense à figer ;
- stratégie de mise à jour de l’ISO personnalisée.

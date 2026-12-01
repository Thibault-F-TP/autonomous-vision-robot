**Carte Raspberry**

**1.Configuration**

Selon le tutoriel donné dans le forum : https://discourse.r2.enst.fr/t/procedure-dinstallation-de-los-sur-la-raspberry-pi/646.

- OS : Raspberry Pi OS Lite 64bits

- Username : raspberry

- Password : raspberry

Connexion au SSH grâce à un mot de passe.

Ajout de la clé SSH du PC sur la carte afin d'éviter de rentrer le mot de passe à chaque utilisation :

*ssh-copy-id raspberry@192.168.0.100*

Connexion à la clé SSH avec : 

*ssh raspberry@robotpi-61*

**2.Connexion au Wi-Fi de l'école**

Des problèmes sont survenus lorsque l'on essayait de connecter la carte au Wi-Fi sans connexion filaire au routeur.

Ajouter le fichier de certificat tp-2021.bem dans /home/raspberry/.

*nmtui*

Edit a connection > Wi-Fi "Edit" 

ssid : Campus-Telecom

Security : WPA2 Entreprise

Authentification : TTLS

Anonymous Identity : robotpi-XY.enst.fr

2nd phase authentification : PAP

Username : robotpi-XY.enst.fr

Password : <mettre le mot passe reçu par mail>

CA Certificat : <chemin>/tp-2021.pem


Attention aux priorités de connexion : la carte peut garder deux réseaux prioritaires, il faut donc penser à désactiver la connexion prioritaire au routeur.

**3.Mettre la Raspberry à l'heure**

Dans la Raspberry :

*sudo nano /etc/systemd/timesyncd.conf*

Décommenter la ligne NTP et ajouter le serveur de l'école, on doit avoir :

[Time]

NTP=ntp.enst.fr

FallbackNTP=0.debian.pool.ntp.org 1.debian.pool.ntp.org 2.debian.pool.ntp.org 3.debian.pool.ntp.org

*sudo systemctl enable systemd-timesyncd.service*

*sudo systemctl start systemd-timesyncd.service*

Vérifier l'heure avec :

*timedatectl*

**4.Connexion au dépôt Git**

Création d'un token d'accès de projet de scope read_repository (pull only).

Doc : https://docs.gitlab.com/user/project/settings/project_access_tokens/

Clonage du projet avec un username non vide et le token comme mot de passe.

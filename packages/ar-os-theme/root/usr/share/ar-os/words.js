// SPDX-License-Identifier: GPL-3.0-or-later
// The words of the menu bar, dock, search, login screen and installer slides. English is the key;
// after it come Dutch, German, Spanish and French.
.pragma library

var order = ["nl", "de", "es", "fr"]
var table = {
    "Date and time settings…": ["Instellingen voor datum en tijd…", "Einstellungen für Datum und Uhrzeit…", "Ajustes de fecha y hora…", "Réglages de la date et de l’heure…"],
    "Previous month": ["Vorige maand", "Voriger Monat", "Mes anterior", "Mois précédent"],
    "Next month": ["Volgende maand", "Nächster Monat", "Mes siguiente", "Mois suivant"],
    "About This Computer": ["Over deze computer", "Über diesen Computer", "Acerca de este ordenador", "À propos de cet ordinateur"],
    "Settings…": ["Instellingen…", "Einstellungen…", "Ajustes…", "Réglages…"],
    "Software…": ["Software…", "Software…", "Software…", "Logiciels…"],
    "Force Quit a Window…": ["Venster geforceerd stoppen…", "Fenster sofort beenden…", "Forzar el cierre de una ventana…", "Forcer une fenêtre à quitter…"],
    "Sleep": ["Slaapstand", "Ruhezustand", "Suspender", "Veille"],
    "Restart…": ["Herstart…", "Neu starten…", "Reiniciar…", "Redémarrer…"],
    "Shut Down…": ["Zet uit…", "Ausschalten…", "Apagar…", "Éteindre…"],
    "Lock Screen": ["Vergrendel scherm", "Bildschirm sperren", "Bloquear pantalla", "Verrouiller l’écran"],
    "Log Out %1…": ["%1 uitloggen…", "%1 abmelden…", "Cerrar sesión de %1…", "Déconnecter %1…"],
    "New Window": ["Nieuw venster", "Neues Fenster", "Ventana nueva", "Nouvelle fenêtre"],
    "Hide %1": ["Verberg %1", "%1 ausblenden", "Ocultar %1", "Masquer %1"],
    "Hide Others": ["Verberg andere", "Andere ausblenden", "Ocultar otros", "Masquer les autres"],
    "Quit %1": ["Stop %1", "%1 beenden", "Salir de %1", "Quitter %1"],
    "New Files Window": ["Nieuw venster van Bestanden", "Neues Dateien-Fenster", "Ventana nueva de Archivos", "Nouvelle fenêtre Fichiers"],
    "Change Wallpaper…": ["Wijzig achtergrond…", "Hintergrundbild ändern…", "Cambiar el fondo…", "Changer le fond d’écran…"],
    "Choose Your Look…": ["Kies je uiterlijk…", "Aussehen wählen…", "Elegir el aspecto…", "Choisir l’apparence…"],
    "Desktop": ["Bureaublad", "Schreibtisch", "Escritorio", "Bureau"],
    "Downloads": ["Downloads", "Downloads", "Descargas", "Téléchargements"],
    "Nothing downloaded yet": ["Nog niets gedownload", "Noch nichts geladen", "Aún no hay descargas", "Aucun téléchargement"],
    "Open in Files": ["Open in Bestanden", "In Dateien öffnen", "Abrir en Archivos", "Ouvrir dans Fichiers"],
    "%1 more in Files": ["Nog %1 in Bestanden", "%1 weitere in Dateien", "%1 más en Archivos", "%1 de plus dans Fichiers"],
    "Search": ["Zoeken", "Suchen", "Buscar", "Rechercher"],
    "Nothing here. Look for “%1” in Software": ["Niets gevonden. Zoek ‘%1’ in Software", "Nichts gefunden. „%1“ in Software suchen", "No hay nada. Buscar «%1» en Software", "Rien ici. Chercher « %1 » dans Logiciels"],
    "Apps": ["Apps", "Apps", "Aplicaciones", "Applications"],
    "Search apps": ["Apps zoeken", "Apps suchen", "Buscar aplicaciones", "Rechercher des applications"],
    "No app found": ["Geen app gevonden", "Keine App gefunden", "Ninguna aplicación encontrada", "Aucune application trouvée"],
    "Control Center": ["Bedieningspaneel", "Kontrollzentrum", "Centro de control", "Centre de contrôle"],
    "Wi-Fi": ["Wifi", "WLAN", "Wifi", "Wi-Fi"],
    "Using a cable": ["Via een kabel", "Über Kabel", "Por cable", "Par câble"],
    "Not available": ["Niet beschikbaar", "Nicht verfügbar", "No disponible", "Non disponible"],
    "Off": ["Uit", "Aus", "No", "Non"],
    "On": ["Aan", "Ein", "Sí", "Oui"],
    "Not connected": ["Niet verbonden", "Nicht verbunden", "Sin conexión", "Non connecté"],
    "%1 devices": ["%1 apparaten", "%1 Geräte", "%1 dispositivos", "%1 appareils"],
    "Airplane": ["Vliegtuig", "Flugmodus", "Avión", "Avion"],
    "Do Not Disturb": ["Niet storen", "Nicht stören", "No molestar", "Ne pas déranger"],
    "Dark Mode": ["Donker", "Dunkel", "Oscuro", "Sombre"],
    "Night Light": ["Nachtlicht", "Nachtlicht", "Luz nocturna", "Éclairage nocturne"],
    "Warmer colours in the evening. Click to set up": ["Warmere kleuren in de avond. Klik om in te stellen", "Wärmere Farben am Abend. Zum Einrichten klicken", "Colores cálidos por la noche. Haz clic para configurar", "Des couleurs chaudes le soir. Cliquez pour régler"],
    "On, starts in the evening": ["Aan, begint in de avond", "Ein, beginnt am Abend", "Activada, empieza por la noche", "Activé, commence le soir"],
    "Sound": ["Geluid", "Ton", "Sonido", "Son"],
    "Display": ["Beeldscherm", "Bildschirm", "Pantalla", "Écran"],

    "That password didn't match. Please try again.": ["Dat wachtwoord klopt niet. Probeer het opnieuw.", "Dieses Passwort stimmt nicht. Bitte noch einmal versuchen.", "Esa contraseña no es correcta. Inténtalo de nuevo.", "Ce mot de passe ne correspond pas. Réessayez."],
    "User: %1": ["Gebruiker: %1", "Benutzer: %1", "Usuario: %1", "Utilisateur : %1"],
    "User name": ["Gebruikersnaam", "Benutzername", "Nombre de usuario", "Nom d’utilisateur"],
    "Enter password": ["Voer wachtwoord in", "Passwort eingeben", "Introduce la contraseña", "Saisir le mot de passe"],
    "Password": ["Wachtwoord", "Passwort", "Contraseña", "Mot de passe"],
    "Log in": ["Inloggen", "Anmelden", "Entrar", "Se connecter"],
    "Caps Lock is on": ["Caps Lock staat aan", "Feststelltaste ist aktiv", "Bloq Mayús está activado", "Verr. Maj est activé"],
    "Desktop: %1": ["Bureaublad: %1", "Schreibtisch: %1", "Escritorio: %1", "Bureau : %1"],
    "Restart": ["Herstart", "Neustart", "Reiniciar", "Redémarrer"],
    "Shut down": ["Zet uit", "Ausschalten", "Apagar", "Éteindre"],

    "Make yourself at home": ["Voel je thuis", "Fühlen Sie sich wie zu Hause", "Siéntete como en casa", "Faites comme chez vous"],
    "The dock at the bottom holds your apps. Press the Windows key and Space to find anything else.": ["Onderaan in het dock staan je apps. Druk op de Windows-toets en spatie om al het andere te vinden.", "Im Dock unten liegen Ihre Apps. Alles andere finden Sie mit der Windows-Taste und der Leertaste.", "El dock de abajo guarda tus aplicaciones. Pulsa la tecla Windows y Espacio para encontrar todo lo demás.", "Le dock en bas contient vos applications. Appuyez sur la touche Windows et Espace pour trouver tout le reste."],
    "Bring your Windows apps": ["Neem je Windows-apps mee", "Bringen Sie Ihre Windows-Apps mit", "Trae tus aplicaciones de Windows", "Apportez vos applications Windows"],
    "With Windows app support installed, double-click an .exe file and AR OS offers to run it.": ["Met de ondersteuning voor Windows-apps dubbelklik je op een .exe-bestand en AR OS biedt aan het te openen.", "Mit der Unterstützung für Windows-Apps doppelklicken Sie auf eine .exe-Datei, und AR OS bietet an, sie zu öffnen.", "Con la compatibilidad para aplicaciones de Windows, haz doble clic en un archivo .exe y AR OS te ofrece abrirlo.", "Avec la prise en charge des applications Windows, double-cliquez sur un fichier .exe et AR OS propose de l’ouvrir."],
    "Thousands of apps, one place": ["Duizenden apps, één plek", "Tausende Apps, ein Ort", "Miles de aplicaciones en un solo lugar", "Des milliers d’applications au même endroit"],
    "Software installs and updates everything. And a .deb file from a website opens with a double click.": ["Software installeert alles en houdt het bij. En een .deb-bestand van een website opent met een dubbelklik.", "Software installiert und aktualisiert alles. Und eine .deb-Datei von einer Website öffnet sich mit einem Doppelklick.", "Software lo instala y actualiza todo. Y un archivo .deb de una web se abre con doble clic.", "Logiciels installe et met tout à jour. Et un fichier .deb d’un site web s’ouvre d’un double-clic."],
    "Go back in time": ["Ga terug in de tijd", "Reisen Sie in der Zeit zurück", "Vuelve atrás en el tiempo", "Remontez le temps"],
    "Switch on backups in Settings, and a bad update is undone in minutes.": ["Zet reservekopieën aan in Instellingen, en een slechte update is zo ongedaan gemaakt.", "Schalten Sie Backups in den Einstellungen ein, und ein schlechtes Update ist in Minuten rückgängig gemacht.", "Activa las copias en Ajustes y una mala actualización se deshace en minutos.", "Activez les sauvegardes dans Réglages, et une mauvaise mise à jour s’annule en quelques minutes."],
    "Everything in Settings": ["Alles in Instellingen", "Alles in den Einstellungen", "Todo en Ajustes", "Tout dans Réglages"],
    "Looks, extras, performance and protection. It opens by itself the first time you log in.": ["Uiterlijk, extra's, prestaties en beveiliging. Het opent vanzelf de eerste keer dat je inlogt.", "Aussehen, Extras, Leistung und Schutz. Sie öffnen sich bei der ersten Anmeldung von selbst.", "Aspecto, extras, rendimiento y protección. Se abre solo la primera vez que entras.", "Apparence, extras, performances et protection. Il s’ouvre tout seul à la première connexion."]
}

function t(text, value) {
    var at = order.indexOf((Qt.uiLanguage || Qt.locale().name).slice(0, 2).toLowerCase())
    var words = at >= 0 && table[text] ? table[text][at] : text
    return value === undefined ? words : words.replace("%1", value)
}

-- database/schema.sql
-- Structure complète de l'ERP transport

-- Table des villes (coordonnées GPS réelles)
CREATE TABLE IF NOT EXISTS villes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT UNIQUE NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    region TEXT,
    code_postal TEXT
);

-- Table des chauffeurs
CREATE TABLE IF NOT EXISTS chauffeurs (
    id TEXT PRIMARY KEY,
    nom TEXT NOT NULL,
    prenom TEXT NOT NULL,
    telephone TEXT,
    statut TEXT DEFAULT 'disponible',
    vehicule_immat TEXT,
    date_embauche TEXT
);

-- Table des livraisons (cœur de l'ERP)
CREATE TABLE IF NOT EXISTS livraisons (
    id TEXT PRIMARY KEY,
    chauffeur_id TEXT,
    depart TEXT NOT NULL,
    destination TEXT NOT NULL,
    produit_type TEXT,
    statut TEXT DEFAULT 'planifiee',
    heure_prevue TEXT NOT NULL,
    heure_reelle TEXT,
    temperature_requise REAL,
    temperature_actuelle REAL,
    client_nom TEXT,
    client_telephone TEXT,
    FOREIGN KEY (chauffeur_id) REFERENCES chauffeurs(id)
);

-- Table des positions GPS (temps réel)
CREATE TABLE IF NOT EXISTS positions_gps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chauffeur_id TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    vitesse REAL DEFAULT 0,
    derniere_mise_a_jour TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (chauffeur_id) REFERENCES chauffeurs(id)
);

-- Table des incidents / alertes
CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    livraison_id TEXT,
    type_incident TEXT,
    description TEXT,
    gravite TEXT,
    date_incident TEXT,
    resolu INTEGER DEFAULT 0,
    FOREIGN KEY (livraison_id) REFERENCES livraisons(id)
);

-- Table historique des actions de l'agent
CREATE TABLE IF NOT EXISTS historique_agent (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
    action TEXT,
    livraison_id TEXT,
    resultat TEXT,
    duree_ms INTEGER
);

-- Index pour les performances
CREATE INDEX idx_livraisons_statut ON livraisons(statut);
CREATE INDEX idx_livraisons_chauffeur ON livraisons(chauffeur_id);
CREATE INDEX idx_positions_chauffeur ON positions_gps(chauffeur_id);
CREATE INDEX idx_incidents_livraison ON incidents(livraison_id);
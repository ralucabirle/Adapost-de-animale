DROP DATABASE IF EXISTS retea_adaposturi_animale;
CREATE DATABASE retea_adaposturi_animale CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE retea_adaposturi_animale;

CREATE TABLE adaposturi (
    id_adapost INT AUTO_INCREMENT PRIMARY KEY,
    nume_adapost VARCHAR(100) NOT NULL,
    oras VARCHAR(50) NOT NULL,
    adresa VARCHAR(150) NOT NULL,
    telefon VARCHAR(15) NOT NULL,
    capacitate_totala INT NOT NULL CHECK (capacitate_totala > 0)
);

CREATE TABLE sectoare (
    id_sector INT AUTO_INCREMENT PRIMARY KEY,
    id_adapost INT NOT NULL,
    denumire VARCHAR(50) NOT NULL,
    tip_sector ENUM('caini', 'pisici', 'carantina', 'maternitate') NOT NULL,
    capacitate_maxima INT NOT NULL CHECK (capacitate_maxima > 0),
    FOREIGN KEY (id_adapost) REFERENCES adaposturi(id_adapost) ON DELETE CASCADE
);

CREATE TABLE animale (
    id_animal INT AUTO_INCREMENT PRIMARY KEY,
    id_sector INT,
    nume VARCHAR(50) NOT NULL,
    specie ENUM('caine', 'pisica', 'altele') NOT NULL,
    rasa VARCHAR(50) DEFAULT 'Metis',
    talie ENUM('mica', 'medie', 'mare') NOT NULL DEFAULT 'medie',
    varsta_ani INT CHECK (varsta_ani >= 0),
    sex ENUM('M', 'F') NOT NULL,
    sterilizat BOOLEAN DEFAULT FALSE,
    numar_microcip VARCHAR(50) UNIQUE,
    data_intrare DATE NOT NULL,
    status ENUM('disponibil', 'adoptat', 'carantina', 'tratament') DEFAULT 'disponibil',
    descriere_temperament TEXT,
    FOREIGN KEY (id_sector) REFERENCES sectoare(id_sector) ON DELETE SET NULL
);

CREATE TABLE angajati (
    id_angajat INT AUTO_INCREMENT PRIMARY KEY,
    id_adapost INT NOT NULL,
    nume VARCHAR(50) NOT NULL,
    prenume VARCHAR(50) NOT NULL,
    functie ENUM('veterinar', 'ingrijitor', 'manager', 'administrativ') NOT NULL,
    telefon VARCHAR(15) NOT NULL,
    data_angajare DATE NOT NULL,
    salariu DECIMAL(8,2) NOT NULL CHECK (salariu > 0),
    FOREIGN KEY (id_adapost) REFERENCES adaposturi(id_adapost) ON DELETE CASCADE
);

CREATE TABLE fise_medicale (
    id_fisa INT AUTO_INCREMENT PRIMARY KEY,
    id_animal INT NOT NULL,
    id_angajat INT NOT NULL,
    data_consultatie DATE NOT NULL,
    diagnostic TEXT NOT NULL,
    tratament TEXT NOT NULL,
    cost_estimat DECIMAL(8,2) DEFAULT 0.00 CHECK (cost_estimat >= 0),
    FOREIGN KEY (id_animal) REFERENCES animale(id_animal) ON DELETE CASCADE,
    FOREIGN KEY (id_angajat) REFERENCES angajati(id_angajat) ON DELETE RESTRICT
);

CREATE TABLE vaccinari (
    id_vaccin INT AUTO_INCREMENT PRIMARY KEY,
    id_animal INT NOT NULL,
    nume_vaccin VARCHAR(100) NOT NULL,
    data_administrare DATE NOT NULL,
    data_rapel DATE,
    FOREIGN KEY (id_animal) REFERENCES animale(id_animal) ON DELETE CASCADE
);

CREATE TABLE adoptatori (
    id_adoptator INT AUTO_INCREMENT PRIMARY KEY,
    nume VARCHAR(50) NOT NULL,
    prenume VARCHAR(50) NOT NULL,
    cnp VARCHAR(13) NOT NULL UNIQUE,
    telefon VARCHAR(15) NOT NULL,
    email VARCHAR(100) UNIQUE,
    adresa TEXT NOT NULL
);

CREATE TABLE adoptii (
    id_adoptie INT AUTO_INCREMENT PRIMARY KEY,
    id_animal INT NOT NULL UNIQUE,
    id_adoptator INT NOT NULL,
    data_adoptie DATE NOT NULL,
    numar_contract VARCHAR(20) NOT NULL UNIQUE,
    taxa_adoptie DECIMAL(8,2) DEFAULT 0.00 CHECK (taxa_adoptie >= 0),
    FOREIGN KEY (id_animal) REFERENCES animale(id_animal) ON DELETE RESTRICT,
    FOREIGN KEY (id_adoptator) REFERENCES adoptatori(id_adoptator) ON DELETE RESTRICT
);

CREATE TABLE voluntari (
    id_voluntar INT AUTO_INCREMENT PRIMARY KEY,
    id_adapost INT NOT NULL,
    nume VARCHAR(50) NOT NULL,
    prenume VARCHAR(50) NOT NULL,
    telefon VARCHAR(15) NOT NULL,
    email VARCHAR(100),
    ore_voluntariat INT DEFAULT 0 CHECK (ore_voluntariat >= 0),
    activ BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (id_adapost) REFERENCES adaposturi(id_adapost) ON DELETE CASCADE
);

CREATE TABLE donatii (
    id_donatie INT AUTO_INCREMENT PRIMARY KEY,
    id_adapost INT NOT NULL,
    nume_donator VARCHAR(100) DEFAULT 'Anonim',
    tip_donatie ENUM('bani', 'hrana', 'medicamente', 'obiecte') NOT NULL,
    suma_sau_cantitate DECIMAL(10,2) NOT NULL CHECK (suma_sau_cantitate > 0),
    data_donatie DATE NOT NULL,
    descriere TEXT,
    FOREIGN KEY (id_adapost) REFERENCES adaposturi(id_adapost) ON DELETE CASCADE
);

CREATE TABLE recomandari_adoptie (
    id_recomandare INT AUTO_INCREMENT PRIMARY KEY,
    id_adoptator INT NOT NULL,
    id_animal INT NOT NULL,
    tip_recomandare ENUM('preferinte', 'descriere_nlp') DEFAULT 'preferinte',
    scor_compatibilitate DECIMAL(5,2) NOT NULL CHECK (scor_compatibilitate BETWEEN 0 AND 100),
    data_recomandare DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_adoptator) REFERENCES adoptatori(id_adoptator) ON DELETE CASCADE,
    FOREIGN KEY (id_animal) REFERENCES animale(id_animal) ON DELETE CASCADE
);
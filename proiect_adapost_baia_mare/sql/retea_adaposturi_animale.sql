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
    imagine_url VARCHAR(255),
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
    email VARCHAR(100),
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

CREATE TABLE stocuri (
    id_stoc INT AUTO_INCREMENT PRIMARY KEY,
    id_adapost INT NOT NULL,
    denumire_produs VARCHAR(100) NOT NULL,
    categorie ENUM('hrana_caini', 'hrana_pisici', 'hrana_junior', 'medicamente', 'accesorii') NOT NULL,
    cantitate DECIMAL(10,2) NOT NULL CHECK (cantitate >= 0),
    unitate_masura VARCHAR(20) NOT NULL DEFAULT 'kg',
    prag_minim DECIMAL(10,2) NOT NULL DEFAULT 20.00,
    ultima_actualizare DATE NOT NULL,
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

-- POPULARE DATE INITIALE --
INSERT INTO adaposturi (nume_adapost, oras, adresa, telefon, capacitate_totala) VALUES
('Adăpost Paws Nord', 'Baia Mare', 'Str. Victoriei Nr. 142', '0262-211-300', 80),
('Adăpost Hope Sud', 'Baia Mare', 'Bd. Unirii Nr. 45', '0262-215-400', 60);

INSERT INTO sectoare (id_adapost, denumire, tip_sector, capacitate_maxima) VALUES
(1, 'Sector Câini Talie Mare', 'caini', 30),
(1, 'Sector Câini Talie Mică', 'caini', 25),
(1, 'Carantină Nord', 'carantina', 25),
(2, 'Sector Pisici Interior', 'pisici', 35),
(2, 'Sector Câini Prietenoși', 'caini', 25);

INSERT INTO angajati (id_adapost, nume, prenume, functie, telefon, data_angajare, salariu) VALUES
(1, 'Popa', 'Alin', 'veterinar', '0740111222', '2022-03-15', 6800.00),
(2, 'Radu', 'Elena', 'veterinar', '0740333444', '2023-01-10', 6500.00),
(1, 'Mureșan', 'Vasile', 'ingrijitor', '0740555666', '2021-09-01', 3900.00),
(2, 'Kovacs', 'Ioana', 'manager', '0740777888', '2020-05-20', 5500.00);

INSERT INTO animale (id_sector, nume, specie, rasa, talie, varsta_ani, sex, sterilizat, numar_microcip, data_intrare, status, descriere_temperament, imagine_url) VALUES
(1, 'Bruno', 'caine', 'Ciobănesc German', 'mare', 3, 'M', TRUE, '642099009876543', '2025-11-10', 'disponibil', 'Câine energic, loial și protector, ideal pentru curte și plimbări lungi în natură.', 'https://images.unsplash.com/photo-1589941013453-ec89f33b5e95?w=600'),
(2, 'Rex', 'caine', 'Bichon Maltez', 'mica', 2, 'M', TRUE, '642099001122334', '2026-01-05', 'disponibil', 'Jucăuș, afectuos și liniștit, perfect pentru apartament și familii cu copii.', 'https://images.unsplash.com/photo-1583511655857-d19b40a7a54e?w=600'),
(1, 'Thor', 'caine', 'Labrador Retriever', 'mare', 4, 'M', TRUE, '642099001122335', '2025-12-12', 'disponibil', 'Blând, sociabil cu alți câini și foarte iubitor de oameni, adoră înotul și aportul.', 'https://images.unsplash.com/photo-1552053831-71594a27632d?w=600'),
(2, 'Maya', 'caine', 'Beagle', 'medie', 1, 'F', TRUE, '642099001122336', '2026-02-01', 'disponibil', 'Curioasă, veselă și foarte activă, potrivită pentru persoane dinamice care fac mișcare.', 'https://images.unsplash.com/photo-1537151608828-ea2b11777ee8?w=600'),
(2, 'Lola', 'caine', 'Teckel', 'mica', 3, 'F', TRUE, '642099001122337', '2026-01-20', 'disponibil', 'Cățelușă calmă, atașată de stăpân, se adaptează ușor la viața de apartament.', 'https://images.unsplash.com/photo-1612195583950-b8fd34c87093?w=600'),
(3, 'Ares', 'caine', 'Metis', 'medie', 5, 'M', FALSE, '642099001122338', '2026-02-18', 'tratament', 'Câine liniștit și recunoscător, aflat în recuperare după un tratament dermatologic.', 'https://images.unsplash.com/photo-1543466835-00a7907e9de1?w=600'),
(4, 'Luna', 'pisica', 'Siameză', 'mica', 2, 'F', TRUE, '642099005566778', '2025-12-01', 'disponibil', 'Pisică calmă, elegantă și torcăcioasă, iubitoare de liniște și stat în brațe la apartament.', 'https://images.unsplash.com/photo-1513360371669-4adf3dd7dff8?w=600'),
(4, 'Mia', 'pisica', 'Europeană', 'mica', 1, 'F', TRUE, '642099005566779', '2026-01-15', 'disponibil', 'Pisicuță curioasă, jucăușă și foarte prietenoasă, obisnuită cu litiera și viața de interior.', 'https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?w=600'),
(4, 'Oliver', 'pisica', 'British Shorthair', 'medie', 3, 'M', TRUE, '642099005566780', '2025-11-25', 'disponibil', 'Motan foarte liniștit, independent și echilibrat, ideal pentru persoane care lucrează de acasă.', 'https://images.unsplash.com/photo-1573865526739-10659fec78a5?w=600'),
(4, 'Nala', 'pisica', 'Maine Coon Metis', 'mare', 2, 'F', TRUE, '642099005566781', '2026-02-05', 'disponibil', 'Blândă, afectuoasă și răbdătoare cu copiii, preferă spațiile liniștite.', 'https://images.unsplash.com/photo-1533738363-b7f9aef128ce?w=600'),
(5, 'Rocky', 'caine', 'Golden Retriever', 'mare', 2, 'M', TRUE, '642099005566782', '2026-01-10', 'disponibil', 'Extrem de prietenos, jucăuș și inteligent, ușor de dresat pentru orice familie.', 'https://images.unsplash.com/photo-1633722715463-d30f4f325e24?w=600'),
(5, 'Bella', 'caine', 'Cocker Spaniel', 'medie', 4, 'F', TRUE, '642099005566783', '2025-10-15', 'adoptat', 'Blândă și afectuoasă, adoptată cu succes în Baia Mare.', 'https://images.unsplash.com/photo-1583337130417-3346a1be7dee?w=600');

INSERT INTO adoptatori (nume, prenume, cnp, telefon, email, adresa) VALUES
('Ionescu', 'Maria', '2950412240011', '0744123456', 'maria.ionescu@email.ro', 'Str. Gh. Șincai Nr. 12, Baia Mare');

INSERT INTO adoptii (id_animal, id_adoptator, data_adoptie, numar_contract, taxa_adoptie) VALUES
(12, 1, '2026-01-25', 'CTR-2026-001', 0.00);

INSERT INTO fise_medicale (id_animal, id_angajat, data_consultatie, diagnostic, tratament, cost_estimat) VALUES
(1, 1, '2025-11-12', 'Control clinic la internare', 'Deparazitare internă și externă completă', 85.00),
(6, 1, '2026-02-19', 'Dermatită alergică ușoară', 'Tratament topic și șampon hipoalergenic 14 zile', 140.00),
(7, 2, '2025-12-03', 'Evaluare generală și sterilizare', 'Intervenție sterilizare reușită + antibiotic 5 zile', 220.00);

INSERT INTO vaccinari (id_animal, nume_vaccin, data_administrare, data_rapel) VALUES
(1, 'Vaccin Polivalent + Antirabic', '2025-11-20', '2026-11-20'),
(2, 'Vaccin Polivalent Câini', '2026-01-12', '2027-01-12'),
(7, 'Vaccin Trivalent Pisici', '2025-12-10', '2026-12-10'),
(9, 'Vaccin Antirabic + Trivalent', '2025-12-02', '2026-12-02');

INSERT INTO donatii (id_adapost, nume_donator, tip_donatie, suma_sau_cantitate, data_donatie, descriere) VALUES
(1, 'Pet Food SRL', 'hrana', 120.00, '2026-02-10', 'Saci hrană uscată câini adulți'),
(2, 'Maria Ionescu', 'bani', 350.00, '2026-02-14', 'Donație pentru vaccinări pisici');

INSERT INTO stocuri (id_adapost, denumire_produs, categorie, cantitate, unitate_masura, prag_minim, ultima_actualizare) VALUES
(1, 'Hrană uscată câini adulți (Premium)', 'hrana_caini', 185.00, 'kg', 50.00, '2026-02-20'),
(1, 'Hrană junior căței', 'hrana_junior', 42.00, 'kg', 20.00, '2026-02-18'),
(1, 'Pipete antiparazitare externă', 'medicamente', 28.00, 'buc', 15.00, '2026-02-15'),
(2, 'Hrană uscată pisici sterilizate', 'hrana_pisici', 95.00, 'kg', 30.00, '2026-02-20'),
(2, 'Plicuri hrană umedă pisici', 'hrana_pisici', 140.00, 'buc', 40.00, '2026-02-19'),
(2, 'Hrană uscată câini talie medie', 'hrana_caini', 18.00, 'kg', 25.00, '2026-02-17');
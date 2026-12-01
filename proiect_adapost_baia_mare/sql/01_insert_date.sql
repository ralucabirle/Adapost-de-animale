USE retea_adaposturi_animale;

INSERT INTO adaposturi (nume_adapost, oras, adresa, telefon, capacitate_totala) VALUES
('Adăpost Paws Nord', 'Baia Mare', 'Str. Victoriei nr. 45', '0262211345', 150),
('Adăpost Hope Sud', 'Baia Mare', 'Str. Observatorului nr. 12', '0262298765', 120);

INSERT INTO sectoare (id_adapost, denumire, tip_sector, capacitate_maxima) VALUES
(1, 'Sector Câini Nord', 'caini', 80),
(1, 'Sector Pisici Nord', 'pisici', 70),
(2, 'Sector Câini Sud', 'caini', 70),
(2, 'Sector Pisici Sud', 'pisici', 50);

INSERT INTO animale (id_sector, nume, specie, rasa, talie, varsta_ani, sex, sterilizat, numar_microcip, data_intrare, status, descriere_temperament) VALUES
(1, 'Bruno', 'caine', 'Ciobanesc', 'mare', 3, 'M', TRUE, '642099009876543', '2026-01-15', 'disponibil', 'Caine energic, loial si protector, ideal pentru curte mare, plimbari lungi in natura si stapani activi care fac sport.'),
(2, 'Luna', 'pisica', 'Europeana', 'mica', 1, 'F', TRUE, '642099009876544', '2026-02-10', 'disponibil', 'Pisica linistita, afectuoasa si torcacioasa, perfecta pentru apartament si persoane care lucreaza de acasa.'),
(3, 'Rex', 'caine', 'Labrador Retriever', 'mare', 2, 'M', TRUE, '642099009876545', '2026-03-05', 'adoptat', 'Caine jucaus, prietenos cu copiii si foarte sociabil, iubeste inotul si jocurile in aer liber.'),
(4, 'Mia', 'pisica', 'Birmaneza', 'medie', 2, 'F', TRUE, '642099009876546', '2026-03-18', 'disponibil', 'Pisica calma, eleganta, independenta dar iubitoare, potrivita pentru un camin linistit de apartament.'),
(1, 'Max', 'caine', 'Beagle', 'medie', 2, 'M', TRUE, '642099009876547', '2026-04-02', 'disponibil', 'Caine vesel, curios si foarte prietenos cu familiile si copiii, are nevoie de joaca zilnica si miscare.'),
(2, 'Oscar', 'pisica', 'British Shorthair', 'medie', 3, 'M', TRUE, '642099009876548', '2026-04-15', 'disponibil', 'Motan relaxat, docil, ii place sa doarma pe canapea, ideal pentru incepatori si viata linistita in apartament.'),
(3, 'Bella', 'caine', 'Bichon', 'mica', 1, 'F', TRUE, '642099009876549', '2026-05-01', 'disponibil', 'Catelusa de talie mica, blanda, jucausa si adaptabila la apartament, perfecta pentru familii sau seniori.');

INSERT INTO angajati (id_adapost, nume, prenume, functie, telefon, data_angajare, salariu) VALUES
(1, 'Popescu', 'Elena', 'veterinar', '0722111222', '2023-05-10', 6500.00),
(2, 'Mureșan', 'Ioana', 'veterinar', '0744111222', '2023-09-01', 6400.00);

INSERT INTO adoptatori (nume, prenume, cnp, telefon, email, adresa) VALUES
('Popescu', 'Ion', '1850412240123', '0744123456', 'ion.popescu@email.ro', 'Str. Culturii nr. 10, Baia Mare'),
('Moldovan', 'Elena', '2920815240456', '0745654321', 'elena.moldovan@email.ro', 'Bd. Unirii nr. 24, Baia Mare');

INSERT INTO adoptii (id_animal, id_adoptator, data_adoptie, numar_contract, taxa_adoptie) VALUES
(3, 1, '2026-03-15', 'CTR-2026-001', 100.00);

INSERT INTO donatii (id_adapost, nume_donator, tip_donatie, suma_sau_cantitate, data_donatie, descriere) VALUES
(1, 'Maria Ionescu', 'hrana', 50.00, '2026-02-12', '50 kg Hrană Uscată Câini'),
(2, 'Pet Food SRL', 'hrana', 120.00, '2026-03-08', '120 kg Conserve Umede Pisici');
"""Tutti i profili della sanità pubblica, in ordine alfabetico.
Comparto: Allegato A del CCNL Comparto Sanità 2022-2024 (più ricerca sanitaria, Tabella 1b).
Dirigenza: Area Sanità (medici, veterinari, sanitari, professioni sanitarie) e PTA (professionale, tecnica, amministrativa)."""
P = ['Operatori tecnici', 'Operatori tecnici specializzati', 'Autisti di ambulanza e soccorritori', 'Cuochi', 'Elettricisti e idraulici', 'Conduttori di impianti',
 'Coadiutori amministrativi', 'Operatori socio sanitari', 'Assistenti infermieri', "Assistenti dell'informazione", 'Assistenti informatici', 'Assistenti tecnici', 'Assistenti amministrativi',
 'Infermieri', 'Infermieri pediatrici', 'Ostetriche', 'Tecnici di laboratorio biomedico', 'Tecnici di radiologia medica', 'Tecnici di neurofisiopatologia', 'Tecnici ortopedici', 'Tecnici di fisiopatologia e perfusione cardiovascolare',
 'Tecnici audiometristi', 'Tecnici audioprotesisti', 'Dietisti', 'Igienisti dentali', 'Logopedisti', 'Ortottisti', 'Terapisti della neuro e psicomotricità', 'Tecnici della riabilitazione psichiatrica', 'Terapisti occupazionali',
 'Fisioterapisti', 'Educatori professionali socio sanitari', 'Educatori professionali socio pedagogici', 'Podologi', "Tecnici della prevenzione, vigilanza e ispezione", 'Assistenti sanitari', 'Odontotecnici', 'Ottici', 'Massaggiatori non vedenti', 'Massofisioterapisti', 'Infermieri generici', 'Puericultrici',
 'Assistenti sociali', 'Collaboratori tecnici professionali', 'Collaboratori amministrativi professionali', 'Specialisti della comunicazione', 'Giornalisti pubblici', 'Assistenti religiosi', 'Ricercatori sanitari', 'Collaboratori della ricerca sanitaria',
 'Medici', 'Odontoiatri', 'Veterinari', 'Farmacisti', 'Biologi', 'Chimici', 'Fisici sanitari', 'Psicologi', 'Dirigenti delle professioni sanitarie', 'Dirigenti amministrativi', 'Dirigenti tecnici', 'Dirigenti professionali', 'Avvocati', 'Ingegneri', 'Architetti', 'Geologi', 'Sociologi', 'Statistici', 'Analisti']
P = sorted(set(P), key=str.lower)
if __name__ == '__main__': print(len(P)); print(' · '.join(P))

import numpy as np
import csv

competitor_correlation = {
    'ALOS3': [],
    'ALPA4': [],
    'ABEV3': [],
    'AMBP3': [],
    'ASAI3': ['CRFB3', 'PCAR3'],  # Assaí Atacadista competes with Carrefour Brasil and Pão de Açúcar
    'AURE3': [],
    'AZUL4': [],
    'AZZA3': [],
    'B3SA3': [],
    'BBSE3': ['PSSA3'],  # BB Seguridade competes with Porto Seguro
    'BBDC3': ['ITUB4', 'BBAS3', 'SANB11', 'BPAC11'],  # Bradesco competes with other major banks
    'BBDC4': ['ITUB4', 'BBAS3', 'SANB11', 'BPAC11'],
    'BRAP4': [],
    'BBAS3': ['BBDC4', 'ITUB4', 'SANB11', 'BPAC11'],  # Banco do Brasil competes with other major banks
    'BRKM5': [],
    'BRAV3': [],
    'BRFS3': ['JBSS3', 'MRFG3', 'BEEF3'],  # BRF S.A. competes with JBS, Marfrig, and Minerva Foods
    'BPAC11': ['BBDC4', 'ITUB4', 'BBAS3', 'SANB11'],  # BTG Pactual competes with other major banks
    'CXSE3': [],
    'CRFB3': ['ASAI3', 'PCAR3'],  # Carrefour Brasil competes with Assaí and Pão de Açúcar
    'CCRO3': ['ECOR3'],  # CCR S.A. competes with EcoRodovias in infrastructure
    'CMIG4': ['CPLE6', 'CPFE3', 'EQTL3', 'ENGI11'],  # CEMIG competes with other energy utilities
    'COGN3': ['YDUQ3'],  # Cogna competes with Yduqs in education
    'CSMG3': [],
    'CPLE3': ['CMIG4', 'CPFE3', 'EQTL3', 'ENGI11'],  # Copel competes with other energy utilities
    'CPLE6': ['CMIG4', 'CPFE3', 'EQTL3', 'ENGI11'],
    'CSAN3': ['UGPA3', 'RAIZ4'],  # Cosan competes with Ultrapar and Raízen in energy
    'CPFE3': ['CMIG4', 'CPLE6', 'EQTL3', 'ENGI11'],  # CPFL Energia competes with other energy utilities
    'CMIN3': ['VALE3', 'USIM5', 'CSNA3'],  # CSN Mineração competes with Vale, Usiminas, and CSN in mining
    'CURY3': [],
    'CVCB3': [],
    'CYRE3': ['EZTC3', 'MRVE3', 'DIRR3', 'TEND3'],  # Cyrela competes with other real estate developers
    'DXCO3': [],
    'DIRR3': ['CYRE3', 'EZTC3', 'MRVE3', 'TEND3'],  # Direcional Engenharia competes in real estate
    'ECOR3': ['CCRO3'],  # EcoRodovias competes with CCR S.A. in infrastructure
    'ELET3': ['ENEV3', 'EGIE3', 'EQTL3', 'CMIG4', 'CPFE3', 'ENGI11'],  # Eletrobras competes with other energy utilities
    'ELET6': ['ENEV3', 'EGIE3', 'EQTL3', 'CMIG4', 'CPFE3', 'ENGI11'],
    'EMBR3': [],
    'ENGI11': ['ELET3', 'ENEV3', 'EGIE3', 'EQTL3', 'CMIG4', 'CPFE3'],  # Energisa competes with other energy utilities
    'ENEV3': ['ELET3', 'EGIE3', 'EQTL3', 'CMIG4', 'CPFE3', 'ENGI11'],  # Eneva competes in the energy sector
    'EGIE3': ['ELET3', 'ENEV3', 'EQTL3', 'CMIG4', 'CPFE3', 'ENGI11'],  # Engie Brasil competes with other energy utilities
    'EQTL3': ['ELET3', 'ENEV3', 'EGIE3', 'CMIG4', 'CPFE3', 'ENGI11'],  # Equatorial Energia competes in the energy sector
    'EZTC3': ['CYRE3', 'MRVE3', 'DIRR3', 'TEND3'],  # Eztec competes with other real estate developers
    'FLRY3': ['HAPV3', 'RDOR3'],  # Fleury competes with Hapvida and Rede D'Or in healthcare
    'GGBR4': ['USIM5', 'CSNA3'],  # Gerdau competes with Usiminas and CSN in steel production
    'GOAU4': ['USIM5', 'CSNA3'],
    'GGPS3': [],
    'GMAT3': [],
    'NTCO3': [],
    'HAPV3': ['FLRY3', 'RDOR3'],  # Hapvida competes with Fleury and Rede D'Or in healthcare
    'HYPE3': [],
    'IGTI11': [],
    'IRBR3': [],
    'ITSA4': ['ITUB4', 'BBAS3', 'BBDC4', 'SANB11', 'BPAC11'],  # Itaúsa is an investment company with stakes in banks
    'ITUB4': ['BBDC4', 'BBAS3', 'SANB11', 'BPAC11'],  # Itaú Unibanco competes with other major banks
    'JBSS3': ['BRFS3', 'MRFG3', 'BEEF3'],  # JBS competes with BRF S.A., Marfrig, and Minerva Foods
    'KLBN11': ['SUZB3'],  # Klabin competes with Suzano in pulp and paper
    'RENT3': ['MOVI3'],  # Localiza competes with Movida in car rentals
    'LREN3': ['MGLU3'],  # Lojas Renner competes with Magazine Luiza in retail
    'LWSA3': [],
    'MGLU3': ['LREN3'],  # Magazine Luiza competes with Lojas Renner
    'POMO4': [],
    'MRFG3': ['JBSS3', 'BRFS3', 'BEEF3'],  # Marfrig competes with JBS, BRF S.A., and Minerva Foods
    'BEEF3': ['JBSS3', 'BRFS3', 'MRFG3'],  # Minerva Foods competes with JBS, BRF S.A., and Marfrig
    'MOVI3': ['RENT3'],  # Movida competes with Localiza
    'MRVE3': ['CYRE3', 'EZTC3', 'DIRR3', 'TEND3'],  # MRV Engenharia competes with other real estate developers
    'MULT3': ['VIVA3'],  # Multiplan competes with Aliansce Sonae in shopping malls
    'PCAR3': ['ASAI3', 'CRFB3'],  # Pão de Açúcar competes with Assaí and Carrefour Brasil
    'PETR3': [],
    'PETR4': [],
    'RECV3': ['PRIO3'],  # PetroRecôncavo competes with PetroRio in oil and gas
    'PRIO3': ['RECV3'],
    'PETZ3': [],
    'PSSA3': ['BBSE3'],  # Porto Seguro competes with BB Seguridade in insurance
    'RADL3': [],
    'RAIZ4': ['CSAN3', 'UGPA3'],  # Raízen competes with Cosan and Ultrapar in energy
    'RDOR3': ['HAPV3', 'FLRY3'],  # Rede D'Or competes with Hapvida and Fleury in healthcare
    'RAIL3': [],
    'SBSP3': [],
    'SANB11': ['ITUB4', 'BBDC4', 'BBAS3', 'BPAC11'],  # Santander Brasil competes with other major banks
    'STBP3': [],
    'SMTO3': [],
    'CSNA3': ['GGBR4', 'USIM5'],  # CSN competes with Gerdau and Usiminas in steel production
    'SLCE3': [],
    'SMFT3': [],
    'SUZB3': ['KLBN11'],  # Suzano competes with Klabin in pulp and paper
    'TAEE11': [],
    'VIVT3': ['TIMS3'],  # Telefônica Brasil (Vivo) competes with TIM Brasil
    'TEND3': ['CYRE3', 'EZTC3', 'MRVE3', 'DIRR3'],  # Tenda competes with other real estate developers
    'TIMS3': ['VIVT3'],  # TIM Brasil competes with Telefônica Brasil
    'TOTS3': [],
    'TRPL4': [],
    'UGPA3': ['CSAN3', 'RAIZ4'],  # Ultrapar competes with Cosan and Raízen in energy
    'USIM5': ['GGBR4', 'CSNA3'],  # Usiminas competes with Gerdau and CSN in steel production
    'VALE3': ['CMIN3'],  # Vale competes with CSN Mineração in mining
    'VAMO3': [],
    'VBBR3': [],
    'VIVA3': ['MULT3'],  # Aliansce Sonae competes with Multiplan in shopping malls
    'WEGE3': [],
    'YDUQ3': ['COGN3'],  # Yduqs competes with Cogna in education
}


ownership_correlation = {
    'ALOS3': [],
    'ALPA4': ['ITSA4'],  # Itaúsa (ITSA4) owns a stake in Alpargatas (ALPA4)
    'ABEV3': [],
    'AMBP3': [],
    'ASAI3': [],
    'AURE3': [],
    'AZUL4': [],
    'AZZA3': [],
    'B3SA3': [],
    'BBSE3': ['BBAS3'],  # Banco do Brasil (BBAS3) owns BB Seguridade (BBSE3)
    'BBDC3': [],
    'BBDC4': [],
    'BRAP4': ['VALE3'],  # Bradespar (BRAP4) owns a stake in Vale (VALE3)
    'BBAS3': ['BBSE3'],
    'BRKM5': ['PETR3'],  # Petrobras (PETR3) owns a stake in Braskem (BRKM5)
    'BRAV3': [],
    'BRFS3': ['MRFG3'],  # Marfrig (MRFG3) owns a stake in BRF S.A. (BRFS3)
    'BPAC11': ['ENEV3'],  # BTG Pactual (BPAC11) owns a stake in Eneva (ENEV3)
    'CXSE3': [],
    'CRFB3': [],
    'CCRO3': [],
    'CMIG4': ['TAEE11'],  # CEMIG (CMIG4) owns a stake in Taesa (TAEE11)
    'COGN3': [],
    'CSMG3': [],
    'CPLE3': [],
    'CPLE6': [],
    'CSAN3': [],
    'CPFE3': [],
    'CMIN3': ['CSNA3'],  # CSN (CSNA3) owns CSN Mineração (CMIN3)
    'CURY3': [],
    'CVCB3': [],
    'CYRE3': [],
    'DXCO3': ['ITSA4'],  # Itaúsa (ITSA4) owns a stake in Dexco (DXCO3)
    'DIRR3': [],
    'ECOR3': [],
    'ELET3': [],
    'ELET6': [],
    'EMBR3': [],
    'ENGI11': [],
    'ENEV3': ['BPAC11'],
    'EGIE3': [],
    'EQTL3': [],
    'EZTC3': [],
    'FLRY3': [],
    'GGBR4': ['GOAU4'],  # Metalúrgica Gerdau (GOAU4) owns Gerdau S.A. (GGBR4)
    'GOAU4': ['GGBR4'],
    'GGPS3': [],
    'GMAT3': [],
    'NTCO3': [],
    'HAPV3': [],
    'HYPE3': [],
    'IGTI11': [],
    'IRBR3': [],
    'ITSA4': ['ITUB4', 'ALPA4', 'DXCO3'],  # Itaúsa's holdings
    'ITUB4': ['ITSA4'],
    'JBSS3': [],
    'KLBN11': [],
    'RENT3': [],
    'LREN3': [],
    'LWSA3': [],
    'MGLU3': [],
    'POMO4': [],
    'MRFG3': ['BRFS3'],
    'BEEF3': [],
    'MOVI3': [],
    'MRVE3': [],
    'MULT3': [],
    'PCAR3': [],
    'PETR3': ['BRKM5', 'VBBR3'],  # Petrobras's holdings
    'PETR4': ['BRKM5', 'VBBR3'],
    'RECV3': [],
    'PRIO3': [],
    'PETZ3': [],
    'PSSA3': [],
    'RADL3': [],
    'RAIZ4': [],
    'RDOR3': [],
    'RAIL3': [],
    'SBSP3': [],
    'SANB11': [],
    'STBP3': [],
    'SMTO3': [],
    'CSNA3': ['CMIN3'],
    'SLCE3': [],
    'SMFT3': [],
    'SUZB3': [],
    'TAEE11': ['CMIG4'],
    'VIVT3': [],
    'TEND3': [],
    'TIMS3': [],
    'TOTS3': [],
    'TRPL4': [],
    'UGPA3': [],
    'USIM5': [],
    'VALE3': ['BRAP4'],
    'VAMO3': [],
    'VBBR3': ['PETR3'],
    'VIVA3': [],
    'WEGE3': [],
    'YDUQ3': []
}

customer_supplier_correlation = {
    'ALOS3': [],
    'ALPA4': ['BRKM5'],  # Alpargatas (ALPA4) uses materials from Braskem (BRKM5)
    'ABEV3': ['PETR4'],  # Ambev (ABEV3) relies on suppliers like Petrobras (PETR4) for energy
    'AMBP3': ['PETR4'],  # Ambipar (AMBP3) provides services to Petrobras (PETR4)
    'ASAI3': ['CRFB3'],  # Assaí (ASAI3) serves as a supplier to Carrefour (CRFB3)
    'AURE3': [],
    'AZUL4': ['PETR4'],  # Azul (AZUL4) relies heavily on fuel supplied by Petrobras (PETR4)
    'AZZA3': [],
    'B3SA3': [],
    'BBSE3': [],
    'BBDC3': [],
    'BBDC4': [],
    'BRAP4': ['VALE3'],  # Bradespar (BRAP4) is an investor in Vale (VALE3), financially tied to its performance
    'BBAS3': [],
    'BRKM5': ['PETR4', 'GGBR4'],  # Braskem (BRKM5) depends on raw materials from Petrobras (PETR4) and supplies Gerdau (GGBR4)
    'BRAV3': [],
    'BRFS3': ['JBSS3'],  # BRF (BRFS3) shares facilities and supplies with JBS (JBSS3)
    'BPAC11': [],
    'CXSE3': [],
    'CRFB3': ['ASAI3'],  # Carrefour (CRFB3) sources from Assaí (ASAI3)
    'CCRO3': [],
    'CMIG4': ['VALE3'],  # Cemig (CMIG4) supplies electricity crucial to Vale (VALE3) operations
    'COGN3': [],
    'CSMG3': [],
    'CPLE3': [],
    'CPLE6': [],
    'CSAN3': ['PETR4'],  # Cosan (CSAN3) works closely with Petrobras (PETR4) for energy production
    'CPFE3': [],
    'CMIN3': [],
    'CURY3': [],
    'CVCB3': [],
    'CYRE3': ['GGBR4'],  # Cyrela (CYRE3) relies on steel from Gerdau (GGBR4)
    'DXCO3': [],
    'DIRR3': [],
    'ECOR3': [],
    'ELET3': [],
    'ELET6': [],
    'EMBR3': ['PETR4'],  # Embraer (EMBR3) requires fuel supply from Petrobras (PETR4)
    'ENGI11': [],
    'ENEV3': [],
    'EGIE3': [],
    'EQTL3': [],
    'EZTC3': ['GGBR4'],  # EZTEC (EZTC3) depends on Gerdau (GGBR4) for construction steel
    'FLRY3': [],
    'GGBR4': ['BRKM5'],  # Gerdau (GGBR4) uses petrochemical products from Braskem (BRKM5)
    'GOAU4': ['BRKM5'],  # Metalúrgica Gerdau (GOAU4) uses materials from Braskem (BRKM5)
    'GGPS3': [],
    'GMAT3': [],
    'NTCO3': [],
    'HAPV3': [],
    'HYPE3': [],
    'IGTI11': [],
    'IRBR3': [],
    'ITSA4': [],
    'ITUB4': [],
    'JBSS3': ['BRFS3', 'RAIZ4'],  # JBS depends on BRF (BRFS3) for some production facilities, Raízen (RAIZ4) for fuel
    'KLBN11': ['VALE3'],  # Klabin (KLBN11) supplies packaging products for Vale's exports
    'RENT3': [],
    'LREN3': [],
    'LWSA3': [],
    'MGLU3': [],
    'POMO4': [],
    'MRFG3': ['BEEF3'],  # Marfrig (MRFG3) has ties with Minerva (BEEF3) in shared supply networks
    'BEEF3': ['MRFG3'],  # Minerva depends on Marfrig for certain distribution networks
    'MOVI3': [],
    'MRVE3': ['GGBR4'],  # MRV (MRVE3) sources steel from Gerdau (GGBR4) for construction
    'MULT3': [],
    'PCAR3': [],
    'PETR3': ['GGBR4', 'BRKM5'],  # Petrobras (PETR3) supplies to both Braskem (BRKM5) and Gerdau (GGBR4)
    'PETR4': ['GGBR4', 'AZUL4'],  # Petrobras supplies fuel and petrochemical products to Gerdau and Azul (AZUL4)
    'RECV3': [],
    'PRIO3': [],
    'PETZ3': [],
    'PSSA3': [],
    'RADL3': [],
    'RAIZ4': ['JBSS3', 'BRFS3'],  # Raízen provides energy to food processors like JBS and BRF
    'RDOR3': [],
    'RAIL3': ['VALE3'],  # Rumo (RAIL3) is responsible for logistics for Vale (VALE3)
    'SBSP3': [],
    'SANB11': [],
    'STBP3': [],
    'SMTO3': [],
    'CSNA3': [],
    'SLCE3': [],
    'SMFT3': [],
    'SUZB3': ['VALE3'],  # Suzano (SUZB3) supplies pulp for Vale's packaging
    'TAEE11': [],
    'VIVT3': [],
    'TEND3': [],
    'TIMS3': [],
    'TOTS3': [],
    'TRPL4': [],
    'UGPA3': [],
    'USIM5': [],
    'VALE3': ['BRAP4', 'RAIL3'],  # Vale depends on logistics by Rumo and investments by Bradespar
    'VAMO3': [],
    'VBBR3': [],
    'VIVA3': [],
    'WEGE3': [],
    'YDUQ3': []
}

subsidiary_correlation = {
    'ALOS3': [],  # No direct subsidiary relationship
    'ALPA4': [],  # Alpargatas is part of Itaúsa, which also owns a stake in ITSA4
    'ABEV3': ['BBDC3', 'BBDC4'],  # Ambev is part of the Anheuser-Busch InBev group, which could influence financial moves
    'AMBP3': [],  # Ambipar operates independently
    'ASAI3': ['PCAR3'],  # Assaí was spun off from Pão de Açúcar (PCAR3) but may retain some correlation
    'AURE3': [],  # Aurelius has no listed parent company here
    'AZUL4': [],  # Azul operates as an independent airline, though market forces impact it
    'AZZA3': [],  # No subsidiary relationship
    'B3SA3': [],  # B3 is unique as the sole stock exchange in Brazil
    'BBSE3': ['BBAS3'],  # BB Seguridade is a subsidiary of Banco do Brasil (BBAS3)
    'BBDC3': [],  # Bradesco has subsidiaries but no other correlated listed stocks here
    'BBDC4': [],  # Same as BBDC3
    'BRAP4': ['VALE3'],  # Bradespar's holdings are heavily based in Vale
    'BBAS3': ['BBSE3'],  # Banco do Brasil is the parent of BB Seguridade
    'BRKM5': [],  # Braskem’s ownership involves Petrobras and Odebrecht interests
    'BRAV3': [],  # No specific parent or subsidiary
    'BRFS3': [],  # Operates independently in the food industry
    'BPAC11': [],  # BTG Pactual is an independent financial entity
    'CXSE3': [],  # Caixa Econômica operates with unique positioning
    'CRFB3': ['PCAR3'],  # Carrefour Brazil was initially connected to Pão de Açúcar but has divested
    'CCRO3': [],  # Operates independently in infrastructure
    'CMIG4': [],  # Cemig is a utility company without a parent
    'COGN3': ['YDUQ3'],  # Cogna competes in education, but no subsidiary relationship here
    'CSMG3': [],  # Companhia de Saneamento de Minas Gerais operates independently
    'CPLE3': [],  # Copel is a utility without specific parent stock
    'CPLE6': [],  # Same as CPLE3
    'CSAN3': ['RAIZ4'],  # Cosan holds interests in Raízen, among other ventures
    'CPFE3': [],  # CPFL is primarily a utility provider
    'CMIN3': ['CSNA3'],  # CSN Mineração is connected to CSN (CSNA3)
    'CURY3': ['MRVE3'],  # Cury is a subsidiary of MRV
    'CVCB3': [],  # CVC operates independently in tourism
    'CYRE3': [],  # Cyrela operates independently in real estate
    'DXCO3': [],  # Dexco operates in construction material independently
    'DIRR3': [],  # Direcional operates independently in real estate
    'ECOR3': [],  # Ecorodovias has unique infrastructure positioning
    'ELET3': [],  # Eletrobras operates independently in energy
    'ELET6': [],  # Same as ELET3
    'EMBR3': [],  # Embraer operates independently in aerospace
    'ENGI11': [],  # Energisa operates independently as a utility
    'ENEV3': [],  # Eneva is an independent energy company
    'EGIE3': [],  # Engie Brasil is part of the global Engie group
    'EQTL3': [],  # Equatorial operates independently as a utility
    'EZTC3': [],  # EZTEC operates independently in real estate
    'FLRY3': [],  # Fleury operates independently in healthcare
    'GGBR4': [],  # Gerdau operates independently
    'GOAU4': [],  # Gerdau’s subsidiary holding, connected to GGBR4
    'GGPS3': [],  # GPS operates independently
    'GMAT3': [],  # No parent or subsidiary company correlation
    'NTCO3': [],  # Natura operates independently though it owns Aesop and The Body Shop internationally
    'HAPV3': [],  # Hapvida operates independently
    'HYPE3': [],  # Hypera operates independently in pharmaceuticals
    'IGTI11': [],  # Iguatemi has a unique market in shopping centers
    'IRBR3': [],  # IRB Brasil operates independently in insurance
    'ITSA4': ['ITUB4'],  # Itaúsa has a strong stake in Itaú Unibanco
    'ITUB4': ['ITSA4'],  # Itaú Unibanco's controlling shares are in Itaúsa
    'JBSS3': [],  # JBS operates independently in the meat sector
    'KLBN11': [],  # Klabin operates independently in paper and pulp
    'RENT3': [],  # Localiza operates independently in car rental
    'LREN3': [],  # Lojas Renner operates independently in retail
    'LWSA3': [],  # Locaweb operates independently in tech
    'MGLU3': [],  # Magazine Luiza operates independently in retail
    'POMO4': [],  # Marcopolo operates independently
    'MRFG3': [],  # Marfrig operates independently in the meat sector
    'BEEF3': [],  # Minerva operates independently
    'MOVI3': [],  # Movida operates independently in car rental
    'MRVE3': ['CURY3'],  # MRV controls Cury in the real estate sector
    'MULT3': [],  # Multiplan operates independently in shopping centers
    'PCAR3': ['ASAI3'],  # Pão de Açúcar was the parent of Assaí until the split
    'PETR3': [],  # Petrobras operates independently, though with state ownership
    'PETR4': [],  # Same as PETR3
    'RECV3': [],  # Petrobras Distribuidora (BR Distribuidora) formerly part of Petrobras
    'PRIO3': [],  # PetroRio operates independently in oil and gas
    'PETZ3': [],  # Petz operates independently in retail
    'PSSA3': [],  # Porto Seguro operates independently in insurance
    'RADL3': [],  # Raia Drogasil operates independently in healthcare
    'RAIZ4': ['CSAN3'],  # Raízen is a joint venture with Cosan
    'RDOR3': [],  # Rede D’Or operates independently in healthcare
    'RAIL3': [],  # Rumo operates independently in logistics
    'SBSP3': [],  # Sabesp operates independently in water utilities
    'SANB11': [],  # Santander Brazil operates independently, though part of global Santander
    'STBP3': [],  # Santos Brasil operates independently in logistics
    'SMTO3': [],  # São Martinho operates independently in sugar and ethanol
    'CSNA3': ['CMIN3'],  # CSN has holdings in CSN Mineração (CMIN3)
    'SLCE3': [],  # SLC Agrícola operates independently in agriculture
    'SMFT3': [],  # Smiles operates independently in loyalty programs
    'SUZB3': [],  # Suzano operates independently in paper and pulp
    'TAEE11': [],  # Taesa operates independently in energy transmission
    'VIVT3': [],  # Telefônica operates independently in telecom
    'TEND3': [],  # Tenda operates independently in real estate
    'TIMS3': [],  # TIM operates independently in telecom
    'TOTS3': [],  # Totvs operates independently in software
    'TRPL4': [],  # Transmissão Paulista operates independently in energy
    'UGPA3': [],  # Ultrapar operates independently, though it has subsidiaries in fuel and logistics
    'USIM5': [],  # Usiminas operates independently in steel
    'VALE3': ['BRAP4'],  # Vale has strong influence from Bradespar (BRAP4) due to ownership stakes
    'VAMO3': [],  # Vamos operates independently in vehicle rental
    'VBBR3': [],  # Vibra Energia operates independently in energy
    'VIVA3': [],  # Vivara operates independently in jewelry
    'WEGE3': [],  # WEG operates independently in electronics
    'YDUQ3': [],  # Yduqs operates independently in education
}

geopolitical_correlation = {
    'ALOS3': [],  # Limited international exposure in healthcare
    'ALPA4': ['Asia'],  # Relies on Asian supply chains for footwear manufacturing
    'ABEV3': ['South America'],  # Exposure to South American economies, sensitive to regional instability
    'AMBP3': [],  # Limited international exposure in waste management
    'ASAI3': [],  # Primarily domestic operations in retail
    'AURE3': [],  # Limited to domestic mining activities
    'AZUL4': ['Global Fuel Market'],  # Impacted by global fuel prices and international travel trends
    'AZZA3': [],  # Limited to Brazilian market with minimal geopolitical exposure
    'B3SA3': [],  # Operates as a local exchange without direct international correlation
    'BBSE3': [],  # Domestic insurance market
    'BBDC3': [],  # Bradesco has domestic banking with minimal international risk exposure
    'BBDC4': [],  # Same as BBDC3
    'BRAP4': [],  # Holding company with limited direct international operations
    'BBAS3': [],  # Banco do Brasil with limited international risk
    'BRKM5': ['Asia', 'US'],  # Exports chemicals with exposure to the U.S. and Asian markets
    'BRAV3': [],  # Financial services with limited international exposure
    'BRFS3': ['Middle East', 'Asia'],  # Exports poultry to Asia and Middle Eastern countries
    'BPAC11': [],  # Investment bank with limited international exposure
    'CXSE3': [],  # Primarily domestic market with limited geopolitical risk
    'CRFB3': [],  # Domestic food retailer with limited international exposure
    'CCRO3': [],  # Operates in Brazil, limited exposure
    'CMIG4': [],  # Brazilian utility with no significant geopolitical risk
    'COGN3': ['Global EdTech Market'],  # Some international interest but primarily Brazilian
    'CSMG3': [],  # Water utility limited to Brazilian market
    'CPLE3': [],  # Local power company, limited exposure
    'CPLE6': [],  # Same as CPLE3
    'CSAN3': ['Global Fuel Market'],  # Exports ethanol, dependent on international fuel markets
    'CPFE3': [],  # Local utility, limited geopolitical exposure
    'CMIN3': ['Asia', 'China'],  # Iron ore exports sensitive to Chinese demand
    'CURY3': [],  # Domestic real estate with limited exposure
    'CVCB3': ['US', 'Europe'],  # Tourism exposed to international travel and tourism regulations
    'CYRE3': [],  # Domestic real estate with limited geopolitical impact
    'DXCO3': [],  # Building materials market limited to local scope
    'DIRR3': [],  # Limited to Brazilian real estate
    'ECOR3': [],  # Domestic toll road operator, limited geopolitical exposure
    'ELET3': [],  # Energy provider, mostly domestic
    'ELET6': [],  # Same as ELET3
    'EMBR3': ['Global', 'US', 'Europe'],  # Aerospace with significant exposure to U.S. and Europe
    'ENGI11': [],  # Domestic energy company with limited geopolitical risk
    'ENEV3': [],  # Local energy company, minimal geopolitical impact
    'EGIE3': [],  # Energy provider limited to Brazil
    'EQTL3': [],  # Local energy provider, minimal international risk
    'EZTC3': [],  # Real estate company with limited exposure
    'FLRY3': [],  # Healthcare provider with limited exposure
    'GGBR4': ['US', 'China'],  # Steel export markets exposed to U.S.-China trade relations
    'GOAU4': ['US', 'China'],  # Related to GGBR4, steel exposure to global markets
    'GGPS3': [],  # Limited geopolitical exposure in GPS services
    'GMAT3': [],  # Primarily domestic education market
    'NTCO3': ['US', 'Europe'],  # Global cosmetics market exposure, particularly in the U.S. and Europe
    'HAPV3': [],  # Healthcare provider with local market focus
    'HYPE3': ['South America'],  # Pharmaceutical exposure in South American markets
    'IGTI11': [],  # Domestic shopping mall market
    'IRBR3': [],  # Insurance provider, mostly domestic
    'ITSA4': [],  # Local financial holding company, minimal geopolitical exposure
    'ITUB4': [],  # Operates in financial services, primarily local with minimal exposure
    'JBSS3': ['US', 'China'],  # Exports to China and the U.S., impacted by trade regulations
    'KLBN11': ['China'],  # Paper and pulp exports highly dependent on Chinese demand
    'RENT3': [],  # Car rental with limited geopolitical exposure
    'LREN3': [],  # Domestic retail market
    'LWSA3': [],  # Cloud services with limited exposure
    'MGLU3': [],  # E-commerce with domestic market focus
    'POMO4': [],  # Bus manufacturer with limited international exposure
    'MRFG3': ['China', 'Middle East'],  # Meat exports exposed to Middle East and Asian markets
    'BEEF3': ['US', 'China'],  # Beef exports to U.S. and China
    'MOVI3': [],  # Limited to car rental market in Brazil
    'MRVE3': [],  # Real estate with limited international exposure
    'MULT3': [],  # Domestic shopping mall with limited international exposure
    'PCAR3': [],  # Domestic retail focus
    'PETR3': ['Global Oil Market'],  # Heavily impacted by global oil prices and Middle Eastern geopolitics
    'PETR4': ['Global Oil Market'],  # Same as PETR3
    'RECV3': ['Global Oil Market'],  # Tied to Petrobras, sensitive to oil market dynamics
    'PRIO3': ['Global Oil Market'],  # Oil market exposure, especially in global supply networks
    'PETZ3': [],  # Domestic retail for pet products
    'PSSA3': [],  # Local insurance market with minimal international exposure
    'RADL3': [],  # Domestic pharmacy chain with limited geopolitical risk
    'RAIZ4': ['Global Oil Market'],  # Cosan/Raízen with dependence on global oil dynamics
    'RDOR3': [],  # Healthcare provider limited to Brazilian market
    'RAIL3': [],  # Railway with domestic market exposure
    'SBSP3': [],  # Local water utility with minimal geopolitical risk
    'SANB11': [],  # Santander with limited exposure outside Brazil
    'STBP3': [],  # Logistics with some exposure to global supply chains but minimal risk
    'SMTO3': [],  # Sugar producer, limited international risk
    'CSNA3': ['Asia'],  # Exports steel, especially to China
    'SLCE3': ['China'],  # Agriculture exports sensitive to Chinese demand
    'SMFT3': [],  # Loyalty program company with limited geopolitical impact
    'SUZB3': ['China'],  # Pulp export with high exposure to Chinese market
    'TAEE11': [],  # Local energy transmission with minimal exposure
    'VIVT3': [],  # Telecom provider with limited international impact
    'TEND3': [],  # Real estate company with limited exposure
    'TIMS3': [],  # Telecom with limited international exposure
    'TOTS3': [],  # Technology services with local focus
    'TRPL4': [],  # Energy provider with limited exposure
    'UGPA3': ['Global Oil Market'],  # Ultrapar with ties to global oil market through fuel distribution
    'USIM5': ['China'],  # Exports steel, particularly to China
    'VALE3': ['China', 'US'],  # Mining company highly exposed to Chinese and global demand
    'VAMO3': [],  # Limited to Brazilian market for vehicle rentals
    'VBBR3': ['Global Oil Market'],  # Tied to global fuel market dynamics
    'VIVA3': [],  # Jewelry retailer with limited geopolitical exposure
    'WEGE3': ['Asia', 'US'],  # Electrical equipment with significant exports
    'YDUQ3': [],  # Education with minimal international exposure
}

uncomplete_stocks = ['CRFB3', 'VAMO3', 'GMAT3', 'RDOR3', 'CURY3', 'VIVA3', 'ALOS3', 'HAPV3', 'AZUL4', 'BRAV3', 'RECV3', 'CXSE3', 'AURE3', 'NTCO3', 'ASAI3', 'AMBP3', 'RAIZ4', 'IRBR3', 'BPAC11', 'SMFT3', 'RAIL3', 'CMIN3', 'MOVI3', 'GGPS3', 'PETZ3', 'VBBR3', 'LWSA3', 'IGTI11']

def adapt_geopolitical(dict_correlation:dict):
    # Create a new dictionary for subsidiary correlation
    new_dict = {}

    # Create a reverse mapping from geopolitical contexts to tickers
    geopolitical_to_tickers = {}
    for ticker, contexts in geopolitical_correlation.items():
        for context in contexts:
            if context not in geopolitical_to_tickers:
                geopolitical_to_tickers[context] = []
            geopolitical_to_tickers[context].append(ticker)

    # Populate the subsidiary correlation dictionary
    for ticker, contexts in geopolitical_correlation.items():
        related_tickers = set()
        for context in contexts:
            related_tickers.update(geopolitical_to_tickers.get(context, []))
        # Remove the current ticker from its related tickers
        related_tickers.discard(ticker)
        new_dict[ticker] = list(related_tickers)

    return new_dict


def build_corr_array(relations:dict):
    key_list:list = []
    key_list = list(relations['competitor_correlation'].keys())
    generate_ticker_csv(key_list)
    n = len(key_list)
    array = []
    for _, sub_dict in relations.items():
        arr = np.identity(n)
        for _, corr_list in sub_dict.items():
            for _, item in enumerate(corr_list):
                if item not in key_list: continue
                for _, jtem in enumerate(corr_list):
                    if jtem not in key_list: continue
                    arr[key_list.index(item)][key_list.index(jtem)] = 1
        array.append(arr)          
    return array

def filter_dict(relations:dict, toBeRemoved:list):
    for key in toBeRemoved:
        relations.pop(key, None)
    return relations

def generate_ticker_csv(key_list:list):
    with open('ticker_list.csv', mode='w', newline='') as file:
        writer = csv.writer(file)
        for key in key_list:
            writer.writerow([key])

new_geopolitical_correlation = adapt_geopolitical(geopolitical_correlation)

correlation_graph = {
   'competitor_correlation' : competitor_correlation,
   'ownership_correlation'  : ownership_correlation,
   'customer_supplier_correlation' : customer_supplier_correlation,
   'subsidiary_correlation' : subsidiary_correlation,
   'geopolitical_correlation' : new_geopolitical_correlation
}

for _, sub_dict in correlation_graph.items():
    filter_dict(sub_dict, uncomplete_stocks)

arr = build_corr_array(correlation_graph)
np.save("./gpt-correlation-new.npy",arr)
print(np.shape(arr))
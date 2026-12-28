#!/usr/bin/env python3
"""Police force / area configuration shared by every StreetLens build script.

Pick the force with the SL_FORCE environment variable or a --force-id=<id> argument
(default: cambridgeshire, which keeps the original public/data paths so existing
URLs keep working). Each further force writes to public/data/f/<id>/ and
public/feeds/<id>/.

To add a force: add an entry to FORCES (police.uk force id, district GSS codes with
their police.uk neighbourhood ids, and the area filters below), add the same
entry to FORCES in public/app.js, then run the build scripts with SL_FORCE=<id>.
"""
import os, sys, urllib.error

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

FORCES = {
    "cambridgeshire": {
        "name": "Cambridgeshire & Peterborough",
        "police": "Cambridgeshire Constabulary",
        "districts": {
            "E07000008": ("Cambridge", ["CamCity_City_Centre", "CamCity_East_City", "CamCity_North_City", "CamCity_South_City"]),
            "E07000009": ("East Cambridgeshire", ["East_Cambridgeshire"]),
            "E07000010": ("Fenland", ["March", "Wisbech"]),
            "E07000011": ("Huntingdonshire", ["Huntingdon_and_Yaxley", "St_Ives_and_Ramsey", "St_Neots"]),
            "E07000012": ("South Cambridgeshire", ["South_Cambridgeshire"]),
            "E06000031": ("Peterborough", ["Peterborough_Central", "Peterborough_City_Centre", "Peterborough_Eastern", "Peterborough_Northern", "Peterborough_Southern"]),
        },
        # Land Registry district names -> GSS code
        "lr_districts": {"CAMBRIDGE": "E07000008", "EAST CAMBRIDGESHIRE": "E07000009", "FENLAND": "E07000010",
                         "HUNTINGDONSHIRE": "E07000011", "SOUTH CAMBRIDGESHIRE": "E07000012", "CITY OF PETERBOROUGH": "E06000031"},
        "gias_las": ["Cambridgeshire", "Peterborough"],
        "naptan_areas": ["050", "059"],
        # postcode areas that can contain addresses in the force (filtered by LAD later where possible)
        "pc_areas": ["CB", "PE"],
        "pc_whole_areas": True,  # keep every CB/PE postcode (original behaviour)
        "nhs_pc_re": r"^(CB|PE|SG8|SG19|IP28|NR)",
        # lat0, lat1, lon0, lon1 (generous; used for rail stations and collision sanity filter)
        "bbox": (52.0, 52.75, -0.55, 0.55),
        "collision_bbox": (51.9, 52.9, -0.8, 0.6),
        "towns": ["Cambridge", "Peterborough", "Huntingdon", "St Neots", "St Ives", "Ely", "March", "Wisbech"],
        "min_crimes": 40000,
        "min_schools": 200,
        "min_stops": 2000,
        "alerts": ("eCops", "https://www.ecops.org.uk/"),
    },
    "northamptonshire": {
        "name": "Northamptonshire",
        "police": "Northamptonshire Police",
        "districts": {
            "E06000062": ("West Northamptonshire", ["ND1", "ND2", "ND3", "ND4", "NN1", "NN2", "NN3", "NN4", "NN5", "NN6", "NN7", "NN8", "NS1", "NS2", "NS3", "NS4"]),
            "E06000061": ("North Northamptonshire", ["EN1", "EN2", "EN3", "EN4", "EN5", "NC1", "NC2", "NK1", "NK2", "NK3", "NK4", "NK5", "NK6", "NW1", "NW2", "NW3", "NW4", "NW5"]),
        },
        "lr_districts": {"WEST NORTHAMPTONSHIRE": "E06000062", "NORTH NORTHAMPTONSHIRE": "E06000061"},
        "gias_las": ["West Northamptonshire", "North Northamptonshire"],
        "naptan_areas": ["280"],
        "pc_areas": ["NN", "MK", "OX", "CV", "LE", "PE"],
        "nhs_pc_re": r"^(NN|MK|OX|CV|LE|PE)",
        "bbox": (51.85, 52.75, -1.45, -0.15),
        "service_buffer_mi": 3,  # keep GPs, dentists and schools up to 3 miles beyond the force border (nearest-service accuracy)
        "collision_bbox": (51.85, 52.8, -1.5, -0.2),
        "towns": ["Northampton", "Kettering", "Corby", "Wellingborough", "Daventry", "Rushden", "Brackley", "Towcester", "Oundle", "Thrapston"],
        "min_crimes": 30000,
        "lsoa_range": (400, 520),
        "min_schools": 150,
        "min_stops": 1500,
        "min_rail": 5,
        "alerts": ("Northamptonshire Talking", "https://www.northamptonshiretalking.co.uk/"),
    },
    "bedfordshire": {
        "name": "Bedfordshire",
        "police": "Bedfordshire Police",
        "districts": {
            "E06000055": ("Bedford", ["BD2", "BD3", "BD5", "NU1", "NU2", "NU3", "NU4"]),
            "E06000056": ("Central Bedfordshire", ["CB1", "CB2", "CB3", "CB4", "CB5"]),
            "E06000032": ("Luton", ["LU1", "LU2", "LU3", "LU4", "LU5"]),
        },
        "lr_districts": {"BEDFORD": "E06000055", "CENTRAL BEDFORDSHIRE": "E06000056", "LUTON": "E06000032"},
        "gias_las": ["Bedford", "Central Bedfordshire", "Luton"],
        "naptan_areas": ["020", "021", "029"],
        "pc_areas": ["MK", "LU", "SG", "PE", "HP", "AL"],
        "nhs_pc_re": r"^(MK|LU|SG|PE|HP|AL)",
        "bbox": (51.70, 52.45, -0.85, 0.05),
        "service_buffer_mi": 3,
        "collision_bbox": (51.70, 52.45, -0.85, 0.05),
        "towns": ["Bedford", "Luton", "Dunstable", "Leighton Buzzard", "Biggleswade", "Flitwick", "Ampthill", "Sandy", "Houghton Regis", "Kempston", "Cranfield", "Stotfold", "Shefford", "Potton"],
        "min_crimes": 30000,
        "lsoa_range": (370, 480),
        "min_schools": 150,
        "min_stops": 1500,
        "min_rail": 5,
        "alerts": ("Beds Connected", "https://www.bedsconnected.co.uk/"),
    },
    "hertfordshire": {
        "name": "Hertfordshire",
        "police": "Hertfordshire Constabulary",
        "districts": {
            "E07000095": ("Broxbourne", ["K01", "K02", "K03"]),
            "E07000096": ("Dacorum", ["D01", "D02", "D03", "D04"]),
            "E07000242": ("East Hertfordshire", ["A01", "A02", "A03", "A04"]),
            "E07000098": ("Hertsmere", ["J01", "J02", "J03"]),
            "E07000099": ("North Hertfordshire", ["G01", "G02", "G03", "G04"]),
            "E07000240": ("St Albans", ["F01", "F02", "F03"]),
            "E07000243": ("Stevenage", ["E01", "E02", "E03"]),
            "E07000102": ("Three Rivers", ["C01", "C02", "C03"]),
            "E07000103": ("Watford", ["C04", "C05", "C06"]),
            "E07000241": ("Welwyn Hatfield", ["B01", "B02", "B03"]),
        },
        "lr_districts": {"BROXBOURNE": "E07000095", "DACORUM": "E07000096", "EAST HERTFORDSHIRE": "E07000242", "HERTSMERE": "E07000098",
                         "NORTH HERTFORDSHIRE": "E07000099", "ST ALBANS": "E07000240", "STEVENAGE": "E07000243", "THREE RIVERS": "E07000102",
                         "WATFORD": "E07000103", "WELWYN HATFIELD": "E07000241"},
        "gias_las": ["Hertfordshire"],
        "naptan_areas": ["210"],
        "pc_areas": ["AL", "SG", "HP", "WD", "EN", "CM", "LU", "HA"],
        "nhs_pc_re": r"^(AL|SG|HP|WD|EN|CM|LU|HA|CB|N[0-9]|NW|UB)",
        "bbox": (51.57, 52.12, -0.78, 0.23),
        "service_buffer_mi": 3,
        "collision_bbox": (51.57, 52.12, -0.78, 0.23),
        "towns": ["Watford", "St Albans", "Stevenage", "Hemel Hempstead", "Hatfield", "Welwyn Garden City", "Hertford", "Ware", "Bishop's Stortford",
                  "Hitchin", "Letchworth", "Baldock", "Royston", "Harpenden", "Berkhamsted", "Tring", "Cheshunt", "Hoddesdon", "Borehamwood",
                  "Potters Bar", "Rickmansworth", "Bushey", "Sawbridgeworth", "Radlett", "Kings Langley", "Abbots Langley", "Sandridge", "London Colney", "Buntingford", "Waltham Cross"],
        "min_crimes": 50000,
        "lsoa_range": (640, 760),
        "min_schools": 400,
        "max_schools": 1400,
        "min_stops": 3000,
        "max_stops": 14000,
        "min_rail": 20,
        "max_rail": 200,
        "max_gp": 400,
        "max_dentists": 600,
        "alerts": ("Herts Connected", "https://www.hertsconnected.co.uk/"),
    },
    "essex": {
        "name": "Essex",
        "police": "Essex Police",
        "districts": {
            "E07000066": ("Basildon", ["SA101", "SA102", "SA103", "SA104"]),
            "E07000067": ("Braintree", ["NA101", "NA102", "NA103", "NA104"]),
            "E07000068": ("Brentwood", ["WA101", "WA102", "WA103", "WA104"]),
            "E07000069": ("Castle Point", ["SB101", "SB102", "SB103", "SB104"]),
            "E07000070": ("Chelmsford", ["NB101", "NB102", "NB103", "NB104", "NB105"]),
            "E07000071": ("Colchester", ["NC101", "NC102", "NC103", "NC104"]),
            "E07000072": ("Epping Forest", ["WA201", "WA202", "WA203", "WA204"]),
            "E07000073": ("Harlow", ["WB101", "WB102", "WB103", "WB104"]),
            "E07000074": ("Maldon", ["NB201", "NB202", "NB203"]),
            "E07000075": ("Rochford", ["SB201", "SB202", "SB203", "SB204"]),
            "E07000076": ("Tendring", ["ND101", "ND102", "ND103", "ND104"]),
            "E07000077": ("Uttlesford", ["NA201", "NA202", "NA203", "NA204"]),
            "E06000033": ("Southend-on-Sea", ["SC101", "SC102", "SC103", "SC104"]),
            "E06000034": ("Thurrock", ["WC101", "WC102", "WC103", "WC104"]),
        },
        "lr_districts": {"BASILDON": "E07000066", "BRAINTREE": "E07000067", "BRENTWOOD": "E07000068", "CASTLE POINT": "E07000069",
                         "CHELMSFORD": "E07000070", "COLCHESTER": "E07000071", "EPPING FOREST": "E07000072", "HARLOW": "E07000073",
                         "MALDON": "E07000074", "ROCHFORD": "E07000075", "TENDRING": "E07000076", "UTTLESFORD": "E07000077",
                         "SOUTHEND-ON-SEA": "E06000033", "THURROCK": "E06000034"},
        "gias_las": ["Essex", "Southend-on-Sea", "Thurrock"],
        "naptan_areas": ["150", "158", "159"],
        "pc_areas": ["CM", "CO", "SS", "RM", "IG", "EN", "CB"],
        "nhs_pc_re": r"^(CM|CO|SS|RM|IG|EN|CB|IP|SG|E[0-9]|DA)",
        "bbox": (51.43, 52.12, -0.05, 1.32),
        "service_buffer_mi": 3,
        "collision_bbox": (51.43, 52.12, -0.05, 1.32),
        "towns": ["Chelmsford", "Colchester", "Southend-on-Sea", "Basildon", "Harlow", "Brentwood", "Billericay", "Wickford", "Grays", "Tilbury",
                  "Braintree", "Witham", "Clacton-on-Sea", "Harwich", "Frinton-on-Sea", "Maldon", "Saffron Walden", "Great Dunmow", "Stansted Mountfitchet",
                  "Epping", "Loughton", "Waltham Abbey", "Rayleigh", "Rochford", "Canvey Island", "Benfleet", "Leigh-on-Sea", "Shoeburyness",
                  "Burnham-on-Crouch", "Halstead", "South Woodham Ferrers", "Stanford-le-Hope", "Brightlingsea", "Walton-on-the-Naze", "Hockley",
                  "Buckhurst Hill", "Chigwell", "Ongar", "Coggeshall", "Manningtree", "Thaxted", "Pitsea", "Hadleigh", "Corringham", "South Ockendon"],
        "town_alias": {"Benfleet": "South Benfleet", "Ongar": "Chipping Ongar"},
        # OS Open Names puts these points away from the shopping centre; use the town-centre point instead
        "town_centres": {"Basildon": (51.5736, 0.4598), "Southend-on-Sea": (51.5390, 0.7128)},
        "min_crimes": 90000,
        "max_crimes": 260000,
        "max_stopsearch": 40000,
        "lsoa_range": (1050, 1300),
        "min_schools": 600,
        "max_schools": 1600,
        "min_stops": 6000,
        "max_stops": 22000,
        "min_rail": 30,
        "max_rail": 200,
        "max_gp": 500,
        "max_dentists": 800,
        "alerts": ("Essex Police Dispatch", "https://www.essex.police.uk/police-forces/essex-police/areas/essex-police/au/about-us/dispatch"),
    },
    "suffolk": {
        "name": "Suffolk",
        "police": "Suffolk Constabulary",
        "districts": {
            "E07000200": ("Babergh", ["S1", "S2", "W13", "W14", "W15", "W16", "W17"]),
            "E07000202": ("Ipswich", ["S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10", "S11", "S12"]),
            "E07000203": ("Mid Suffolk", ["E11", "W18", "W19", "W20"]),
            "E07000244": ("East Suffolk", ["E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "E9", "E10", "E12", "E13", "S13", "S14", "S15", "S16", "S17"]),
            "E07000245": ("West Suffolk", ["W1", "W2", "W3", "W4", "W5", "W6", "W7", "W8", "W9", "W10", "W11", "W12"]),
        },
        # Suffolk's police neighbourhoods cross council lines (e.g. Kesgrave and Bixley, Claydon and Copdock),
        # so district totals use each crime's nearest LSOA rather than its neighbourhood
        "district_by_point": True,
        "lr_districts": {"BABERGH": "E07000200", "IPSWICH": "E07000202", "MID SUFFOLK": "E07000203", "EAST SUFFOLK": "E07000244", "WEST SUFFOLK": "E07000245"},
        "gias_las": ["Suffolk"],
        "naptan_areas": ["390"],
        "pc_areas": ["IP", "CB", "CO", "NR"],
        "nhs_pc_re": r"^(IP|CB|CO|NR)",
        "bbox": (51.90, 52.60, 0.30, 1.80),
        "service_buffer_mi": 3,
        "collision_bbox": (51.90, 52.60, 0.30, 1.80),
        "towns": ["Bangor", "Caernarfon", "Holyhead", "Llangefni", "Amlwch", "Llandudno", "Colwyn Bay", "Conwy", "Abergele", "Rhyl", "Prestatyn", "Denbigh", "Ruthin", "Mold", "Flint", "Holywell", "Buckley", "Wrexham", "Porthmadog", "Pwllheli", "Blaenau Ffestiniog", "Dolgellau", "Bala", "Barmouth", "Tywyn", "Llangollen", "Betws-y-Coed", "Llanrwst", "Rhuddlan", "St Asaph", "Menai Bridge", "Beaumaris", "Bethesda", "Penygroes", "Harlech", "Chirk", "Ruabon", "Queensferry", "Shotton", "Connah's Quay"],
        "town_alias": {"Holyhead": "Caergybi", "Colwyn Bay": "Bae Colwyn", "Denbigh": "Dinbych", "Flint": "Y Fflint", "Buckley": "Bwcle", "Bala": "Y Bala", "Barmouth": "Abermaw", "Betws-y-Coed": "Betws-y-coed", "Menai Bridge": "Porthaethwy", "Beaumaris": "Biwmares", "Chirk": "Y Waun"},
        "min_crimes": 30000,
        "lsoa_range": (430, 520),
        "min_schools": 250,
        "max_schools": 900,
        "min_stops": 3000,
        "max_stops": 12000,
        "min_rail": 15,
        "max_rail": 80,
        "max_gp": 300,
        "max_dentists": 500,
        "min_stopsearch": 300,  # police.uk has no Suffolk stop and search after Nov 2025
        "alerts": ("Suffolk Connected", "https://www.suffolkconnected.org.uk/"),
    },
    "norfolk": {
        "name": "Norfolk",
        "police": "Norfolk Constabulary",
        "districts": {
            "E07000146": ("King's Lynn and West Norfolk", ["A11", "A12", "A13", "A21", "A22", "A23", "A31", "A32", "A33"]),
            "E07000143": ("Breckland", ["B11", "B12", "B13", "B21", "B22"]),
            "E07000147": ("North Norfolk", ["C11", "C12", "C13", "C21", "C22", "C23", "C24"]),
            "E07000149": ("South Norfolk", ["D11", "D12", "D13", "D14", "D15", "D21", "D22", "D23"]),
            "E07000144": ("Broadland", ["E11", "E12", "E13", "E14", "E21", "E22", "E23"]),
            "E07000148": ("Norwich", ["F11", "F21", "F31", "F41"]),
            "E07000145": ("Great Yarmouth", ["G11", "G12", "G13", "G14", "G21", "G22", "G23", "G24", "G25"]),
        },
        # Norwich's police neighbourhoods take in suburbs in Broadland and South Norfolk, so district totals use
        # each crime's nearest LSOA rather than its neighbourhood (as for Suffolk)
        "district_by_point": True,
        "lr_districts": {"KING'S LYNN AND WEST NORFOLK": "E07000146", "BRECKLAND": "E07000143", "NORTH NORFOLK": "E07000147", "SOUTH NORFOLK": "E07000149",
                         "BROADLAND": "E07000144", "NORWICH": "E07000148", "GREAT YARMOUTH": "E07000145"},
        "gias_las": ["Norfolk"],
        "naptan_areas": ["290"],
        "pc_areas": ["NR", "PE", "IP"],
        "nhs_pc_re": r"^(NR|PE|IP)",
        "bbox": (52.33, 53.00, 0.13, 1.78),
        "service_buffer_mi": 3,
        "collision_bbox": (52.33, 53.00, 0.13, 1.78),
        "towns": ["Norwich", "Great Yarmouth", "King's Lynn", "Thetford", "Dereham", "Wymondham", "Gorleston-on-Sea", "Cromer", "Sheringham", "North Walsham",
                  "Fakenham", "Swaffham", "Diss", "Attleborough", "Downham Market", "Hunstanton", "Aylsham", "Holt", "Wells-next-the-Sea", "Watton",
                  "Caister-on-Sea", "Costessey", "Hellesdon", "Sprowston", "Taverham", "Drayton", "Thorpe St Andrew", "Hethersett", "Long Stratton", "Harleston",
                  "Loddon", "Acle", "Stalham", "Reepham", "Poringland", "Brundall", "Hingham", "Wroxham", "Martham", "Heacham", "Mundesley", "Snettisham"],
        "town_alias": {},
        "min_crimes": 40000,
        "lsoa_range": (500, 640),
        "min_schools": 250,
        "max_schools": 900,
        "min_stops": 3000,
        "max_stops": 14000,
        "min_rail": 15,
        "max_rail": 80,
        "max_gp": 300,
        "max_dentists": 500,
        "min_stopsearch": 250,  # police.uk has no Norfolk stop and search after Nov 2025 (as Suffolk)
        "alerts": ("My Neighbourhood Updates", "https://www.myneighbourhoodupdates.co.uk/"),
    },
    "lincolnshire": {
        "name": "Lincolnshire",
        "police": "Lincolnshire Police",
        "districts": {
            "E07000136": ("Boston", ["NC28", "NC29", "NC30", "NC31", "NC32"]),
            "E07000137": ("East Lindsey", ["NC49", "NC50", "NC51", "NC52", "NC53", "NC54", "NC55", "NC56", "NC57", "NC58"]),
            "E07000138": ("Lincoln", ["NC10", "NC11", "NC12", "NC13", "NC14", "NC15", "NC16", "NC17", "NC18", "NC19", "NC20"]),
            "E07000139": ("North Kesteven", ["NC33", "NC34", "NC35", "NC36", "NC37", "NC38", "NC39"]),
            "E07000140": ("South Holland", ["NC21", "NC22", "NC23", "NC24", "NC25", "NC26", "NC27"]),
            "E07000141": ("South Kesteven", ["NC40", "NC41", "NC42", "NC43", "NC44", "NC45", "NC46", "NC47", "NC48"]),
            "E07000142": ("West Lindsey", ["NC01", "NC02", "NC03", "NC04", "NC05", "NC06", "NC07", "NC08", "NC09"]),
        },
        # Lincoln's neighbourhoods take in North Kesteven and West Lindsey edges (e.g. Bracebridge, Birchwood fringes),
        # so district totals use each crime's nearest LSOA. North and North East Lincolnshire are Humberside Police.
        "district_by_point": True,
        "lr_districts": {"BOSTON": "E07000136", "EAST LINDSEY": "E07000137", "LINCOLN": "E07000138", "NORTH KESTEVEN": "E07000139",
                         "SOUTH HOLLAND": "E07000140", "SOUTH KESTEVEN": "E07000141", "WEST LINDSEY": "E07000142"},
        "gias_las": ["Lincolnshire"],
        "naptan_areas": ["270"],
        "pc_areas": ["LN", "PE", "NG", "DN"],
        "nhs_pc_re": r"^(LN|PE|NG|DN)",
        "bbox": (52.63, 53.62, -0.83, 0.37),
        "service_buffer_mi": 3,
        "collision_bbox": (52.63, 53.62, -0.83, 0.37),
        "towns": ["Lincoln", "Grantham", "Boston", "Spalding", "Skegness", "Stamford", "Gainsborough", "Sleaford", "Louth", "North Hykeham",
                  "Bourne", "Mablethorpe", "Market Deeping", "Horncastle", "Holbeach", "Market Rasen", "Long Sutton", "Crowland", "Alford", "Spilsby",
                  "Woodhall Spa", "Coningsby", "Ruskington", "Bracebridge Heath", "Nettleham", "Welton", "Waddington", "Cherry Willingham", "Saxilby",
                  "Caistor", "Sutton-on-Sea", "Chapel St Leonards", "Ingoldmells", "Wainfleet All Saints", "Deeping St James", "Heckington",
                  "Metheringham", "Washingborough", "Sutton Bridge", "Kirton", "Wragby", "Billingborough"],
        "town_alias": {"Sutton-on-Sea": "Sutton on Sea"},
        "min_crimes": 35000,
        "lsoa_range": (420, 560),
        "min_schools": 250,
        "max_schools": 900,
        "min_stops": 3000,
        "max_stops": 14000,
        "min_rail": 10,
        "max_rail": 80,
        "max_gp": 300,
        "max_dentists": 500,
        "min_stopsearch": 300,  # police.uk has no Lincolnshire stop and search after Jan 2026
        "alerts": ("Lincolnshire Alert", "https://www.lincolnshirealert.co.uk/"),
    },
    "leicestershire": {
        "name": "Leicester, Leicestershire & Rutland",
        "police": "Leicestershire Police",
        "districts": {
            "E06000016": ("Leicester", ["NC04", "NC08", "NC66", "NC67", "NE09", "NE10", "NE11", "NE12", "NE13", "NE14", "NE15", "NE16", "NE17", "NE18", "NS49", "NS50", "NS51", "NS52", "NS68", "NW01", "NW02", "NW03", "NW05", "NW06"]),
            "E07000129": ("Blaby", ["NH19", "NH20", "NH21", "NH22", "NH23", "NH24"]),
            "E07000130": ("Charnwood", ["NL56", "NL57", "NL58", "NL59", "NL60", "NL61", "NL62", "NL63", "NL64", "NL65"]),
            "E07000131": ("Harborough", ["NA39", "NA40", "NA41", "NA42"]),
            "E07000132": ("Hinckley and Bosworth", ["NH25", "NH26", "NH27", "NH28", "NH29"]),
            "E07000133": ("Melton", ["NR30", "NR31", "NR32", "NR33", "NR34"]),
            "E07000134": ("North West Leicestershire", ["NN43", "NN44", "NN45", "NN46", "NN47"]),
            "E07000135": ("Oadby and Wigston", ["NA53", "NA54", "NA55"]),
            "E06000017": ("Rutland", ["NR35", "NR36", "NR37", "NR38"]),
        },
        # Leicester city neighbourhoods run into Blaby, Oadby and Wigston and Charnwood suburbs (Braunstone Town,
        # Glen Parva, Birstall, Thurmaston), so district totals use each crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"LEICESTER": "E06000016", "BLABY": "E07000129", "CHARNWOOD": "E07000130", "HARBOROUGH": "E07000131",
                         "HINCKLEY AND BOSWORTH": "E07000132", "MELTON": "E07000133", "NORTH WEST LEICESTERSHIRE": "E07000134",
                         "OADBY AND WIGSTON": "E07000135", "RUTLAND": "E06000017"},
        "gias_las": ["Leicestershire", "Leicester", "Rutland"],
        "naptan_areas": ["260", "269", "268"],
        "pc_areas": ["LE", "DE", "CV", "NG", "PE"],
        "nhs_pc_re": r"^(LE|DE|CV|NG|PE)",
        "bbox": (52.38, 52.98, -1.60, -0.42),
        "service_buffer_mi": 3,
        "collision_bbox": (52.38, 52.98, -1.60, -0.42),
        "towns": ["Leicester", "Loughborough", "Hinckley", "Coalville", "Wigston", "Melton Mowbray", "Market Harborough", "Oadby", "Ashby-de-la-Zouch",
                  "Lutterworth", "Shepshed", "Oakham", "Uppingham", "Syston", "Birstall", "Earl Shilton", "Barwell", "Burbage", "Enderby", "Narborough",
                  "Blaby", "Whetstone", "Braunstone Town", "Glenfield", "Groby", "Anstey", "Mountsorrel", "Sileby", "Castle Donington", "Ibstock",
                  "Measham", "Kegworth", "Market Bosworth", "Broughton Astley", "Countesthorpe", "Thurmaston", "Quorn", "Rothley", "Kibworth Harcourt",
                  "Desford", "Ratby", "Bottesford", "Asfordby", "Cottesmore"],
        "town_alias": {"Quorn": "Quorndon"},
        "min_crimes": 60000,
        "lsoa_range": (580, 760),
        "min_schools": 300,
        "max_schools": 1000,
        "min_stops": 3000,
        "max_stops": 14000,
        "min_rail": 5,
        "max_rail": 60,
        "max_gp": 300,
        "max_dentists": 500,
        "alerts": ("Neighbourhood Link", "https://www.neighbourhoodlink.co.uk/"),
    },
    "thames-valley": {
        "name": "Thames Valley",
        "police": "Thames Valley Police",
        "districts": {
            "E06000060": ("Buckinghamshire", ["N106", "N404", "N405", "N406", "N407", "N408", "N409", "N410", "N411", "N412", "N413", "N414", "N415", "N416", "N417", "N418", "N419", "N420", "N430", "N431", "N432", "N433", "N475", "N476", "N477", "N478"]),
            "E06000042": ("Milton Keynes", ["N337", "N434", "N435", "N436", "N438", "N439", "N440", "N441", "N442", "N443", "N444", "N445", "N446"]),
            "E06000037": ("West Berkshire", ["N200", "N469", "N470", "N471", "N472", "N473", "N474"]),
            "E06000036": ("Bracknell Forest", ["N289", "N305", "N421", "N422", "N423", "N424"]),
            "E06000040": ("Windsor and Maidenhead", ["N390", "N391", "N392", "N393", "N394", "N395", "N396"]),
            "E06000041": ("Wokingham", ["N397", "N398", "N399", "N400", "N401", "N402", "N403"]),
            "E06000038": ("Reading", ["N454", "N455", "N456", "N464", "N465", "N466", "N467", "N468"]),
            "E06000039": ("Slough", ["N457", "N458", "N459", "N460", "N461", "N462", "N463"]),
            "E07000177": ("Cherwell", ["N348", "N425", "N426", "N427", "N428", "N429"]),
            "E07000178": ("Oxford", ["N447", "N448", "N449", "N450", "N451", "N452", "N453"]),
            "E07000179": ("South Oxfordshire", ["N377", "N379", "N380", "N381", "N383"]),
            "E07000180": ("Vale of White Horse", ["N375", "N376", "N378", "N382"]),
            "E07000181": ("West Oxfordshire", ["N385", "N386", "N387", "N388", "N389"]),
        },
        # neighbourhoods do not all follow council lines (e.g. Reading's edges in Wokingham and West Berkshire,
        # Oxford's in Cherwell and South Oxfordshire), so district totals use each crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"BUCKINGHAMSHIRE": "E06000060", "MILTON KEYNES": "E06000042", "WEST BERKSHIRE": "E06000037", "BRACKNELL FOREST": "E06000036", "WINDSOR AND MAIDENHEAD": "E06000040", "WOKINGHAM": "E06000041", "READING": "E06000038", "SLOUGH": "E06000039", "CHERWELL": "E07000177", "OXFORD": "E07000178", "SOUTH OXFORDSHIRE": "E07000179", "VALE OF WHITE HORSE": "E07000180", "WEST OXFORDSHIRE": "E07000181"},
        "gias_las": ["Bracknell Forest", "Reading", "Slough", "West Berkshire", "Windsor and Maidenhead", "Wokingham", "Buckinghamshire", "Milton Keynes", "Oxfordshire"],
        "naptan_areas": ["030", "035", "036", "037", "038", "039", "040", "049", "340"],
        "pc_areas": ["RG", "SL", "HP", "MK", "OX", "GU", "NN", "SN", "UB", "WD", "LU", "CV", "GL"],
        "nhs_pc_re": r"^(RG|SL|HP|MK|OX|GU|NN|SN|UB|WD|LU|CV|GL)",
        "bbox": (51.32, 52.20, -1.72, -0.47),
        "service_buffer_mi": 3,
        "collision_bbox": (51.32, 52.20, -1.72, -0.47),
        "towns": ["Reading", "Oxford", "Milton Keynes", "Slough", "High Wycombe", "Aylesbury", "Maidenhead", "Bracknell", "Banbury", "Bicester",
                  "Windsor", "Wokingham", "Newbury", "Abingdon", "Didcot", "Witney", "Bletchley", "Thatcham", "Chesham", "Amersham",
                  "Marlow", "Henley-on-Thames", "Wantage", "Kidlington", "Woodley", "Earley", "Beaconsfield", "Buckingham", "Thame", "Wallingford",
                  "Carterton", "Newport Pagnell", "Sandhurst", "Crowthorne", "Princes Risborough", "Gerrards Cross", "Chipping Norton", "Ascot",
                  "Wolverton", "Stony Stratford", "Olney", "Winslow", "Faringdon", "Woodstock", "Wendover", "Hungerford", "Burnham", "Twyford", "Tilehurst"],
        "town_alias": {"Abingdon": "Abingdon-on-Thames"},
        "min_crimes": 120000,
        "max_crimes": 300000,
        "lsoa_range": (1300, 1650),
        "min_schools": 800,
        "max_schools": 2000,
        "min_stops": 9000,
        "max_stops": 20000,
        "min_rail": 40,
        "max_rail": 160,
        "max_gp": 400,
        "max_dentists": 900,
        "max_stopsearch": 40000,
        "alerts": ("Thames Valley Alert", "https://www.thamesvalleyalert.co.uk/"),
    },
    "nottinghamshire": {
        "name": "Nottinghamshire",
        "police": "Nottinghamshire Police",
        "districts": {
            "E06000018": ("Nottingham", ["31-38", "31-39", "31-40", "31-41", "31-42", "31-43", "31-44", "31-45", "31-46", "31-47", "31-48", "31-49", "31-50", "31-51", "31-52", "31-53", "31-54", "31-55", "31-56", "31-57"]),
            "E07000170": ("Ashfield", ["31-1", "31-2", "31-3", "31-4"]),
            "E07000171": ("Bassetlaw", ["31-10", "31-11", "31-12", "31-13", "31-14", "31-15"]),
            "E07000172": ("Broxtowe", ["31-32", "31-33", "31-34", "31-35", "31-36", "31-37"]),
            "E07000173": ("Gedling", ["31-27", "31-28", "31-29", "31-30", "31-31"]),
            "E07000174": ("Mansfield", ["31-5", "31-6", "31-7", "31-8", "31-9"]),
            "E07000175": ("Newark and Sherwood", ["31-16", "31-17", "31-18", "31-19", "31-20", "31-21"]),
            "E07000176": ("Rushcliffe", ["31-22", "31-23", "31-24", "31-25", "31-26"]),
        },
        # Nottingham city neighbourhoods run into Gedling, Broxtowe and Rushcliffe suburbs (Arnold, Carlton,
        # Beeston, West Bridgford edges), so district totals use each crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"NOTTINGHAM": "E06000018", "CITY OF NOTTINGHAM": "E06000018", "ASHFIELD": "E07000170", "BASSETLAW": "E07000171",
                         "BROXTOWE": "E07000172", "GEDLING": "E07000173", "MANSFIELD": "E07000174", "NEWARK AND SHERWOOD": "E07000175",
                         "RUSHCLIFFE": "E07000176"},
        "gias_las": ["Nottinghamshire", "Nottingham"],
        "naptan_areas": ["330", "339"],
        "pc_areas": ["NG", "S", "DN", "LE", "DE", "LN"],
        "nhs_pc_re": r"^(NG|S8|DN|LE1[12]|DE|LN)",
        "bbox": (52.78, 53.51, -1.35, -0.66),
        "service_buffer_mi": 3,
        "collision_bbox": (52.78, 53.51, -1.35, -0.66),
        "towns": ["Nottingham", "Mansfield", "Worksop", "Newark-on-Trent", "Sutton-in-Ashfield", "Beeston", "Hucknall", "Arnold", "Carlton", "West Bridgford", "Kirkby-in-Ashfield", "Retford", "Eastwood", "Stapleford", "Mansfield Woodhouse", "Bulwell", "Clifton", "Bingham", "Southwell", "Ollerton", "Edwinstowe", "Rainworth", "Clipstone", "Market Warsop", "Harworth", "Cotgrave", "Keyworth", "Ruddington", "Radcliffe on Trent", "East Leake", "Calverton", "Ravenshead", "Kimberley", "Chilwell", "Toton", "Netherfield", "Burton Joyce", "Blidworth", "Bilsthorpe", "Tuxford", "Collingham", "Balderton", "Selston", "Huthwaite", "Forest Town", "Lowdham", "Misterton", "Carlton in Lindrick"],
        "town_alias": {"Sutton-in-Ashfield": "Sutton in Ashfield"},
        "min_crimes": 70000,
        "lsoa_range": (620, 820),
        "min_schools": 300,
        "max_schools": 1000,
        "min_stops": 3000,
        "max_stops": 14000,
        "min_rail": 5,
        "max_rail": 60,
        "max_gp": 300,
        "max_dentists": 500,
        "alerts": ("Notts Alerts", "https://www.nottsalerts.co.uk/"),
    },
    "derbyshire": {
        "name": "Derbyshire",
        "police": "Derbyshire Constabulary",
        "districts": {
            "E06000015": ("Derby", ["SE01", "SE02", "SE03", "SE04", "SN01", "SN02", "SN03", "SN04", "SN05", "SW01", "SW02", "SW03", "SW04", "SW05"]),
            "E07000032": ("Amber Valley", ["NR01", "NR02", "NR03", "NR04", "NR06", "NR07", "NR08", "NR09", "NR10", "NR11", "NR12", "NR13"]),
            "E07000033": ("Bolsover", ["NE09", "NE10", "NE11", "NE12", "NE13", "NE14", "NE15", "NE16", "NE17", "NR05"]),
            "E07000034": ("Chesterfield", ["NT01", "NT02", "NT03", "NT04", "NT05", "NT06", "NT07", "NT08", "NT09", "NT10", "NT11"]),
            "E07000035": ("Derbyshire Dales", ["ND01", "ND02", "ND03", "ND04", "ND05", "ND06", "ND07", "ND08", "ND09", "ND10", "ND11", "ND12"]),
            "E07000036": ("Erewash", ["SK01", "SK02", "SK03", "SK04", "SK05", "SK06", "SK07", "SK08", "SK09", "SK10", "SK11"]),
            "E07000037": ("High Peak", ["NH01", "NH02", "NH03", "NH04", "NH05", "NH06", "NH07", "NH08", "NH09", "NH10", "NH11"]),
            "E07000038": ("North East Derbyshire", ["NE01", "NE02", "NE03", "NE04", "NE05", "NE06", "NE07", "NE08"]),
            "E07000039": ("South Derbyshire", ["SS01", "SS02", "SS03", "SS04", "SS05", "SS06"]),
        },
        # Derby city neighbourhoods run into Amber Valley, Erewash and South Derbyshire edges, and South Normanton
        # and Pinxton (Bolsover) sit in an Amber Valley section, so district totals use each crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"DERBY": "E06000015", "AMBER VALLEY": "E07000032", "BOLSOVER": "E07000033", "CHESTERFIELD": "E07000034", "DERBYSHIRE DALES": "E07000035", "EREWASH": "E07000036", "HIGH PEAK": "E07000037", "NORTH EAST DERBYSHIRE": "E07000038", "SOUTH DERBYSHIRE": "E07000039", "CITY OF DERBY": "E06000015"},
        "gias_las": ["Derbyshire", "Derby"],
        "naptan_areas": ["100", "109"],
        "pc_areas": ["DE", "S", "SK", "NG", "LE", "ST"],
        "nhs_pc_re": r"^(DE|S1[78]|S2[01]|S3[23]|S4[0-5]|S80|SK1[37]|SK2[23]|NG1[06]|NG19|NG20)",
        "bbox": (52.69, 53.55, -2.04, -1.16),
        "service_buffer_mi": 3,
        "collision_bbox": (52.69, 53.55, -2.04, -1.16),
        "towns": ["Derby", "Chesterfield", "Ilkeston", "Long Eaton", "Swadlincote", "Glossop", "Buxton", "Ripley", "Belper", "Heanor", "Alfreton", "Matlock", "Dronfield", "Staveley", "Bolsover", "Shirebrook", "Clay Cross", "Ashbourne", "Bakewell", "New Mills", "Chapel-en-le-Frith", "Whaley Bridge", "Hadfield", "Killamarsh", "Eckington", "Clowne", "Wirksworth", "Darley Dale", "Sandiacre", "Borrowash", "Mickleover", "Littleover", "Chaddesden", "Spondon", "Alvaston", "Melbourne", "Hilton", "Somercotes", "South Normanton", "Langley Mill", "Duffield", "Brimington", "Whitwell", "Creswell", "Tibshelf", "Hathersage", "Wingerworth", "Pinxton", "Kirk Hallam"],
        "town_alias": {},
        "min_crimes": 60000,
        "lsoa_range": (600, 800),
        "min_schools": 300,
        "max_schools": 1000,
        "min_stops": 4000,
        "max_stops": 15000,
        "min_rail": 10,
        "max_rail": 80,
        "max_gp": 300,
        "max_dentists": 500,
        "alerts": ("Derbyshire Alert", "https://www.derbyshirealert.co.uk/"),
    },
    "warwickshire": {
        "name": "Warwickshire",
        "police": "Warwickshire Police",
        "districts": {
            "E07000218": ("North Warwickshire", ["nwe", "nwn", "nws", "nww"]),
            "E07000219": ("Nuneaton and Bedworth", ["be", "bw", "nc", "ne", "nn", "ns", "nw"]),
            "E07000220": ("Rugby", ["rrc", "rrn", "rrs", "rtc", "rte", "rtn", "rtw"]),
            "E07000221": ("Stratford-on-Avon", ["an", "as", "ship", "sou", "st", "well"]),
            "E07000222": ("Warwick", ["KEN", "lsn", "lss", "lstc", "whit", "wrc", "wre", "wrw"]),
        },
        # a few neighbourhoods straddle council lines (e.g. Warwick Rural East/West, North Warwickshire edges
        # against Nuneaton), so district totals use each crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"NORTH WARWICKSHIRE": "E07000218", "NUNEATON AND BEDWORTH": "E07000219", "RUGBY": "E07000220", "STRATFORD-ON-AVON": "E07000221", "WARWICK": "E07000222"},
        "gias_las": ["Warwickshire"],
        "naptan_areas": ["420"],
        "pc_areas": ["CV", "B", "GL", "OX", "LE", "NN", "WR"],
        "nhs_pc_re": r"^(CV|B4[69]|B50|B7[689]|B80|B9[45]|GL5[56]|OX1[57]|OX7|WR11)",
        "bbox": (51.95, 52.70, -2.00, -1.17),
        "service_buffer_mi": 3,
        "collision_bbox": (51.95, 52.70, -2.00, -1.17),
        "towns": ["Nuneaton", "Rugby", "Leamington Spa", "Warwick", "Bedworth", "Stratford-upon-Avon", "Kenilworth", "Atherstone", "Coleshill", "Whitnash", "Southam", "Alcester", "Shipston-on-Stour", "Polesworth", "Kingsbury", "Wellesbourne", "Studley", "Bulkington", "Dordon", "Water Orton", "Hartshill", "Henley-in-Arden", "Bidford-on-Avon", "Kineton", "Long Itchington", "Dunchurch", "Wolston", "Brinklow", "Binley Woods", "Ryton-on-Dunsmore", "Cubbington", "Bishop's Tachbrook", "Harbury", "Wolvey", "Mancetter", "Baddesley Ensor", "Ansley", "Hampton Magna", "Lapworth", "Bishops Itchington", "Clifton upon Dunsmore", "Long Lawford", "Galley Common"],
        "town_alias": {"Leamington Spa": "Royal Leamington Spa", "Bishops Itchington": "Bishop's Itchington"},
        "min_crimes": 35000,
        "lsoa_range": (300, 420),
        "min_schools": 150,
        "max_schools": 900,
        "min_stops": 2000,
        "max_stops": 9000,
        "min_rail": 5,
        "max_rail": 130,  # bbox takes in south Birmingham, Solihull and Coventry stations near the border
        "max_gp": 250,
        "max_dentists": 400,
        "min_stopsearch": 0,  # Warwickshire publishes stop and search to police.uk with no locations at all
        "alerts": ("Warwickshire Connected", "https://www.warwickshireconnected.com/"),
    },
    "staffordshire": {
        "name": "Staffordshire & Stoke-on-Trent",
        "police": "Staffordshire Police",
        "districts": {
            "E06000021": ("Stoke-on-Trent", ["SC0", "SC1", "SC2", "SC3", "SC4", "SC5", "SC6", "SC7", "SC8", "SC9", "SCA", "SCB", "SCC", "SCD", "SCE", "SCF", "SG0", "SG1", "SG2", "SG3", "SG4", "SG5", "SG6", "SG7", "SG8", "SG9", "SGA", "SGB", "SGC", "SGD"]),
            "E07000192": ("Cannock Chase", ["WV0", "WV1", "WV2", "WV3", "WV4", "WV5", "WV6", "WV7"]),
            "E07000193": ("East Staffordshire", ["EP0", "EP1", "EP2", "EP3", "EP4", "EP5", "EP6", "EP7", "EP8"]),
            "E07000194": ("Lichfield", ["ER0", "ER1", "ER2", "ER3", "ER4", "ER5", "ER6", "ER7", "ER8"]),
            "E07000195": ("Newcastle-under-Lyme", ["NB0", "NB1", "NB2", "NB3", "NB4", "NB5", "NB6", "NB7"]),
            "E07000196": ("South Staffordshire", ["WX0", "WX1", "WX2", "WX3", "WX4", "WX5", "WX6", "WX7", "WX8"]),
            "E07000197": ("Stafford", ["WM0", "WM1", "WM2", "WM3", "WM4", "WM5", "WM6", "WM7", "WM8"]),
            "E07000198": ("Staffordshire Moorlands", ["NA0", "NA1", "NA2", "NA3", "NA4", "NA7", "NA8"]),
            "E07000199": ("Tamworth", ["EW0", "EW1", "EW2", "EW4", "EW5", "EW6", "EW7", "EW8"]),
        },
        # Stoke's neighbourhoods run into Newcastle-under-Lyme and Staffordshire Moorlands edges, so district totals
        # use each crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"STOKE-ON-TRENT": "E06000021", "CANNOCK CHASE": "E07000192", "EAST STAFFORDSHIRE": "E07000193", "LICHFIELD": "E07000194", "NEWCASTLE-UNDER-LYME": "E07000195", "SOUTH STAFFORDSHIRE": "E07000196", "STAFFORD": "E07000197", "STAFFORDSHIRE MOORLANDS": "E07000198", "TAMWORTH": "E07000199", "CITY OF STOKE-ON-TRENT": "E06000021"},
        "gias_las": ["Staffordshire", "Stoke-on-Trent"],
        "naptan_areas": ["380", "389"],
        "pc_areas": ["ST", "WS", "DE", "B", "WV", "DY", "SK", "CW", "TF"],
        "nhs_pc_re": r"^(ST|WS|DE1[3-5]|DE6|B7[4-9]|WV[5-9]|WV1[01]|DY[37]|SK17)",
        "bbox": (52.42, 53.23, -2.48, -1.58),
        "service_buffer_mi": 3,
        "collision_bbox": (52.42, 53.23, -2.48, -1.58),
        "towns": ["Hanley", "Stafford", "Newcastle-under-Lyme", "Burton upon Trent", "Tamworth", "Lichfield", "Cannock", "Longton", "Burslem", "Tunstall", "Fenton", "Rugeley", "Burntwood", "Leek", "Stone", "Uttoxeter", "Kidsgrove", "Biddulph", "Hednesford", "Cheadle", "Penkridge", "Codsall", "Wombourne", "Perton", "Kinver", "Eccleshall", "Great Wyrley", "Cheslyn Hay", "Norton Canes", "Fazeley", "Wilnecote", "Barton-under-Needwood", "Alrewas", "Tutbury", "Rolleston on Dove", "Audley", "Madeley", "Loggerheads", "Werrington", "Cheddleton", "Blythe Bridge", "Barlaston", "Shenstone", "Armitage", "Brewood", "Featherstone", "Chasetown", "Branston", "Meir", "Trentham"],
        "town_alias": {},
        "min_crimes": 60000,
        "max_crimes": 200000,
        "lsoa_range": (620, 820),
        "min_schools": 300,
        "max_schools": 1100,
        "min_stops": 4000,
        "max_stops": 16000,
        "min_rail": 10,
        "max_rail": 130,  # bbox takes in Black Country, Crewe and Derby-edge stations near the border
        "max_gp": 350,
        "max_dentists": 500,
        "alerts": ("Staffordshire Smart Alert", "https://www.staffordshiresmartalert.co.uk/"),
    },
    "west-midlands": {
        "name": "West Midlands",
        "police": "West Midlands Police",
        "districts": {
            "E08000025": ("Birmingham", ["BE001", "BE002", "BE003", "BE004", "BE005", "BE006", "BE007", "BE008", "BE009", "BE010", "BE011", "BE012", "BE013", "BE014", "BE015", "BE016", "BE017", "BE018", "BE019", "BE020", "BW001", "BW002", "BW003", "BW004", "BW005", "BW006", "BW007", "BW008", "BW010", "BW011", "BW012", "BW013", "BW014", "BW015", "BW016", "BW017", "BW018", "BW019", "BW020", "BW021", "BW022", "BW023", "BW024", "BW025"]),
            "E08000026": ("Coventry", ["CV002", "CV005", "CV010", "CV011", "CV012", "CV013", "CV014"]),
            "E08000027": ("Dudley", ["DY002", "DY003", "DY006", "DY007", "DY008", "DY009", "DY010", "DY011"]),
            "E08000028": ("Sandwell", ["SW001", "SW002", "SW003", "SW004", "SW005", "SW006"]),
            "E08000029": ("Solihull", ["SH001", "SH003", "SH004", "SH005", "SH007", "SH008", "SH098", "SH099"]),
            "E08000030": ("Walsall", ["WS001", "WS002", "WS003", "WS004", "WS005", "WS006", "WS007", "WS008", "WS009"]),
            "E08000031": ("Wolverhampton", ["WV001", "WV003", "WV006", "WV009", "WV010", "WV011", "WV012"]),
        },
        # Birmingham, Coventry and Black Country neighbourhoods run across council lines in places (e.g. the
        # Birmingham Airport and NEC neighbourhoods, Oldbury/Rowley edges), so district totals use each crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"BIRMINGHAM": "E08000025", "COVENTRY": "E08000026", "CITY OF COVENTRY": "E08000026", "DUDLEY": "E08000027", "SANDWELL": "E08000028", "SOLIHULL": "E08000029", "WALSALL": "E08000030", "WOLVERHAMPTON": "E08000031", "CITY OF WOLVERHAMPTON": "E08000031", "CITY OF BIRMINGHAM": "E08000025"},
        "gias_las": ["Birmingham", "Coventry", "Dudley", "Sandwell", "Solihull", "Walsall", "Wolverhampton"],
        "naptan_areas": ["430"],
        "pc_areas": ["B", "CV", "DY", "WS", "WV"],
        "nhs_pc_re": r"^(B\d|CV[1-8]\s|DY[1-9]\s|WS([1-9]|10)\s|WV\d)",
        "bbox": (52.33, 52.70, -2.22, -1.41),
        "service_buffer_mi": 2,
        "collision_bbox": (52.33, 52.70, -2.22, -1.41),
        "towns": ["Birmingham", "Coventry", "Wolverhampton", "Dudley", "West Bromwich", "Walsall", "Solihull", "Sutton Coldfield", "Halesowen", "Stourbridge", "Smethwick", "Oldbury", "Wednesbury", "Tipton", "Bilston", "Willenhall", "Bloxwich", "Brierley Hill", "Darlaston", "Aldridge", "Brownhills", "Kingswinford", "Sedgley", "Wednesfield", "Tettenhall", "Cradley Heath", "Rowley Regis", "Erdington", "Kings Heath", "Selly Oak", "Northfield", "Acocks Green", "Shirley", "Chelmsley Wood", "Knowle", "Balsall Common", "Meriden", "Harborne", "Handsworth", "Small Heath", "Sparkhill", "Moseley", "Kingstanding", "Longbridge", "Castle Bromwich", "Digbeth", "Bearwood", "Earlsdon", "Foleshill", "Tile Hill"],
        "town_alias": {"Sutton Coldfield": "Royal Sutton Coldfield", "Kings Heath": "King's Heath"},
        "min_crimes": 220000,
        "max_crimes": 700000,
        "lsoa_range": (1550, 1800),
        "min_schools": 800,
        "max_schools": 3000,
        "min_stops": 7000,
        "max_stops": 20000,
        "min_rail": 40,
        "max_rail": 200,
        "max_gp": 900,
        "max_dentists": 1300,
        # dense: 0.05-degree point tiles reached ~660 KB in central Birmingham, so use 0.02 (B4 page loads ~45% fewer points)
        "tile_cell": 0.02,
        "max_stopsearch": 60000,  # ~25k located records a year, far more than smaller forces
        "alerts": ("WMNow", "https://www.wmnow.co.uk/"),
    },
    "west-mercia": {
        "name": "West Mercia (Worcestershire, Herefordshire & Shropshire)",
        "police": "West Mercia Police",
        "districts": {
            "E07000234": ("Bromsgrove", ["E05009827", "E05009829", "E05009831", "E05009835", "E05009849"]),
            "E07000235": ("Malvern Hills", ["E05007850", "E05007851", "E05007855", "E05007858", "E05007859", "E05007865"]),
            "E07000236": ("Redditch", ["E05007868", "E05007869", "E05007870", "E05007872", "E05007874", "E05007875", "E05007879"]),
            "E07000237": ("Worcester", ["E05007882", "E05007883", "E05007884", "E05007885", "E05007886", "E05007893"]),
            "E07000238": ("Wychavon", ["E05007895", "E05007899", "E05007908", "E05007917", "E05007921", "E05007922", "E05007923"]),
            "E07000239": ("Wyre Forest", ["E05010502", "E05010503", "E05010504", "E05010506", "E05010507", "E05010508", "E05010511"]),
            "E06000019": ("Herefordshire", ["E05009438", "E05009440", "E05009441", "E05009446", "E05009449", "E05009452", "E05009455", "E05009465", "E05009468", "E05009479"]),
            "E06000051": ("Shropshire", ["E05008137", "E05008141", "E05008143", "E05008145", "E05008150", "E05008153", "E05008154", "E05008159", "E05008164", "E05008169", "E05008174", "E05008178", "E05008188", "E05008190", "E05008191", "E05008194", "E05008196", "E05009281", "E05009282", "E05009286"]),
            "E06000020": ("Telford and Wrekin", ["E05009966", "E05009968", "E05009969", "E05009972", "E05009973", "E05009974", "E05009975", "E05009977", "E05009981", "E05009982", "E05009985", "E05009989", "E05009992", "E05009993"]),
        },
        # police neighbourhoods follow wards but towns sprawl across council lines (Redditch/Bromsgrove, Worcester's
        # edges in Malvern Hills and Wychavon), so district totals use each crime's nearest LSOA
        "district_by_point": True,
        "ad_alias": {"Herefordshire, County of": "Herefordshire"},
        "lr_districts": {"BROMSGROVE": "E07000234", "MALVERN HILLS": "E07000235", "REDDITCH": "E07000236", "WORCESTER": "E07000237", "WYCHAVON": "E07000238", "WYRE FOREST": "E07000239", "HEREFORDSHIRE": "E06000019", "COUNTY OF HEREFORDSHIRE": "E06000019", "SHROPSHIRE": "E06000051", "WREKIN": "E06000020", "TELFORD AND WREKIN": "E06000020"},
        "gias_las": ["Worcestershire", "Herefordshire, County of", "Shropshire", "Telford and Wrekin"],
        "naptan_areas": ["200", "209", "350", "359"],
        "pc_areas": ["WR", "HR", "SY", "TF", "DY", "B", "WV", "GL", "NP", "LD", "CW", "ST"],
        "nhs_pc_re": r"^(WR|HR|SY([1-9]|1[0-5])\s|TF|DY1[0-4]|DY[59]\s|B4[578]\s|B6[01]\s|B9[678]\s|WV1[56]\s|WV[57]\s|GL1[89]\s|NP25\s|LD[78]\s)",
        "bbox": (51.82, 53.00, -3.25, -1.75),
        "service_buffer_mi": 3,
        "collision_bbox": (51.82, 53.00, -3.25, -1.75),
        "towns": ["Worcester", "Telford", "Shrewsbury", "Hereford", "Redditch", "Kidderminster", "Bromsgrove", "Malvern", "Oswestry", "Evesham", "Droitwich Spa", "Bridgnorth", "Ludlow", "Leominster", "Ross-on-Wye", "Stourport-on-Severn", "Market Drayton", "Wellington", "Newport", "Whitchurch", "Ledbury", "Pershore", "Bewdley", "Madeley", "Oakengates", "Donnington", "Shifnal", "Wem", "Ellesmere", "Church Stretton", "Much Wenlock", "Broseley", "Craven Arms", "Bishop's Castle", "Cleobury Mortimer", "Tenbury Wells", "Bromyard", "Kington", "Upton-upon-Severn", "Hagley", "Catshill", "Wythall", "Alvechurch", "Broadway", "Highley", "Albrighton", "Dawley", "Hadley", "Ironbridge", "Belmont"],
        "town_alias": {"Upton-upon-Severn": "Upton upon Severn", "Malvern": "Great Malvern"},
        "min_crimes": 60000,
        "max_crimes": 250000,
        "lsoa_range": (700, 900),
        "min_schools": 500,
        "max_schools": 2000,
        "min_stops": 7000,
        "max_stops": 16000,
        "min_rail": 20,
        "max_rail": 200,
        "max_gp": 600,
        "max_dentists": 900,
        "alerts": ("Neighbourhood Matters", "https://www.neighbourhoodmatters.co.uk/"),
    },
    "gloucestershire": {
        "name": "Gloucestershire",
        "police": "Gloucestershire Constabulary",
        "districts": {
            "E07000078": ("Cheltenham", ["AA1", "AA2", "AA3", "AA4", "AA5", "AA6", "AA7", "AB1", "AB2", "AB3", "AB4", "AB5", "AB6", "AB7"]),
            "E07000079": ("Cotswold", ["FA1", "FA2", "FA3", "FA4", "FA5", "FA6", "FA7", "FA8", "FA9"]),
            "E07000080": ("Forest of Dean", ["EA1", "EA2", "EA3", "EA4", "EA5"]),
            "E07000081": ("Gloucester", ["BA1", "BA2", "BA3", "BA4", "BB1", "BB2", "BB5", "BB6", "BB7", "BB8"]),
            "E07000082": ("Stroud", ["BB3", "BB4", "CA1", "CA2", "CA3", "CA4", "CB1", "CB2", "CB3", "CB4"]),
            "E07000083": ("Tewkesbury", ["DA1", "DA2", "DA3", "DA4", "DA5", "DA6", "DA7"]),
        },
        # Gloucester and Cheltenham suburbs spill into Tewkesbury and Stroud districts (Quedgeley, Brockworth,
        # Bishop's Cleeve, Churchdown), so district totals use each crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"CHELTENHAM": "E07000078", "COTSWOLD": "E07000079", "FOREST OF DEAN": "E07000080", "GLOUCESTER": "E07000081", "STROUD": "E07000082", "TEWKESBURY": "E07000083"},
        "gias_las": ["Gloucestershire"],
        "naptan_areas": ["160"],
        "pc_areas": ["GL", "HR", "WR", "OX", "SN", "BS", "NP", "CV"],
        "nhs_pc_re": r"^(GL|HR[89]\s|WR1[2-3]\s|OX7\s|OX18\s|SN6\s|SN16\s|BS35\s|NP16\s|NP25\s)",
        "bbox": (51.57, 52.12, -2.69, -1.61),
        "service_buffer_mi": 3,
        "collision_bbox": (51.57, 52.12, -2.69, -1.61),
        "towns": ["Gloucester", "Cheltenham", "Stroud", "Tewkesbury", "Cirencester", "Cinderford", "Coleford", "Lydney", "Dursley", "Stonehouse", "Nailsworth", "Wotton-under-Edge", "Bishop's Cleeve", "Winchcombe", "Moreton-in-Marsh", "Stow-on-the-Wold", "Bourton-on-the-Water", "Chipping Campden", "Tetbury", "Fairford", "Lechlade", "Newent", "Mitcheldean", "Quedgeley", "Brockworth", "Churchdown", "Hucclecote", "Longlevens", "Tuffley", "Painswick", "Minchinhampton", "Berkeley", "Cam", "Northleach", "Newnham", "Ruardean", "Bream", "Drybrook", "Longhope", "Charlton Kings", "Prestbury", "Up Hatherley", "Highnam", "Hardwicke", "Frampton on Severn", "Kingswood", "South Cerney", "Andoversford", "Toddington", "Sedbury"],
        "town_alias": {"Lechlade": "Lechlade-on-Thames"},
        "min_crimes": 30000,
        "max_crimes": 120000,
        "lsoa_range": (350, 450),
        "min_schools": 250,
        "max_schools": 900,
        "min_stops": 4000,
        "max_stops": 10000,
        "min_rail": 5,
        "max_rail": 80,
        "max_gp": 300,
        "max_dentists": 450,
        "alerts": ("Your Community Alerts", "https://www.yourcommunityalerts.co.uk/"),
    },
    "wiltshire": {
        "name": "Wiltshire & Swindon",
        "police": "Wiltshire Police",
        "districts": {
            "E06000030": ("Swindon", ["DA11", "DA12", "DA13", "DA16", "DA17", "DA18", "DA19", "DC15", "DC16", "DC17", "DC18", "DC19", "DC20", "DC21", "DE16", "DE17", "DE18", "DE19", "DE20", "DE21", "DE22", "DE23", "DN18", "DN19", "DN20", "DN23", "DN24", "DN25", "DN26", "DS11", "DS12", "DS13", "DS14", "DS15", "DS16", "DT11", "DT12", "DT13", "DT14", "DT15", "DT16", "DT17", "DT18", "DW17", "DW18", "DW19", "DW20", "DW21", "DW22", "DW23"]),
            "E06000054": ("Wiltshire", ["EA11", "EA12", "EB11", "EC11", "EC12", "ED11", "ED12", "ED13", "EF11", "EF12", "EG11", "EG12", "EH11", "EH12", "EH13", "EL11", "EL12", "EM11", "EM13", "EM14", "EN11", "EN12", "EO11", "EO12", "EO13", "EP11", "EP13", "EP14", "EP15", "EP16", "ER11", "ER12", "ES11", "ES12", "ES14", "ES15", "ES16", "ES17", "ET11", "ET12", "ET13", "ET14", "ET15", "ET16", "EU11", "EU12", "EV12", "EW11", "EW12", "EY11", "EY12", "EY13", "EZ11", "EZ13", "EZ14"]),
        },
        # Swindon's edges (e.g. Wroughton, Royal Wootton Bassett fringe) and Wiltshire neighbourhoods do not all follow
        # the council line, so district totals use each crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"SWINDON": "E06000030", "WILTSHIRE": "E06000054"},
        "gias_las": ["Swindon", "Wiltshire"],
        "naptan_areas": ["460", "468"],
        "pc_areas": ["SN", "SP", "BA", "RG", "GL", "BH", "OX"],
        "nhs_pc_re": r"^(SN|SP[1-57-9]\s|BA1[2-5]\s|BA[3]\s|RG17\s|GL[78]\s|BH24\s)",
        "bbox": (50.93, 51.71, -2.37, -1.47),
        "service_buffer_mi": 3,
        "collision_bbox": (50.93, 51.71, -2.37, -1.47),
        "towns": ["Bangor", "Caernarfon", "Holyhead", "Llangefni", "Amlwch", "Llandudno", "Colwyn Bay", "Conwy", "Abergele", "Rhyl", "Prestatyn", "Denbigh", "Ruthin", "Mold", "Flint", "Holywell", "Buckley", "Wrexham", "Porthmadog", "Pwllheli", "Blaenau Ffestiniog", "Dolgellau", "Bala", "Barmouth", "Tywyn", "Llangollen", "Betws-y-Coed", "Llanrwst", "Rhuddlan", "St Asaph", "Menai Bridge", "Beaumaris", "Bethesda", "Penygroes", "Harlech", "Chirk", "Ruabon", "Queensferry", "Shotton", "Connah's Quay"],
        "town_alias": {"Holyhead": "Caergybi", "Colwyn Bay": "Bae Colwyn", "Denbigh": "Dinbych", "Flint": "Y Fflint", "Buckley": "Bwcle", "Bala": "Y Bala", "Barmouth": "Abermaw", "Betws-y-Coed": "Betws-y-coed", "Menai Bridge": "Porthaethwy", "Beaumaris": "Biwmares", "Chirk": "Y Waun"},
        "min_crimes": 30000,
        "max_crimes": 120000,
        "lsoa_range": (380, 480),
        "min_schools": 250,
        "max_schools": 1000,
        "min_stops": 4000,
        "max_stops": 10000,
        "min_rail": 5,
        "max_rail": 80,
        "max_gp": 300,
        "max_dentists": 450,
        "alerts": ("Wiltshire and Swindon Community Messaging", "https://www.wiltsmessaging.co.uk/"),
    },
    "hampshire": {
        "name": "Hampshire & Isle of Wight",
        "police": "Hampshire & Isle of Wight Constabulary",
        "districts": {
            "E07000084": ("Basingstoke and Deane", ["12BB01", "12BB02", "12BB03", "12BB04", "12BB05", "12BL01", "12BL02", "12BL03"]),
            "E07000085": ("East Hampshire", ["8OL01", "8OL02", "8OL03", "8OP01", "8OP02", "8OP03", "8OW01", "8OW02", "8OW03"]),
            "E07000086": ("Eastleigh", ["10EE01", "10EE02", "10EE03", "10EH01", "10EH02"]),
            "E07000087": ("Fareham", ["3FF01", "3FF02", "3FP01", "3FP02"]),
            "E07000088": ("Gosport", ["4GG01", "4GG02", "4GG03", "4GG04"]),
            "E07000089": ("Hart", ["13HN01", "13HN02", "13HS01", "13HS02"]),
            "E07000090": ("Havant", ["7JH01", "7JH02", "7JH03", "7JL01", "7JW01", "7JW02"]),
            "E07000091": ("New Forest", ["1NE01", "1NE02", "1NE03", "1NW01", "1NW02", "1NW03"]),
            "E07000092": ("Rushmoor", ["14RA01", "14RA02", "14RF01", "14RF02", "14RF03", "14RF04"]),
            "E07000093": ("Test Valley", ["11TA01", "11TA02", "11TA03", "11TA04", "11TR01", "11TR02", "11TR03"]),
            "E07000094": ("Winchester", ["9WC01", "9WC02", "9WC03", "9WG01", "9WG02", "9WG03", "9WG04", "9WG05", "9WR01", "9WR02", "9WR03"]),
            "E06000045": ("Southampton", ["2SC01", "2SC02", "2SE01", "2SE02", "2SN01", "2SN02", "2SW01", "2SW02"]),
            "E06000044": ("Portsmouth", ["5PC01", "5PC02", "5PN01", "5PN02", "5PN03", "5PS01", "5PS02", "5PS03"]),
            "E06000046": ("Isle of Wight", ["6LE01", "6LE02", "6LE03", "6LS01", "6LS02", "6LS03", "6LW01", "6LW02", "6LW03"]),
        },
        # Southampton and Portsmouth suburbs run into Eastleigh, Test Valley, Fareham and Havant, so district totals
        # use each crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"BASINGSTOKE AND DEANE": "E07000084", "EAST HAMPSHIRE": "E07000085", "EASTLEIGH": "E07000086", "FAREHAM": "E07000087", "GOSPORT": "E07000088", "HART": "E07000089", "HAVANT": "E07000090", "NEW FOREST": "E07000091", "RUSHMOOR": "E07000092", "TEST VALLEY": "E07000093", "WINCHESTER": "E07000094", "SOUTHAMPTON": "E06000045", "CITY OF SOUTHAMPTON": "E06000045", "PORTSMOUTH": "E06000044", "CITY OF PORTSMOUTH": "E06000044", "ISLE OF WIGHT": "E06000046"},
        "gias_las": ["Hampshire", "Southampton", "Portsmouth", "Isle of Wight"],
        "naptan_areas": ["190", "198", "199", "230"],
        "pc_areas": ["SO", "PO", "GU", "RG", "SP", "BH"],
        "nhs_pc_re": r"^(SO|PO([1-9]|1[0-8]|3[0-9]|4[01])\s|GU(1[1-7]|3[0-5]|46|51|52)\s|RG(2[0-9]|2[1-8])\s|SP(6|1[01])\s|BH(2[3-5])\s)",
        "bbox": (50.56, 51.39, -1.97, -0.72),
        "service_buffer_mi": 3,
        "collision_bbox": (50.56, 51.39, -1.97, -0.72),
        "towns": ["Southampton", "Portsmouth", "Basingstoke", "Winchester", "Eastleigh", "Farnborough", "Aldershot", "Fareham", "Gosport", "Havant", "Waterlooville", "Andover", "Newport", "Ryde", "Fleet", "Petersfield", "Alton", "Romsey", "Lymington", "New Milton", "Ringwood", "Fordingbridge", "Totton", "Hedge End", "Chandler's Ford", "Bishop's Waltham", "Whitehill", "Bordon", "Cowes", "Sandown", "Shanklin", "Ventnor", "Yarmouth", "Hythe", "Southsea", "Cosham", "Emsworth", "Hayling Island", "Lee-on-the-Solent", "Stubbington", "Portchester", "Tadley", "Whitchurch", "Stockbridge", "Alresford", "Hook", "Yateley", "Brockenhurst", "Shirley", "Woolston"],
        "town_alias": {"Alresford": "New Alresford", "Hayling Island": "South Hayling"},
        "min_crimes": 90000,
        "max_crimes": 400000,
        "lsoa_range": (1150, 1400),
        "min_schools": 600,
        "max_schools": 2200,
        "min_stops": 7000,
        "max_stops": 18000,
        "min_rail": 40,
        "max_rail": 200,
        "max_gp": 600,
        "max_dentists": 1000,
        "max_stopsearch": 40000,
        # Southampton and Portsmouth are dense: finer point tiles, as for the West Midlands
        "tile_cell": 0.02,
        "alerts": ("Hampshire Alert", "https://www.hampshirealert.co.uk/"),
    },
    "dorset": {
        "name": "Dorset",
        "police": "Dorset Police",
        "districts": {
            "E06000058": ("Bournemouth, Christchurch and Poole", ["55.CB3001", "55.CE3001", "55.CE3002", "55.CN3001", "55.CN3002", "55.CP3001", "55.CR3001", "55.DK3001", "55.DK3002"]),
            "E06000059": ("Dorset", ["55.DF3001", "55.DF3002", "55.DH3001", "55.DH3002", "55.DS3001", "55.DS3002", "55.DT3001", "55.DU3001", "55.DU3002", "55.DU3003", "55.DW3001", "55.DW3002"]),
        },
        # BCP's edges (Corfe Mullen, Ferndown, West Parley, Highcliffe fringe) run into Dorset council area, so
        # district totals use each crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"BOURNEMOUTH, CHRISTCHURCH AND POOLE": "E06000058", "DORSET": "E06000059"},
        "gias_las": ["Bournemouth, Christchurch and Poole", "Dorset"],
        "naptan_areas": ["120", "128", "129"],
        "pc_areas": ["BH", "DT", "SP", "BA", "TA", "EX"],
        "nhs_pc_re": r"^(BH([1-9]|1[0-9]|2[0-3]|31)\s|DT([1-9]|1[01])\s|SP[78]\s)",
        "bbox": (50.50, 51.09, -2.97, -1.67),
        "service_buffer_mi": 3,
        "collision_bbox": (50.50, 51.09, -2.97, -1.67),
        "towns": ["Bournemouth", "Poole", "Christchurch", "Weymouth", "Dorchester", "Bridport", "Wimborne Minster", "Ferndown", "Verwood", "Swanage", "Wareham", "Shaftesbury", "Gillingham", "Sherborne", "Blandford Forum", "Lyme Regis", "Fortuneswell", "Sturminster Newton", "Corfe Mullen", "West Moors", "Highcliffe", "Boscombe", "Westbourne", "Kinson", "Parkstone", "Broadstone", "Hamworthy", "Upton", "Lytchett Matravers", "Wool", "Beaminster", "Crossways", "Bere Regis", "Puddletown", "Charminster", "Chickerell", "Stalbridge", "Wyke Regis", "Southbourne", "Winton", "Canford Heath", "Sandbanks", "Littlemoor", "Easton", "St Leonards", "Alderholt", "Burton Bradstock", "Charmouth", "Portesham", "Preston"],
        "town_alias": {"Parkstone": "Upper Parkstone"},
        "min_crimes": 30000,
        "max_crimes": 150000,
        "lsoa_range": (420, 560),
        "min_schools": 250,
        "max_schools": 1000,
        "min_stops": 4000,
        "max_stops": 9000,
        "min_rail": 10,
        "max_rail": 80,
        "max_gp": 300,
        "max_dentists": 450,
        "tile_cell": 0.02,
        "alerts": ("Dorset Alert", "https://www.dorsetalert.co.uk/"),
    },
    "surrey": {
        "name": "Surrey",
        "police": "Surrey Police",
        "districts": {
            "E07000207": ("Elmbridge", ["ELCO", "ELDH", "ELEC", "ELEM", "ELHE", "ELNW", "ELSW", "ELWC", "ELWE", "ELWM"]),
            "E07000208": ("Epsom and Ewell", ["EPCE", "EPEA", "EPNO", "EPNW", "EPSO", "EPWE"]),
            "E07000209": ("Guildford", ["GDAA", "GDAS", "GDEH", "GDGT", "GDMB", "GDOU", "GDPB", "GDPW", "GDSB", "GDSR", "GDST"]),
            "E07000210": ("Mole Valley", ["MVAS", "MVBF", "MVDT", "MVGC", "MVNL", "MVRE", "MVRW", "MVSL"]),
            "E07000211": ("Reigate and Banstead", ["RBCH", "RBHO", "RBHW", "RBME", "RBNO", "RBRE", "RBRN", "RBRT", "RBSE", "RBTB", "RBTW", "RBWO"]),
            "E07000212": ("Runnymede", ["RUAN", "RUAT", "RUCM", "RUEG", "RUET", "RUNH", "RURT", "RUTH", "RUVW"]),
            "E07000213": ("Spelthorne", ["SPAF", "SPSB", "SPSH", "SPSL", "SPST", "SPSU", "SPSW"]),
            "E07000214": ("Surrey Heath", ["SHCS", "SHFH", "SHMD", "SHOS", "SHSV"]),
            "E07000215": ("Tandridge", ["TNBG", "TNCV", "TNCW", "TNLD", "TNOL", "TNSB", "TNWT"]),
            "E07000216": ("Waverley", ["WVBS", "WVCE", "WVDA", "WVDR", "WVFB", "WVFT", "WVHG", "WVMW", "WVSC", "WVSU", "WVTE", "WVWB", "WVWT"]),
            "E07000217": ("Woking", ["WKBP", "WKGH", "WKMA", "WKMH", "WKNB", "WKOW", "WKSH", "WKWT"]),
        },
        # Neighbourhoods straddle borough edges (e.g. Ash Vale, Hindhead, Banstead/Epsom Downs), so district totals use
        # each crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"ELMBRIDGE": "E07000207", "EPSOM AND EWELL": "E07000208", "GUILDFORD": "E07000209", "MOLE VALLEY": "E07000210", "REIGATE AND BANSTEAD": "E07000211", "RUNNYMEDE": "E07000212", "SPELTHORNE": "E07000213", "SURREY HEATH": "E07000214", "TANDRIDGE": "E07000215", "WAVERLEY": "E07000216", "WOKING": "E07000217"},
        "gias_las": ["Surrey"],
        "naptan_areas": ["400"],
        "pc_areas": ["GU", "KT", "RH", "TW", "CR", "SM", "TN", "SL"],
        "nhs_pc_re": r"^(GU([1-9]|10|1[5689]|2[0-7])\s|KT([7-9]|1[0-9]|2[0-4])\s|RH[1-9]\s|TW(1[5-9]|20)\s|CR[36]\s|SM7\s)",
        "bbox": (51.06, 51.49, -0.86, 0.07),
        "service_buffer_mi": 3,
        "collision_bbox": (51.06, 51.49, -0.86, 0.07),
        "towns": ["Guildford", "Woking", "Epsom", "Ewell", "Staines-upon-Thames", "Camberley", "Redhill", "Reigate", "Leatherhead", "Dorking", "Farnham", "Godalming", "Haslemere", "Cranleigh", "Caterham", "Oxted", "Weybridge", "Walton-on-Thames", "Esher", "Cobham", "Addlestone", "Chertsey", "Egham", "Ashford", "Sunbury-on-Thames", "Shepperton", "Banstead", "Horley", "Frimley", "Bagshot", "Lightwater", "Ash", "Byfleet", "West Byfleet", "Knaphill", "East Molesey", "Hersham", "Ashtead", "Merstham", "Warlingham", "Lingfield", "Godstone", "Virginia Water", "Englefield Green", "Thames Ditton", "Claygate", "Bramley", "Chobham", "Hindhead", "Milford"],
        "town_alias": {},
        "min_crimes": 40000,
        "max_crimes": 200000,
        "lsoa_range": (650, 800),
        "min_schools": 350,
        "max_schools": 1400,
        "min_stops": 5000,
        "max_stops": 11000,
        "min_rail": 30,
        # the 3-mile buffer takes in many south-west London stations
        "max_rail": 350,
        "max_gp": 400,
        "max_dentists": 650,
        "tile_cell": 0.02,
        "alerts": ("In The Know", "https://www.intheknow.community/"),
    },
    "sussex": {
        "name": "Sussex",
        "police": "Sussex Police",
        "districts": {
            "E06000043": ("Brighton and Hove", ["CCE05015403", "CCE05015405", "CCE05015410", "CCE05015411", "CCE05015413", "CCE05015415", "CEE05015400", "CEE05015404", "CEE05015406", "CEE05015408", "CEE05015409", "CEE05015412", "CEE05015418", "CEE05015420", "CWE05015398", "CWE05015399", "CWE05015401", "CWE05015402", "CWE05015407", "CWE05015414", "CWE05015416", "CWE05015417", "CWE05015419"]),
            "E07000223": ("Adur", ["WWE05007562", "WWE05007563", "WWE05007564", "WWE05007565", "WWE05007566", "WWE05007567", "WWE05007568", "WWE05007569", "WWE05007570", "WWE05007571", "WWE05007572", "WWE05007573", "WWE05007574", "WWE05007575"]),
            "E07000224": ("Arun", ["WAE05009800", "WAE05009801", "WAE05009802", "WAE05009803", "WAE05009804", "WAE05009805", "WAE05009806", "WAE05009807", "WAE05009808", "WAE05009809", "WAE05009810", "WAE05009811", "WAE05009812", "WAE05009813", "WAE05009814", "WAE05009815", "WAE05009816", "WAE05009817", "WAE05009818", "WAE05009819", "WAE05009820", "WAE05009821", "WAE05009822"]),
            "E07000225": ("Chichester", ["WCE05011666", "WCE05011667", "WCE05011668", "WCE05011669", "WCE05011670", "WCE05011671", "WCE05011672", "WCE05011673", "WCE05011674", "WCE05011675", "WCE05011676", "WCE05011677", "WCE05011678", "WCE05011679", "WCE05011680", "WCE05011681", "WCE05011682", "WCE05011683", "WCE05011684", "WCE05011685", "WCE05011686"]),
            "E07000226": ("Crawley", ["GA1NH1", "WRE05012914", "WRE05012915", "WRE05012916", "WRE05012917", "WRE05012918", "WRE05012919", "WRE05012920", "WRE05012921", "WRE05012922", "WRE05012923", "WRE05012924", "WRE05012925", "WRE05012926"]),
            "E07000227": ("Horsham", ["WHE05011812", "WHE05011813", "WHE05011814", "WHE05011815", "WHE05011816", "WHE05011817", "WHE05011818", "WHE05011819", "WHE05011820", "WHE05011821", "WHE05011822", "WHE05011823", "WHE05011824", "WHE05011825", "WHE05011826", "WHE05011827", "WHE05011828", "WHE05011829", "WHE05011830", "WHE05011831", "WHE05011832", "WHE05011833"]),
            "E07000228": ("Mid Sussex", ["WME05014708", "WME05014709", "WME05014710", "WME05014711", "WME05014712", "WME05014713", "WME05014714", "WME05014715", "WME05014716", "WME05014717", "WME05014718", "WME05014719", "WME05014720", "WME05014721", "WME05014722", "WME05014723", "WME05014724", "WME05014725", "WME05014726", "WME05014727", "WME05014728", "WME05014729", "WME05014730", "WME05014731", "WME05014732", "WME05014733", "WME05014734"]),
            "E07000229": ("Worthing", ["WWE05007694", "WWE05007695", "WWE05007696", "WWE05007697", "WWE05007698", "WWE05007699", "WWE05007700", "WWE05007701", "WWE05007702", "WWE05007703", "WWE05007704", "WWE05007705", "WWE05007706"]),
            "E07000061": ("Eastbourne", ["EEE05011574", "EEE05011575", "EEE05011576", "EEE05011577", "EEE05011578", "EEE05011579", "EEE05011580", "EEE05011581", "EEE05011582"]),
            "E07000062": ("Hastings", ["EHE05011201", "EHE05011202", "EHE05011203", "EHE05011204", "EHE05011205", "EHE05011206", "EHE05011207", "EHE05011208", "EHE05011209", "EHE05011210", "EHE05011211", "EHE05011212", "EHE05011213", "EHE05011214", "EHE05011215", "EHE05011216"]),
            "E07000063": ("Lewes", ["ESE05011583", "ESE05011584", "ESE05011585", "ESE05011586", "ESE05011587", "ESE05011588", "ESE05011589", "ESE05011590", "ESE05011591", "ESE05011592", "ESE05011593", "ESE05011594", "ESE05011595", "ESE05011596", "ESE05011597", "ESE05011598", "ESE05011599", "ESE05011600", "ESE05011601", "ESE05011602", "ESE05011603"]),
            "E07000064": ("Rother", ["ERE05011604", "ERE05011605", "ERE05011606", "ERE05011607", "ERE05011608", "ERE05011609", "ERE05011610", "ERE05011611", "ERE05011612", "ERE05011613", "ERE05011614", "ERE05011615", "ERE05011616", "ERE05011617", "ERE05011618", "ERE05011619", "ERE05011620", "ERE05011621", "ERE05011622", "ERE05011623", "ERE05011624"]),
            "E07000065": ("Wealden", ["EWE05011625", "EWE05011626", "EWE05011627", "EWE05011628", "EWE05011629", "EWE05011630", "EWE05011631", "EWE05011632", "EWE05011633", "EWE05011634", "EWE05011635", "EWE05011636", "EWE05011637", "EWE05011638", "EWE05011639", "EWE05011640", "EWE05011641", "EWE05011642", "EWE05011643", "EWE05011644", "EWE05011645", "EWE05011646", "EWE05011647", "EWE05011648", "EWE05011649", "EWE05011650", "EWE05011651", "EWE05011652", "EWE05011653", "EWE05011654", "EWE05011655", "EWE05011656", "EWE05011657", "EWE05011658", "EWE05011659", "EWE05011660", "EWE05011661", "EWE05011662", "EWE05011663", "EWE05011664", "EWE05011665"]),
        },
        # Brighton and Hove runs into Adur and Lewes, and several neighbourhoods straddle district edges, so district
        # totals use each crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"BRIGHTON AND HOVE": "E06000043", "ADUR": "E07000223", "ARUN": "E07000224", "CHICHESTER": "E07000225", "CRAWLEY": "E07000226", "HORSHAM": "E07000227", "MID SUSSEX": "E07000228", "WORTHING": "E07000229", "EASTBOURNE": "E07000061", "HASTINGS": "E07000062", "LEWES": "E07000063", "ROTHER": "E07000064", "WEALDEN": "E07000065"},
        "gias_las": ["Brighton and Hove", "East Sussex", "West Sussex"],
        "naptan_areas": ["140", "149", "440"],
        "pc_areas": ["BN", "RH", "TN", "PO", "GU"],
        "nhs_pc_re": r"^(BN\d+\s|RH(1[0-9]|20)\s|TN([5-7]|19|2[0-2]|3[1-9]|40)\s|PO(1[89]|2[0-2])\s|GU2[89]\s)",
        "bbox": (50.71, 51.18, -0.97, 0.88),
        "service_buffer_mi": 3,
        "collision_bbox": (50.71, 51.18, -0.97, 0.88),
        "towns": ["Brighton", "Hove", "Crawley", "Worthing", "Eastbourne", "Hastings", "Bognor Regis", "Chichester", "Horsham", "Haywards Heath", "Burgess Hill", "Littlehampton", "Lewes", "Bexhill-on-Sea", "Shoreham-by-Sea", "East Grinstead", "Uckfield", "Seaford", "Newhaven", "Peacehaven", "Hailsham", "Crowborough", "Lancing", "Rustington", "Southwick", "Portslade", "Rottingdean", "Saltdean", "Battle", "Rye", "Arundel", "Midhurst", "Petworth", "Selsey", "Steyning", "Henfield", "Billingshurst", "Storrington", "Pulborough", "Heathfield", "Polegate", "Hurstpierpoint", "Cuckfield", "Ferring", "Angmering", "East Wittering", "Bosham", "Southwater", "Ringmer", "Wadhurst"],
        "town_alias": {"Portslade": "Portslade-by-Sea"},
        "min_crimes": 60000,
        "max_crimes": 300000,
        "lsoa_range": (950, 1200),
        "min_schools": 500,
        "max_schools": 2000,
        "min_stops": 8000,
        "max_stops": 18000,
        "min_rail": 50,
        "max_rail": 300,
        "max_gp": 600,
        "max_dentists": 1000,
        # Brighton and Hove is dense: finer point tiles
        "tile_cell": 0.02,
        "alerts": ("In The Know", "https://www.intheknow.community/"),
    },    "kent": {
        "name": "Kent",
        "police": "Kent Police",
        "districts": {
            "E07000105": ("Ashford", ["ZC11", "ZC14", "ZC15", "ZC16", "ZC17", "ZC18", "ZC19", "ZC21", "ZC22", "ZC23", "ZC24", "ZC25", "ZC26", "ZC28", "ZC29", "ZC32", "ZC36", "ZC37", "ZC38", "ZC41", "ZC42", "ZC43", "ZC44", "ZC46", "ZC51", "ZC60", "ZC61", "ZC62", "ZC63", "ZC64", "ZC65", "ZC66", "ZC67", "ZC68", "ZC69", "ZC70", "ZC71", "ZC72", "ZC73"]),
            "E07000106": ("Canterbury", ["ZA60", "ZA61", "ZA62", "ZA63", "ZA64", "ZA65", "ZA66", "ZA67", "ZA68", "ZA69", "ZA70", "ZA71", "ZA72", "ZA73", "ZA74", "ZA75", "ZA76", "ZA77", "ZA78", "ZA79", "ZA80"]),
            "E07000107": ("Dartford", ["XD12", "XD13", "XD14", "XD16", "XD17", "XD18", "XD35", "XD36", "XD60", "XD61", "XD62", "XD63", "XD64", "XD65", "XD66", "XD67", "XD68", "XD69", "XD70", "XD71"]),
            "E07000108": ("Dover", ["ZD11", "ZD12", "ZD13", "ZD19", "ZD24", "ZD27", "ZD28", "ZD32", "ZD33", "ZD34", "ZD60", "ZD61", "ZD62", "ZD63", "ZD64", "ZD65", "ZD66"]),
            "E07000109": ("Gravesham", ["XC11", "XC15", "XC16", "XC17", "XC21", "XC22", "XC32", "XC33", "XC35", "XC36", "XC37", "XC38", "XC39", "XC40", "XC41", "XC42", "XC43"]),
            "E07000110": ("Maidstone", ["YA11", "YA12", "YA13", "YA15", "YA16", "YA17", "YA18", "YA19", "YA21", "YA22", "YA23", "YA24", "YA25", "YA27", "YA28", "YA29", "YA32", "YA33", "YA35", "YA36", "YA37", "YA38"]),
            "E07000111": ("Sevenoaks", ["YC11", "YC12", "YC13", "YC14", "YC15", "YC23", "YC24", "YC25", "YC28", "YC29", "YC41", "YC43", "YC46", "YC53", "YC54", "YC60", "YC61", "YC62", "YC63", "YC64", "YC65", "YC66", "YC67", "YC68", "YC69", "YC74"]),
            "E07000112": ("Folkestone and Hythe", ["ZE60", "ZE61", "ZE62", "ZE63", "ZE64", "ZE65", "ZE66", "ZE67", "ZE68", "ZE69", "ZE70", "ZE71", "ZE72"]),
            "E07000113": ("Swale", ["XB13", "XB22", "XB25", "XB26", "XB27", "XB60", "XB61", "XB62", "XB63", "XB64", "XB65", "XB66", "XB67", "XB68", "XB69", "XB70", "XB71", "XB72", "XB73", "XB74", "XB75", "XB76", "XB77", "XB78"]),
            "E07000114": ("Thanet", ["ZB11", "ZB12", "ZB13", "ZB14", "ZB15", "ZB16", "ZB17", "ZB18", "ZB19", "ZB21", "ZB31", "ZB32", "ZB33", "ZB34", "ZB35", "ZB36", "ZB37", "ZB38", "ZB39", "ZB51", "ZB52", "ZB53", "ZB54"]),
            "E07000115": ("Tonbridge and Malling", ["YB11", "YB18", "YB23", "YB67", "YB68", "YB72", "YB73", "YB74", "YB77", "YB78", "YB79", "YB80", "YB81", "YB82", "YB83", "YB84", "YB85", "YB86", "YB87"]),
            "E07000116": ("Tunbridge Wells", ["YD11", "YD12", "YD14", "YD15", "YD16", "YD17", "YD18", "YD23", "YD24", "YD25", "YD27", "YD28", "YD31", "YD32"]),
            "E06000035": ("Medway", ["XA12", "XA14", "XA15", "XA19", "XA22", "XA32", "XA34", "XA35", "XA36", "XA37", "XA38", "XA52", "XA53", "XA54", "XA55", "XA56", "XA57", "XA58", "XA59", "XA60", "XA61", "XA62", "XA63", "XA64"]),
        },
        # Medway's towns run into Maidstone, Swale and Tonbridge and Malling, and some neighbourhoods straddle district
        # edges, so district totals use each crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"ASHFORD": "E07000105", "CANTERBURY": "E07000106", "DARTFORD": "E07000107", "DOVER": "E07000108", "GRAVESHAM": "E07000109", "MAIDSTONE": "E07000110", "SEVENOAKS": "E07000111", "FOLKESTONE AND HYTHE": "E07000112", "SWALE": "E07000113", "THANET": "E07000114", "TONBRIDGE AND MALLING": "E07000115", "TUNBRIDGE WELLS": "E07000116", "MEDWAY": "E06000035"},
        "gias_las": ["Kent", "Medway"],
        "naptan_areas": ["240", "249"],
        "pc_areas": ["ME", "CT", "TN", "DA", "BR"],
        "nhs_pc_re": r"^(ME([1-9]|1[0-9]|20)\s|CT([1-9]|1[0-9]|2[01])\s|TN([1-4]|[89]|1[0-8]|2[3-9]|30)\s|DA([1-4]|9|1[0-3])\s|BR8\s)",
        "bbox": (50.90, 51.50, -0.06, 1.46),
        "service_buffer_mi": 3,
        "collision_bbox": (50.90, 51.50, -0.06, 1.46),
        "towns": ["Maidstone", "Canterbury", "Chatham", "Rochester", "Gillingham", "Strood", "Dartford", "Gravesend", "Sevenoaks", "Tonbridge", "Royal Tunbridge Wells", "Ashford", "Folkestone", "Hythe", "Dover", "Deal", "Sandwich", "Margate", "Ramsgate", "Broadstairs", "Herne Bay", "Whitstable", "Faversham", "Sittingbourne", "Sheerness", "Minster", "Swanley", "Edenbridge", "West Malling", "Snodland", "Larkfield", "Aylesford", "Paddock Wood", "Cranbrook", "Tenterden", "New Romney", "Lydd", "Hawkinge", "Westgate-on-Sea", "Birchington", "Swanscombe", "Greenhithe", "Northfleet", "Rainham", "Walderslade", "Hoo", "Headcorn", "Westerham", "Southborough", "Queenborough"],
        "town_alias": {"Hoo": "Hoo St Werburgh"},
        "min_crimes": 80000,
        "max_crimes": 400000,
        "lsoa_range": (1050, 1300),
        "min_schools": 600,
        "max_schools": 2200,
        "min_stops": 7000,
        "max_stops": 20000,
        "min_rail": 60,
        "max_rail": 350,
        "max_gp": 700,
        "max_dentists": 1100,
        "max_stopsearch": 40000,
        "tile_cell": 0.02,
        "alerts": ("My Community Voice", "https://www.mycommunityvoicekent.co.uk/"),
    },    "avon-and-somerset": {
        "name": "Avon & Somerset",
        "police": "Avon and Somerset Police",
        "districts": {
            "E06000023": ("Bristol", ["BE110", "BE111", "BE161", "BE162", "BE163", "BE164", "BE165", "BE166", "BE182", "BE183", "BE185", "BE186", "BE190", "BE191", "BE192", "BE193", "BE194", "BN120", "BN121", "BN123", "BN151", "BN152", "BN153", "BN154", "BN170", "BN173", "BN174", "BN175", "BN195", "BN196", "BS104", "BS107", "BS108", "BS132", "BS133", "BS134", "BS135", "BS140", "BS141", "BS142", "BS143"]),
            "E06000022": ("Bath and North East Somerset", ["CS218", "CS219", "CS220", "CS221", "CS222", "CS223", "CS224", "CS225", "CS226"]),
            "E06000024": ("North Somerset", ["AN001", "AN002", "AN003", "AN004", "AN005", "AN006", "AN007", "AN008", "AN009", "AN010", "AN011", "AN012", "AN013", "AN014", "AN015"]),
            "E06000025": ("South Gloucestershire", ["CN201", "CN202", "CN203", "CN204", "CN205", "CN206", "CN207", "CN208", "CN209", "CN210", "CN211", "CN212", "CN213", "CN214", "CN215", "CN216", "CN217"]),
            "E06000066": ("Somerset", ["AE016", "AE017", "AE018", "AE019", "AE020", "AE021", "AE022", "AE023", "AE024", "AE025", "AE026", "AE027", "AE028", "AE029", "AE030", "AE031", "AE032", "AE033", "AE034", "AE035", "AE036", "AE037", "AW038", "AW039", "AW040", "AW041", "AW042", "AW043", "AW044", "AW045", "AW046", "AW047", "AW048", "AW049", "AW050", "AW051", "AW052", "AW053", "AW054", "AW055", "AW056"]),
        },
        # Bristol's suburbs run into South Gloucestershire and North Somerset, so district totals use each crime's
        # nearest LSOA
        "district_by_point": True,
        "lr_districts": {"BRISTOL": "E06000023", "CITY OF BRISTOL": "E06000023", "BATH AND NORTH EAST SOMERSET": "E06000022", "NORTH SOMERSET": "E06000024", "SOUTH GLOUCESTERSHIRE": "E06000025", "SOMERSET": "E06000066"},
        "ad_alias": {"Bristol, City of": "Bristol"},
        "gias_las": ["Bristol, City of", "Bath and North East Somerset", "North Somerset", "South Gloucestershire", "Somerset"],
        "naptan_areas": ["010", "017", "018", "019", "360"],
        "pc_areas": ["BS", "BA", "TA", "GL", "DT", "EX"],
        "nhs_pc_re": r"^(BS\d+\s|BA([1-9]|1[01]|16|2[0-2])\s|TA\d+\s)",
        "bbox": (50.82, 51.69, -3.86, -2.23),
        "service_buffer_mi": 3,
        "collision_bbox": (50.82, 51.69, -3.86, -2.23),
        "towns": ["Bristol", "Bath", "Weston-super-Mare", "Taunton", "Yeovil", "Bridgwater", "Clevedon", "Portishead", "Nailsea", "Keynsham", "Midsomer Norton", "Radstock", "Frome", "Wells", "Glastonbury", "Street", "Shepton Mallet", "Burnham-on-Sea", "Highbridge", "Minehead", "Chard", "Crewkerne", "Ilminster", "Wellington", "Wincanton", "Castle Cary", "Somerton", "Langport", "Cheddar", "Axbridge", "Thornbury", "Yate", "Chipping Sodbury", "Kingswood", "Filton", "Bradley Stoke", "Patchway", "Hanham", "Downend", "Winterbourne", "Saltford", "Congresbury", "Winscombe", "Watchet", "Williton", "Dulverton", "Bruton", "Avonmouth", "Clifton", "Bedminster"],
        "town_alias": {},
        "min_crimes": 70000,
        "max_crimes": 350000,
        "lsoa_range": (950, 1200),
        "min_schools": 600,
        "max_schools": 2200,
        "min_stops": 8000,
        "max_stops": 20000,
        "min_rail": 30,
        "max_rail": 250,
        "max_gp": 600,
        "max_dentists": 1000,
        "max_stopsearch": 40000,
        # Bristol is dense: finer point tiles
        "tile_cell": 0.02,
        "alerts": ("Community Alerts", "https://www.avonandsomerset.police.uk/apply/community-alerts/"),
    },    "devon-and-cornwall": {
        "name": "Devon & Cornwall",
        "police": "Devon & Cornwall Police",
        "districts": {
            "E07000040": ("East Devon", ["DEV.4065", "DEV.4066", "DEV.4067", "DEV.4068", "DEV.4069", "DEV.4070", "DEV.4083", "DEV.4084", "DEV.4085", "DEV.4086", "DEV.4087", "DEV.4088", "DEV.4089", "DEV.4090", "DEV.4091"]),
            "E07000041": ("Exeter", ["DEV.4050", "DEV.4051", "DEV.4052", "DEV.4053", "DEV.4054", "DEV.4055", "DEV.4056", "DEV.4057", "DEV.4058", "DEV.4059", "DEV.4060", "DEV.4061", "DEV.4062", "DEV.4063", "DEV.4064"]),
            "E07000042": ("Mid Devon", ["DEV.4071", "DEV.4072", "DEV.4073", "DEV.4074", "DEV.4075", "DEV.4076", "DEV.4077", "DEV.4078", "DEV.4079", "DEV.4080", "DEV.4081", "DEV.4082"]),
            "E07000043": ("North Devon", ["DEV.4092", "DEV.4093", "DEV.4094", "DEV.4095", "DEV.4096", "DEV.4097", "DEV.4098", "DEV.4099", "DEV.4100", "DEV.4101", "DEV.4102", "DEV.4103", "DEV.4104", "DEV.4105", "DEV.4106", "DEV.4107", "DEV.4108"]),
            "E07000044": ("South Hams", ["DEV.4001", "DEV.4002", "DEV.4003", "DEV.4004", "DEV.4005", "DEV.4006", "DEV.4007", "DEV.4008", "DEV.4009", "DEV.4010", "DEV.4011", "DEV.4012", "DEV.4039"]),
            "E07000045": ("Teignbridge", ["DEV.4037", "DEV.4038", "DEV.4040", "DEV.4041", "DEV.4042", "DEV.4043", "DEV.4044", "DEV.4045", "DEV.4046", "DEV.4047", "DEV.4048", "DEV.4049"]),
            "E07000046": ("Torridge", ["DEV.4109", "DEV.4110", "DEV.4111", "DEV.4112", "DEV.4113"]),
            "E07000047": ("West Devon", ["DEV.4013", "DEV.4014", "DEV.4015", "DEV.4016", "DEV.4017", "DEV.4018", "DEV.4019"]),
            "E06000026": ("Plymouth", ["PLY.4001", "PLY.4002", "PLY.4003", "PLY.4004", "PLY.4006", "PLY.4007", "PLY.4008", "PLY.4010", "PLY.4011", "PLY.4012", "PLY.4013", "PLY.4014", "PLY.4015", "PLY.4016", "PLY.4017", "PLY.4018", "PLY.4019", "PLY.4020", "PLY.4021", "PLY.4022", "PLY.4023", "PLY.4024", "PLY.4025", "PLY.4026", "PLY.4027", "PLY.4028", "PLY.4029", "PLY.4030", "PLY.4031", "PLY.4032", "PLY.4033", "PLY.4034", "PLY.4035", "PLY.4036", "PLY.4037", "PLY.4038", "PLY.4039", "PLY.4040", "PLY.4041"]),
            "E06000027": ("Torbay", ["DEV.4020", "DEV.4021", "DEV.4022", "DEV.4023", "DEV.4024", "DEV.4025", "DEV.4026", "DEV.4027", "DEV.4028", "DEV.4029", "DEV.4030", "DEV.4031", "DEV.4032", "DEV.4033", "DEV.4034", "DEV.4035", "DEV.4036"]),
            "E06000052": ("Cornwall", ["CIOS.4001", "CIOS.4002", "CIOS.4003", "CIOS.4004", "CIOS.4005", "CIOS.4006", "CIOS.4007", "CIOS.4008", "CIOS.4009", "CIOS.4010", "CIOS.4011", "CIOS.4012", "CIOS.4013", "CIOS.4014", "CIOS.4015", "CIOS.4016", "CIOS.4017", "CIOS.4018", "CIOS.4020", "CIOS.4021", "CIOS.4025", "CIOS.4026", "CIOS.4028", "CIOS.4030", "CIOS.4031", "CIOS.4032", "CIOS.4033", "CIOS.4034", "CIOS.4035", "CIOS.4036", "CIOS.4037", "CIOS.4038", "CIOS.4039", "CIOS.4040", "CIOS.4042", "CIOS.4044", "CIOS.4045", "CIOS.4046", "CIOS.4047", "CIOS.4048", "CIOS.4049", "CIOS.4050", "CIOS.4051", "CIOS.4052", "CIOS.4053", "CIOS.4054", "CIOS.4055", "CIOS.4056", "CIOS.4057", "CIOS.4058", "CIOS.4059", "CIOS.4060", "CIOS.4061", "CIOS.4062", "CIOS.4063", "CIOS.4064", "CIOS.4065", "CIOS.4066", "CIOS.4067", "CIOS.4068"]),
            "E06000053": ("Isles of Scilly", ["CIOS.4019"]),
        },
        # Exeter, Plymouth and Torbay suburbs run into neighbouring districts, so district totals use each crime's
        # nearest LSOA
        "district_by_point": True,
        "lr_districts": {"EAST DEVON": "E07000040", "EXETER": "E07000041", "MID DEVON": "E07000042", "NORTH DEVON": "E07000043", "SOUTH HAMS": "E07000044", "TEIGNBRIDGE": "E07000045", "TORRIDGE": "E07000046", "WEST DEVON": "E07000047", "PLYMOUTH": "E06000026", "TORBAY": "E06000027", "CORNWALL": "E06000052", "ISLES OF SCILLY": "E06000053", "CITY OF PLYMOUTH": "E06000026"},
        "gias_las": ["Devon", "Plymouth", "Torbay", "Cornwall", "Isles of Scilly"],
        "naptan_areas": ["080", "110", "118", "119"],
        "pc_areas": ["EX", "PL", "TQ", "TR", "TA", "DT"],
        "nhs_pc_re": r"^(EX\d+\s|PL\d+\s|TQ\d+\s|TR\d+\s)",
        # includes the Isles of Scilly (about 28 miles off Land's End)
        "bbox": (49.86, 51.25, -6.45, -2.88),
        "service_buffer_mi": 3,
        "collision_bbox": (49.86, 51.25, -6.45, -2.88),
        "towns": ["Exeter", "Plymouth", "Torquay", "Paignton", "Brixham", "Newton Abbot", "Teignmouth", "Dawlish", "Exmouth", "Sidmouth", "Honiton", "Axminster", "Seaton", "Cullompton", "Tiverton", "Crediton", "Barnstaple", "Bideford", "Ilfracombe", "Northam", "Great Torrington", "Holsworthy", "Okehampton", "Tavistock", "Totnes", "Dartmouth", "Kingsbridge", "Ivybridge", "Truro", "Newquay", "Falmouth", "Penzance", "St Ives", "Camborne", "Redruth", "St Austell", "Bodmin", "Liskeard", "Launceston", "Bude", "Saltash", "Torpoint", "Helston", "Hayle", "Wadebridge", "Padstow", "Looe", "Newlyn", "Hugh Town", "Ottery St Mary", "Cranbrook"],
        "town_alias": {},
        "min_crimes": 60000,
        "max_crimes": 300000,
        "lsoa_range": (950, 1250),
        "min_schools": 600,
        "max_schools": 2200,
        "min_stops": 12000,
        "max_stops": 25000,
        "min_rail": 40,
        "max_rail": 250,
        "max_gp": 600,
        "max_dentists": 1000,
        "max_stopsearch": 40000,
        "alerts": ("Devon and Cornwall Community Messaging", "https://community-messaging.dc.police.uk/"),
    },    "cheshire": {
        "name": "Cheshire",
        "police": "Cheshire Constabulary",
        "districts": {
            "E06000049": ("Cheshire East", ["AD09AD10", "BA01", "BA02BA03", "BA04", "BB01", "BB02", "BB03", "BC01", "BC02", "BC03", "BC04", "BC05", "BD01BD06", "BD02BD03", "BD04", "BD05", "BE01", "BE02BE05", "BE03", "BE04", "BE06BE07", "BE08", "CA01", "CA02CC01", "CA03", "CB01", "CB02", "CB03", "CB04CD04", "CB05", "CB06", "CB07", "CC02CC04", "CC03", "CD01", "CD02CD05", "CD03", "CD06", "CE01", "CE02CE03", "CE04", "CE05", "CE06"]),
            "E06000050": ("Cheshire West and Chester", ["AA01", "AA02", "AA03", "AB01AD08", "AB02", "AB03", "AB04", "AB05", "AB06", "AC01", "AC02AD01", "AC03", "AD02", "AD03", "AD04", "AD05AD06", "AD07", "IA01", "IA02", "IA03IB04", "IA04", "IB01", "IB02IB03", "IB05IB06", "IB07", "IB08", "IB09", "VA01", "VA02", "VA03", "VB01", "VB02", "VB03", "VB04", "VC01", "VC02", "VC03", "VC04"]),
            "E06000007": ("Warrington", ["DA01", "DB01", "DB02", "DB03", "DB04", "DC01", "DC02", "DC03", "DC04", "DD01", "DD02", "DD03", "DD04", "DD05", "DD06", "DE01", "DE02", "DE03", "DE04", "DE05", "DF01", "DF02", "DF03"]),
            "E06000006": ("Halton", ["GA01", "GA02", "GA03", "GB01", "GB02", "GB03GB04", "GB05", "GB06", "GB07", "KA01", "KA02", "KA03KB05", "KA04", "KB01KB02", "KB03", "KB04", "KB06", "KB07"]),
        },
        # Chester, Warrington and Runcorn/Widnes suburbs run across district lines, so district totals use each
        # crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"CHESHIRE EAST": "E06000049", "CHESHIRE WEST AND CHESTER": "E06000050", "WARRINGTON": "E06000007", "HALTON": "E06000006"},
        "gias_las": ["Cheshire East", "Cheshire West and Chester", "Warrington", "Halton"],
        "naptan_areas": ["060", "061", "068", "069"],
        "pc_areas": ["CH", "CW", "WA", "SK", "ST", "SY", "L", "M"],
        "nhs_pc_re": r"^(CH([1-4]|6[4-6])\s|CW([1-9]|1[0-2])\s|WA([1-8]|13|16)\s|SK(9|1[0-2])\s)",
        "bbox": (52.94, 53.49, -3.13, -1.97),
        "service_buffer_mi": 3,
        "collision_bbox": (52.94, 53.49, -3.13, -1.97),
        "towns": ["Chester", "Warrington", "Crewe", "Macclesfield", "Widnes", "Runcorn", "Ellesmere Port", "Northwich", "Wilmslow", "Congleton", "Winsford", "Nantwich", "Sandbach", "Middlewich", "Alsager", "Knutsford", "Poynton", "Frodsham", "Neston", "Helsby", "Holmes Chapel", "Bollington", "Alderley Edge", "Handforth", "Disley", "Tarporley", "Malpas", "Audlem", "Great Sankey", "Birchwood", "Lymm", "Culcheth", "Penketh", "Stockton Heath", "Kelsall", "Upton", "Blacon", "Hoole", "Great Boughton", "Little Neston", "Whitby", "Barnton", "Hartford", "Davenham", "Prestbury", "Wistaston", "Shavington", "Haslington", "Hale", "Woolston"],
        "town_alias": {"Great Boughton": "Boughton"},
        "min_crimes": 50000,
        "max_crimes": 250000,
        "lsoa_range": (580, 740),
        "min_schools": 300,
        "max_schools": 1200,
        "min_stops": 6000,
        "max_stops": 12000,
        "min_rail": 25,
        "max_rail": 300,  # the 3-mile buffer takes in Manchester and Liverpool stations
        "max_gp": 400,
        "max_dentists": 700,
        "max_stopsearch": 40000,
        "tile_cell": 0.02,
        "alerts": ("Cheshire Police Alert", "https://www.cheshirepolicealert.co.uk/"),
    },    "merseyside": {
        "name": "Merseyside",
        "police": "Merseyside Police",
        "districts": {
            "E08000011": ("Knowsley", ["LPK1A", "LPK1B", "LPK1C", "LPK1D", "LPK1E", "LPK1F", "LPK1G", "LPK1H", "LPK1I", "LPK1J", "LPK1K", "LPK1L", "LPK1M", "LPK1N", "LPK1O", "LPL2M"]),
            "E08000012": ("Liverpool", ["LPL1A", "LPL1B", "LPL1C", "LPL1D", "LPL1E", "LPL1F", "LPL1G", "LPL1H", "LPL1I", "LPL1J", "LPL1K", "LPL1L", "LPL1M", "LPL1N", "LPL1O", "LPL1P", "LPL1Q", "LPL1R", "LPL2A", "LPL2B", "LPL2C", "LPL2D", "LPL2E", "LPL2F", "LPL2G", "LPL2H", "LPL2I", "LPL2J", "LPL2K", "LPL2L", "LPL3A", "LPL3B", "LPL3C", "LPL3D", "LPL3E", "LPL3F", "LPL3G", "LPL3H", "LPL3I", "LPL3J", "LPL3K", "LPL3L", "LPL4A", "LPL4B", "LPL4C", "LPL4D", "LPL4E", "LPL4F", "LPL4G", "LPL4H", "LPL4I", "LPL4J", "LPL4K", "LPL4L", "LPL4M", "LPL4N", "LPL4O", "LPL5A", "LPL5B", "LPL5C", "LPL5D", "LPL5E", "LPL5F"]),
            "E08000014": ("Sefton", ["LPS1A", "LPS1B", "LPS1C", "LPS1D", "LPS1E", "LPS1F", "LPS1G", "LPS1H", "LPS1I", "LPS1J", "LPS1K", "LPS1L", "LPS1M", "LPS2N", "LPS2O", "LPS2P", "LPS2Q", "LPS2R", "LPS2S", "LPS2T", "LPS2U", "LPS2V"]),
            "E08000013": ("St. Helens", ["LPSH1A", "LPSH1B", "LPSH1C", "LPSH1D", "LPSH1E", "LPSH1F", "LPSH1G", "LPSH1H", "LPSH1I", "LPSH1J", "LPSH1K", "LPSH1L", "LPSH1M", "LPSH1N", "LPSH1O", "LPSH1P"]),
            "E08000015": ("Wirral", ["LPW1A", "LPW1B", "LPW1C", "LPW1D", "LPW1E", "LPW1F", "LPW1G", "LPW1H", "LPW1I", "LPW1K", "LPW2J", "LPW2L", "LPW2M", "LPW2N", "LPW2O", "LPW2P", "LPW2Q", "LPW2R", "LPW2S", "LPW2T", "LPW2U", "LPW2V"]),
        },
        # Liverpool's suburbs run into Knowsley and Sefton with no gaps, so district totals use each crime's
        # nearest LSOA
        "district_by_point": True,
        "lr_districts": {"KNOWSLEY": "E08000011", "LIVERPOOL": "E08000012", "CITY OF LIVERPOOL": "E08000012", "SEFTON": "E08000014", "ST HELENS": "E08000013", "ST. HELENS": "E08000013", "WIRRAL": "E08000015"},
        "gias_las": ["Knowsley", "Liverpool", "Sefton", "St. Helens", "Wirral"],
        "naptan_areas": ["280"],
        "pc_areas": ["L", "CH", "PR", "WA", "WN"],
        "nhs_pc_re": r"^(L([1-9]|[12]\d|3[0-8])\s|CH(4[1-9]|6[0-3])\s|PR[89]\s|WA(9|1[0-2])\s)",
        "bbox": (53.29, 53.70, -3.25, -2.57),
        "service_buffer_mi": 2,
        "collision_bbox": (53.29, 53.70, -3.25, -2.57),
        "towns": ["Liverpool", "Birkenhead", "Southport", "St Helens", "Bootle", "Wallasey", "Kirkby", "Huyton", "Prescot", "Halewood", "Crosby", "Formby", "Maghull", "Litherland", "Netherton", "Ainsdale", "Birkdale", "New Brighton", "Hoylake", "West Kirby", "Heswall", "Bebington", "Bromborough", "Moreton", "Upton", "Rock Ferry", "Newton-le-Willows", "Haydock", "Rainhill", "Eccleston", "Rainford", "Billinge", "Thatto Heath", "Garston", "Speke", "Allerton", "Woolton", "Toxteth", "Everton", "Anfield", "Walton", "Kirkdale", "Wavertree", "Childwall", "West Derby", "Croxteth", "Norris Green", "Aintree", "Waterloo", "Whiston"],
        "town_alias": {},
        "min_crimes": 80000,
        "max_crimes": 450000,
        "lsoa_range": (850, 1000),
        "min_schools": 400,
        "max_schools": 1500,
        "min_stops": 6000,
        "max_stops": 12000,
        "min_rail": 30,
        "max_rail": 250,
        "max_gp": 600,
        "max_dentists": 900,
        # dense like West Midlands: 0.02-degree point tiles keep central Liverpool pages light
        "tile_cell": 0.02,
        # Merseyside records far more stop and search than most forces
        "max_stopsearch": 150000,
        "alerts": ("Merseyside Police news", "https://www.merseyside.police.uk/news/merseyside/"),
    },
    "lancashire": {
        "name": "Lancashire",
        "police": "Lancashire Constabulary",
        "districts": {
            "E07000117": ("Burnley", ["BU1", "BU2", "BU3", "BU4", "BU5", "BU6", "BU7", "BU8", "BU9", "BU10", "BU11", "BU12", "BU13", "BU14", "BU15"]),
            "E07000118": ("Chorley", ["CH1", "CH2", "CH3", "CH4", "CH5", "CH6", "CH7", "CH8", "CH9", "CH10", "CH11", "CH12", "CH13", "CH14"]),
            "E07000119": ("Fylde", ["FY1", "FY2", "FY3", "FY4", "FY5", "FY6", "FY7", "FY8", "FY9", "FY10", "FY11", "FY12", "FY13", "FY14", "FY15", "FY16", "FY17"]),
            "E07000120": ("Hyndburn", ["HY1", "HY2", "HY3", "HY4", "HY5", "HY6", "HY7", "HY8", "HY9", "HY10", "HY11", "HY12", "HY13", "HY14", "HY15", "HY16"]),
            "E07000121": ("Lancaster", ["LA1", "LA2", "LA3", "LA4", "LA5", "LA6", "LA7", "LA8", "LA9", "LA10", "LA11", "LA12", "LA13", "LA14", "LA15", "LA16", "LA17", "LA18", "LA19", "LA20", "LA21", "LA22", "LA23", "LA24", "LA25", "LA26", "LA27"]),
            "E07000122": ("Pendle", ["PE1", "PE2", "PE3", "PE4", "PE5", "PE6", "PE7", "PE8", "PE9", "PE10", "PE11", "PE12"]),
            "E07000123": ("Preston", ["PR1", "PR2", "PR3", "PR4", "PR5", "PR6", "PR7", "PR8", "PR9", "PR10", "PR11", "PR12", "PR13", "PR14", "PR15", "PR16"]),
            "E07000124": ("Ribble Valley", ["RV1", "RV2", "RV3", "RV4", "RV5", "RV6", "RV7", "RV8", "RV9", "RV10", "RV11", "RV12", "RV13", "RV14", "RV15", "RV16", "RV17", "RV18", "RV19", "RV20", "RV21", "RV22", "RV23", "RV24", "RV25", "RV26"]),
            "E07000125": ("Rossendale", ["RO1", "RO2", "RO3", "RO4", "RO5", "RO6", "RO7", "RO8", "RO9", "RO10"]),
            "E07000126": ("South Ribble", ["SR1", "SR2", "SR3", "SR4", "SR5", "SR6", "SR7", "SR8", "SR9", "SR10", "SR11", "SR12", "SR13", "SR14", "SR15", "SR16", "SR17", "SR18", "SR19", "SR20", "SR21", "SR22", "SR23"]),
            "E07000127": ("West Lancashire", ["WL1", "WL2", "WL3", "WL4", "WL5", "WL6", "WL7", "WL8", "WL9", "WL10", "WL11", "WL12", "WL13", "WL14", "WL15"]),
            "E07000128": ("Wyre", ["WY1", "WY2", "WY3", "WY4", "WY5", "WY6", "WY7", "WY8", "WY9", "WY10", "WY11", "WY12", "WY13", "WY14", "WY15", "WY16", "WY17", "WY18", "WY19", "WY20", "WY21", "WY22", "WY23", "WY24"]),
            "E06000008": ("Blackburn with Darwen", ["BD1", "BD2", "BD3", "BD4", "BD5", "BD6", "BD7", "BD8", "BD9", "BD10", "BD11", "BD12", "BD13", "BD14", "BD15", "BD16", "BD17"]),
            "E06000009": ("Blackpool", ["BL1", "BL2", "BL3", "BL4", "BL5", "BL6", "BL7", "BL8", "BL9", "BL10", "BL11", "BL12", "BL13", "BL14", "BL15", "BL16", "BL17", "BL18", "BL19", "BL20", "BL21"]),
        },
        # towns such as Preston, Blackburn and Burnley run across district lines, so district totals use each
        # crime's nearest LSOA
        "district_by_point": True,
        "lr_districts": {"BURNLEY": "E07000117", "CHORLEY": "E07000118", "FYLDE": "E07000119", "HYNDBURN": "E07000120", "LANCASTER": "E07000121", "PENDLE": "E07000122", "PRESTON": "E07000123", "RIBBLE VALLEY": "E07000124", "ROSSENDALE": "E07000125", "SOUTH RIBBLE": "E07000126", "WEST LANCASHIRE": "E07000127", "WYRE": "E07000128", "BLACKBURN WITH DARWEN": "E06000008", "BLACKPOOL": "E06000009"},
        "gias_las": ["Burnley", "Chorley", "Fylde", "Hyndburn", "Lancaster", "Pendle", "Preston", "Ribble Valley", "Rossendale", "South Ribble", "West Lancashire", "Wyre", "Blackburn with Darwen", "Blackpool"],
        "naptan_areas": ["250"],
        "pc_areas": ["BB", "FY", "LA", "PR", "OL", "WN", "BL", "L", "BD", "HX", "CA"],
        "nhs_pc_re": r"^(BB(\d|1[0-8])\s|FY[1-8]\s|LA([1-7]|\d\d)\s|PR([0-7]|1[01]|2[56])\s|OL1[2-4]\s|WN[5-8]\s|BL([0-9])\s|L(31|33|37|39|40)\s|BD23\s)",
        "bbox": (53.47, 54.26, -3.07, -2.07),
        "service_buffer_mi": 3,
        "collision_bbox": (53.47, 54.26, -3.07, -2.07),
        "towns": ["Preston", "Blackpool", "Blackburn", "Lancaster", "Burnley", "Accrington", "Chorley", "Leyland", "Morecambe", "Skelmersdale", "Ormskirk", "Lytham St Annes", "Fleetwood", "Darwen", "Nelson", "Colne", "Clitheroe", "Rawtenstall", "Poulton-le-Fylde", "Garstang", "Kirkham", "Thornton-Cleveleys", "Carnforth", "Bacup", "Haslingden", "Barnoldswick", "Longridge", "Penwortham", "Bamber Bridge", "Euxton", "Adlington", "Burscough", "Heysham", "Great Harwood", "Rishton", "Oswaldtwistle", "Padiham", "Whitworth", "Cleveleys", "Bispham", "Ansdell", "Freckleton", "Tarleton", "Parbold", "Upholland", "Preesall"],
        "town_alias": {"Lytham St Annes": "Lytham St Anne's", "Thornton-Cleveleys": "Cleveleys", "Upholland": "Up Holland"},
        "min_crimes": 60000,
        "max_crimes": 400000,
        "lsoa_range": (880, 1050),
        "min_schools": 450,
        "max_schools": 1700,
        "min_stops": 7000,
        "max_stops": 14000,
        "min_rail": 40,
        "max_rail": 300,
        "max_gp": 700,
        "max_dentists": 1000,
        "max_stopsearch": 60000,
        # Blackburn, Blackpool and Preston centres are dense: smaller point tiles
        "tile_cell": 0.02,
        "alerts": ("Stay In The Know", "https://www.stayintheknow.co.uk/"),
    },
    "cumbria": {
        "name": "Cumbria",
        "police": "Cumbria Constabulary",
        "districts": {
            "E06000063": ("Cumberland", ["LOCC1BRA", "LOCC1CAC", "LOCC1CAE", "LOCC1CAW", "LOCC1CWR", "LOCC2COC", "LOCC2KES", "LOCC2MAR", "LOCC2WIG", "LOCC2WOC", "LOCC2WON", "LOCC2WOS", "LOCC3CLE", "LOCC3EGR", "LOCC3MIL", "LOCC3NOR", "LOCC3SOU", "LOCC3WHI"]),
            "E06000064": ("Westmorland and Furness", ["LOCW4BAC", "LOCW4BAI", "LOCW4DAL", "LOCW4PAR", "LOCW4SAL", "LOCW5APP", "LOCW5KIR", "LOCW5NOL", "LOCW5NOP", "LOCW5PEN", "LOCW6GRA", "LOCW6KEN", "LOCW6KIR", "LOCW6ULV", "LOCW6WIN"]),
        },
        # Cumberland (Allerdale, Carlisle, Copeland) and Westmorland and Furness (Barrow, Eden, South Lakeland) are the
        # 2023 unitary councils; file each crime under the district of its nearest LSOA
        "district_by_point": True,
        "lr_districts": {"CUMBERLAND": "E06000063", "ALLERDALE": "E06000063", "CARLISLE": "E06000063", "COPELAND": "E06000063",
                         "WESTMORLAND AND FURNESS": "E06000064", "BARROW-IN-FURNESS": "E06000064", "EDEN": "E06000064", "SOUTH LAKELAND": "E06000064"},
        "gias_las": ["Cumberland", "Westmorland and Furness"],
        "naptan_areas": ["090"],
        "pc_areas": ["CA", "LA", "DL", "TD", "DG"],
        "nhs_pc_re": r"^(CA(\d|1\d|2[0-8]|95)\s|LA([5-9]|1\d|2[0-3])\s|DL12\s)",
        "bbox": (54.03, 55.20, -3.65, -2.15),
        "service_buffer_mi": 3,
        "collision_bbox": (54.03, 55.20, -3.65, -2.15),
        "towns": ["Carlisle", "Barrow-in-Furness", "Kendal", "Workington", "Whitehaven", "Penrith", "Ulverston", "Maryport", "Cockermouth", "Keswick", "Windermere", "Wigton", "Dalton-in-Furness", "Egremont", "Cleator Moor", "Millom", "Brampton", "Kirkby Stephen", "Appleby-in-Westmorland", "Grange-over-Sands", "Ambleside", "Sedbergh", "Kirkby Lonsdale", "Silloth", "Aspatria", "Seascale", "Longtown", "Alston", "Bowness-on-Windermere", "Harrington", "Frizington", "Askam in Furness", "Milnthorpe", "Coniston", "Shap", "Dalston", "Distington", "Flimby", "Seaton", "St Bees", "Arnside", "Burneside", "Staveley", "Great Corby", "Scotby", "Thursby", "Gosforth", "Broughton in Furness"],
        "town_alias": {},
        "min_crimes": 15000,
        "max_crimes": 100000,
        "lsoa_range": (300, 340),
        "min_schools": 200,
        "max_schools": 900,
        "min_stops": 2500,
        "max_stops": 8000,
        "min_rail": 20,
        "max_rail": 150,
        "max_gp": 250,
        "max_dentists": 300,
        "max_stopsearch": 20000,
        "alerts": ("Cumbria Engage", "https://cumbriaengage.co.uk/"),
    },
    "north-yorkshire": {
        "name": "North Yorkshire",
        "police": "North Yorkshire Police",
        "districts": {
            "E06000014": ("York", ["york-inner", "york-outer-east", "york-outer-north", "york-outer-west"]),
            "E06000065": ("North Yorkshire", ["bedale", "boroughbridge", "catterick", "crosshills", "easingwold", "eastfield-and-filey", "grassington", "harrogate-north", "harrogate-south", "harrogate-town-centre", "ingleton", "knaresborough-rural", "knaresborough-town", "leyburn", "northallerton", "osgoldcross", "pateley-bridge", "richmond", "ripon", "ripon-rural", "ryedale", "scarborough-north", "scarborough-south", "scarborough-town", "selby-north", "selby-south", "settle", "sherburn-and-tadcaster", "skipton", "stokesley", "thirsk", "whitby"]),
        },
        # North Yorkshire Council (2023 unitary, replacing Craven, Hambleton, Harrogate, Richmondshire, Ryedale,
        # Scarborough and Selby) and the City of York; file each crime under the district of its nearest LSOA
        "district_by_point": True,
        "lr_districts": {"YORK": "E06000014", "NORTH YORKSHIRE": "E06000065", "CRAVEN": "E06000065", "HAMBLETON": "E06000065",
                         "HARROGATE": "E06000065", "RICHMONDSHIRE": "E06000065", "RYEDALE": "E06000065", "SCARBOROUGH": "E06000065", "SELBY": "E06000065"},
        "gias_las": ["North Yorkshire", "York"],
        "naptan_areas": ["320", "329"],
        "pc_areas": ["YO", "HG", "DL", "TS", "BD", "LS", "LA", "DN", "WF"],
        "nhs_pc_re": r"^(YO\d+\s|HG\d\s|DL([2-9]|1[01])\s|TS(9|13|15)\s|BD2[034]\s|LS(2[45]|29)\s|LA[26]\s|DN14\s|WF(8|11)\s)",
        "bbox": (53.60, 54.60, -2.60, -0.20),
        "service_buffer_mi": 3,
        "collision_bbox": (53.60, 54.60, -2.60, -0.20),
        "towns": ["York", "Harrogate", "Scarborough", "Selby", "Knaresborough", "Northallerton", "Ripon", "Skipton", "Whitby", "Thirsk", "Richmond", "Malton", "Norton-on-Derwent", "Pickering", "Tadcaster", "Filey", "Catterick Garrison", "Eastfield", "Haxby", "Sherburn in Elmet", "Settle", "Bedale", "Stokesley", "Easingwold", "Great Ayton", "Colburn", "Leyburn", "Pateley Bridge", "Kirkbymoorside", "Helmsley", "Boroughbridge", "Ingleton", "Masham", "Hawes", "Grassington", "High Bentham", "Glusburn", "Cross Hills", "Hunmanby", "Brayton", "Eggborough", "Barlby", "Strensall", "Copmanthorpe", "Bishopthorpe", "Robin Hood's Bay", "Sleights", "Brompton", "Middleham", "Snainton", "Earswick"],
        "town_alias": {},
        "min_crimes": 30000,
        "max_crimes": 130000,
        "lsoa_range": (450, 540),
        "min_schools": 250,
        "max_schools": 900,
        "min_stops": 3000,
        "max_stops": 16000,
        "min_rail": 25,
        "max_rail": 200,
        "max_gp": 300,
        "max_dentists": 400,
        # police.uk has no North Yorkshire stop and search after Aug 2025, so the 12-month window has none; the
        # pages say so (gap note) rather than showing an empty layer as if there were no stops
        "min_stopsearch": 0,
        "max_stopsearch": 20000,
        "alerts": ("North Yorkshire Community Messaging", "https://www.northyorkshirecommunitymessaging.co.uk/"),
    },
    "west-yorkshire": {
        "name": "West Yorkshire",
        "police": "West Yorkshire Police",
        "districts": {
            "E08000032": ("Bradford", ["BDT_BE", "BDT_BS", "BDT_BW", "BDT_CI", "BDT_KE", "BDT_SH"]),
            "E08000033": ("Calderdale", ["CDT_HX", "CDT_VL"]),
            "E08000034": ("Kirklees", ["KDT_BS", "KDT_DEW", "KDT_HUD", "KDT_RUR"]),
            "E08000035": ("Leeds", ["LDT_CITY", "LDT_E", "LDT_NE", "LDT_NW", "LDT_S", "LDT_W"]),
            "E08000036": ("Wakefield", ["WDT_CEN", "WDT_EAST", "WDT_WEST"]),
        },
        # five metropolitan districts; neighbourhoods run across district lines in places (e.g. Batley and Spen,
        # Leeds/Wakefield and Bradford/Leeds edges), so file each crime under the district of its nearest LSOA
        "district_by_point": True,
        "lr_districts": {"BRADFORD": "E08000032", "CALDERDALE": "E08000033", "KIRKLEES": "E08000034", "LEEDS": "E08000035",
                         "CITY OF LEEDS": "E08000035", "WAKEFIELD": "E08000036", "CITY OF WAKEFIELD": "E08000036", "CITY OF BRADFORD": "E08000032"},
        "gias_las": ["Bradford", "Calderdale", "Kirklees", "Leeds", "Wakefield"],
        "naptan_areas": ["450"],
        "pc_areas": ["BD", "HX", "HD", "LS", "WF", "OL", "HG", "DN", "S", "BB"],
        "nhs_pc_re": r"^(BD([1-9]|1\d|2[0-2])\s|HX\d\s|HD([1-9]|1\d)\s|LS([1-9]|1\d|2[0-8])\s|WF([1-9]|10|1[2-7])\s|OL14\s)",
        "bbox": (53.50, 54.00, -2.20, -1.15),
        "service_buffer_mi": 2,
        "collision_bbox": (53.50, 54.00, -2.20, -1.15),
        "towns": ["Leeds", "Bradford", "Wakefield", "Huddersfield", "Halifax", "Keighley", "Dewsbury", "Batley", "Pontefract", "Castleford", "Shipley", "Bingley", "Ilkley", "Otley", "Wetherby", "Morley", "Pudsey", "Garforth", "Horsforth", "Guiseley", "Yeadon", "Ossett", "Normanton", "Featherstone", "Hemsworth", "South Elmsall", "Knottingley", "Mirfield", "Cleckheaton", "Heckmondwike", "Holmfirth", "Meltham", "Slaithwaite", "Marsden", "Brighouse", "Elland", "Hebden Bridge", "Todmorden", "Sowerby Bridge", "Mytholmroyd", "Queensbury", "Denholme", "Haworth", "Baildon", "Birstall", "Rothwell", "Kippax", "Boston Spa", "Hebden Royd", "Ripponden", "Liversedge", "Burley in Wharfedale"],
        "town_alias": {},
        "min_crimes": 150000,
        "max_crimes": 600000,
        "lsoa_range": (1300, 1550),
        "min_schools": 700,
        "max_schools": 2500,
        "min_stops": 6000,
        "max_stops": 25000,
        "min_rail": 40,
        "max_rail": 250,
        "max_gp": 800,
        "max_dentists": 1100,
        # dense like West Midlands and Merseyside: 0.02-degree point tiles keep central Leeds and Bradford pages light
        "tile_cell": 0.02,
        "max_stopsearch": 120000,
        "alerts": ("West Yorkshire Community Alert", "https://www.wypcommunityalert.co.uk/"),
    },
    "south-yorkshire": {
        "name": "South Yorkshire",
        "police": "South Yorkshire Police",
        "districts": {
            "E08000016": ("Barnsley", ["BA", "BB", "BC", "BD", "BE", "BF"]),
            "E08000017": ("Doncaster", ["AA", "AB", "AC", "AD"]),
            "E08000018": ("Rotherham", ["CA", "CB", "CC"]),
            "E08000019": ("Sheffield", ["KA", "KC", "KD", "KE", "KF"]),
        },
        # four metropolitan districts; file each crime under the district of its nearest LSOA in case a
        # neighbourhood runs across a district line
        "district_by_point": True,
        "lr_districts": {"BARNSLEY": "E08000016", "DONCASTER": "E08000017", "ROTHERHAM": "E08000018", "SHEFFIELD": "E08000019",
                         "CITY OF SHEFFIELD": "E08000019"},
        "gias_las": ["Barnsley", "Doncaster", "Rotherham", "Sheffield"],
        "naptan_areas": ["370"],
        "pc_areas": ["S", "DN", "HD", "WF", "HU", "NG", "DE", "LS", "HG"],
        # S postcodes are shared with Derbyshire and Nottinghamshire; list only South Yorkshire districts:
        # Sheffield S1-S14, S17, S20, S35, S36; Rotherham/Sheffield S25, S26; Rotherham S60-S66; Barnsley S70-S75;
        # Doncaster DN1-DN9, DN11, DN12
        "nhs_pc_re": r"^(S([1-9]|1[0-4]|17|20|25|26|35|36|6[0-6]|7[0-5])\s|DN([1-9]|1[12])\s)",
        "bbox": (53.30, 53.75, -1.85, -0.75),
        "service_buffer_mi": 2,
        "collision_bbox": (53.30, 53.75, -1.85, -0.75),
        "towns": ["Sheffield", "Doncaster", "Rotherham", "Barnsley", "Mexborough", "Wath upon Dearne", "Maltby", "Dinnington", "Swinton", "Rawmarsh", "Thorne", "Stainforth", "Armthorpe", "Edlington", "Conisbrough", "Askern", "Bentley", "Bawtry", "Tickhill", "Rossington", "Hatfield", "Hoyland", "Wombwell", "Penistone", "Cudworth", "Royston", "Goldthorpe", "Darfield", "Dodworth", "Stocksbridge", "Chapeltown", "Ecclesfield", "Dore", "Beighton", "Mosborough", "Waverley", "Kiveton Park", "Catcliffe", "Anston", "Aughton", "Sprotbrough"],
        "town_alias": {"Edlington": "New Edlington", "Anston": "North Anston"},
        "min_crimes": 80000,
        "max_crimes": 400000,
        "lsoa_range": (700, 1000),
        "min_schools": 350,
        "max_schools": 1500,
        "min_stops": 3000,
        "max_stops": 30000,
        "min_rail": 15,
        "max_rail": 150,
        "max_gp": 500,
        "max_dentists": 700,
        # dense urban: 0.02-degree point tiles keep central Sheffield, Doncaster, Rotherham and Barnsley pages light
        "tile_cell": 0.02,
        # South Yorkshire Police publishes its stop and search records to police.uk without a location (as
        # Warwickshire does), so none can be mapped; the pages say so
        "min_stopsearch": 0,
        "max_stopsearch": 80000,
        "alerts": ("SYP Alerts", "https://www.sypalerts.co.uk/"),
    },
    "humberside": {
        "name": "Humberside",
        "police": "Humberside Police",
        "districts": {
            "E06000011": ("East Riding of Yorkshire", ["4", "22", "23", "24", "25", "26", "27", "28", "29", "30", "31", "32", "33", "34", "35", "36", "37", "38", "39", "40", "41", "42", "43", "44", "45", "83"]),
            "E06000010": ("Kingston upon Hull, City of", ["46", "47", "48", "50", "51", "52", "53", "54", "55", "57", "58", "59", "60", "61", "62", "63", "64", "65", "66", "67", "68"]),
            "E06000012": ("North East Lincolnshire", ["1", "2", "70", "71", "72", "73", "74", "75", "76", "77", "78", "79", "80", "81", "82"]),
            "E06000013": ("North Lincolnshire", ["3", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20", "21", "84"]),
        },
        # four unitary councils; some neighbourhoods sit on council lines (e.g. Hessle on the Hull edge), so
        # file each crime under the district of its nearest LSOA
        "district_by_point": True,
        "lr_districts": {"EAST RIDING OF YORKSHIRE": "E06000011", "KINGSTON UPON HULL, CITY OF": "E06000010", "KINGSTON UPON HULL": "E06000010",
                         "CITY OF KINGSTON UPON HULL": "E06000010", "NORTH EAST LINCOLNSHIRE": "E06000012", "NORTH LINCOLNSHIRE": "E06000013"},
        "gias_las": ["East Riding of Yorkshire", "Kingston upon Hull, City of", "Kingston upon Hull", "City of Kingston upon Hull", "North East Lincolnshire", "North Lincolnshire"],
        "naptan_areas": ["220", "227", "228", "229"],
        "pc_areas": ["HU", "DN", "YO", "LN"],
        # HU is all Humberside; DN9, DN14-DN20, DN31-DN35, DN37, DN39, DN40 North/North East Lincolnshire and East
        # Riding; DN36 and DN38/DN41 are shared with Lincolnshire, so those are left to the point lookup
        "nhs_pc_re": r"^(HU\d+\s|DN(9|1[4-9]|20|3[1-5]|37|39|40)\s|YO(15|16|25|42|43)\s)",
        "bbox": (53.40, 54.20, -1.05, 0.25),
        "service_buffer_mi": 2,
        "collision_bbox": (53.40, 54.20, -1.05, 0.25),
        "towns": ["Kingston upon Hull", "Grimsby", "Scunthorpe", "Bridlington", "Beverley", "Goole", "Driffield", "Hornsea", "Withernsea", "Hessle", "Cottingham", "Pocklington", "Market Weighton", "Howden", "Hedon", "Cleethorpes", "Immingham", "Barton-upon-Humber", "Brigg", "Epworth", "Crowle", "Brough", "Willerby", "Anlaby", "Barrow upon Humber", "Winterton", "Messingham", "Waltham", "Humberston", "Holme-on-Spalding-Moor", "Snaith", "Burton upon Stather", "Kirton in Lindsey", "Patrington", "Aldbrough", "Flamborough", "South Cave", "North Ferriby"],
        "town_alias": {},
        "min_crimes": 50000,
        "max_crimes": 250000,
        "lsoa_range": (500, 700),
        "min_schools": 250,
        "max_schools": 1000,
        "min_stops": 2000,
        "max_stops": 20000,
        "min_rail": 15,
        "max_rail": 150,
        "max_gp": 400,
        "max_dentists": 500,
        # Hull and Grimsby are dense: 0.02-degree point tiles keep city-centre pages light
        "tile_cell": 0.02,
        "max_stopsearch": 60000,
        "alerts": ("My Community Alert", "https://www.mycommunityalert.co.uk/"),
    },
    "durham": {
        "name": "Durham",
        "police": "Durham Constabulary",
        "districts": {
            "E06000047": ("County Durham", ["BISH1", "BISH2", "BISH3", "BISH4", "CLS1", "CLS2", "CLS3", "CLS4", "CLS5", "CLS6", "CON1", "CON2", "CON3", "DALE1", "DALE2", "DALE3", "DALE4", "DALE5", "DALE6", "DAR6", "DHAM1", "DHAM10", "DHAM11", "DHAM12", "DHAM2", "DHAM3", "DHAM4", "DHAM5", "DHAM6", "DHAM7", "DHAM8", "DHAM9", "NEW1", "NEW2", "NEW3", "NEW4", "NEW5", "NEW6", "NEW7", "NEW8", "NEW9", "PLE1", "PLE2", "PLE3", "PLE4", "PLE5", "PLE6", "PLE7", "SEA1", "SEA2", "SEA3", "SEA4", "SEA5", "SEA6", "SPEN1", "SPEN2", "SPEN3", "SPEN4", "SPEN5", "SPEN6", "SPEN7", "SPEN8", "STAN1", "STAN2", "STAN3"]),
            "E06000005": ("Darlington", ["DAR1", "DAR2", "DAR3", "DAR4", "DAR5", "DAR7"]),
        },
        # two unitary councils; several neighbourhoods sit on the County Durham/Darlington line or reach into
        # neighbouring forces, so file each crime under the district of its nearest LSOA
        "district_by_point": True,
        "lr_districts": {"COUNTY DURHAM": "E06000047", "DARLINGTON": "E06000005"},
        "gias_las": ["County Durham", "Darlington"],
        "naptan_areas": ["130"],
        "pc_areas": ["DH", "DL", "SR", "TS", "NE"],
        # DH1, DH2, DH6-DH9, DL1, DL3-DL5, DL12-DL17, SR7, SR8, TS28, TS29 are Durham; DH3, DL2, TS21 and TS27 are
        # shared with Northumbria, North Yorkshire or Cleveland, so those are left to the point lookup
        "nhs_pc_re": r"^(DH([12]|[6-9])\s|DL([13-5]|1[2-7])\s|SR[78]\s|TS2[89]\s)",
        "bbox": (54.40, 54.95, -2.40, -1.15),
        "service_buffer_mi": 2,
        "collision_bbox": (54.40, 54.95, -2.40, -1.15),
        "towns": ["Durham", "Darlington", "Bishop Auckland", "Chester-le-Street", "Consett", "Peterlee", "Newton Aycliffe", "Seaham", "Spennymoor", "Stanley", "Crook", "Barnard Castle", "Shildon", "Ferryhill", "Sedgefield", "Brandon", "Willington", "Tow Law", "Stanhope", "Wolsingham", "Middleton-in-Teesdale", "Easington", "Murton", "Wingate", "Horden", "Blackhall Colliery", "Trimdon", "Chilton", "Langley Park", "Annfield Plain", "Burnopfield", "Leadgate", "Sacriston", "Bowburn", "Coxhoe", "Fishburn", "Coundon"],
        "town_alias": {},
        "min_crimes": 30000,
        "max_crimes": 150000,
        "lsoa_range": (300, 450),
        "min_schools": 150,
        "max_schools": 700,
        "min_stops": 1000,
        "max_stops": 15000,
        "min_rail": 8,
        "max_rail": 100,
        "max_gp": 300,
        "max_dentists": 400,
        "max_stopsearch": 40000,
        "alerts": ("Keep In The Know", "https://www.keepintheknow.co.uk/"),
    },
    "cleveland": {
        "name": "Cleveland",
        "police": "Cleveland Police",
        "districts": {
            "E06000001": ("Hartlepool", ["E05013038", "E05013039", "E05013040", "E05013041", "E05013042", "E05013043", "E05013044", "E05013045", "E05013046", "E05013047", "E05013048", "E05013049"]),
            "E06000002": ("Middlesbrough", ["E05009853", "E05009854", "E05009855", "E05009856", "E05009857", "E05009858", "E05009859", "E05009860", "E05009861", "E05009862", "E05009863", "E05009865", "E05009866", "E05009867", "E05009869", "E05009870", "E05009871", "E05009872", "E05015468", "E05015469"]),
            "E06000003": ("Redcar and Cleveland", ["E05012437", "E05012438", "E05012439", "E05012440", "E05012441", "E05012442", "E05012443", "E05012444", "E05012445", "E05012446", "E05012447", "E05012448", "E05012449", "E05012450", "E05012451", "E05012452", "E05012453", "E05012454", "E05012455", "E05012456", "E05012457", "E05012458", "E05012459", "E05012460"]),
            "E06000004": ("Stockton-on-Tees", ["E05014858", "E05014859", "E05014860", "E05014861", "E05014862", "E05014863", "E05014864", "E05014865", "E05014866", "E05014867", "E05014868", "E05014869", "E05014870", "E05014871", "E05014872", "E05014873", "E05014874", "E05014875", "E05014876", "E05014877", "E05014878", "E05014879", "E05014880", "E05014881", "E05014882", "E05014883", "E05014884"]),
        },
        # four unitary councils; neighbourhoods are wards and some sit on council lines (e.g. Billingham West and
        # Wolviston on the Hartlepool edge), so file each crime under the district of its nearest LSOA
        "district_by_point": True,
        "lr_districts": {"HARTLEPOOL": "E06000001", "MIDDLESBROUGH": "E06000002", "REDCAR AND CLEVELAND": "E06000003", "STOCKTON-ON-TEES": "E06000004"},
        "gias_las": ["Hartlepool", "Middlesbrough", "Redcar and Cleveland", "Stockton-on-Tees"],
        "naptan_areas": ["075", "076", "077", "078", "079"],
        "pc_areas": ["TS", "DL", "SR", "YO"],
        # TS1-TS8, TS10-TS20, TS22-TS26 are Cleveland; TS13 has a few North Yorkshire postcodes, and TS21 and TS27
        # are shared with Durham, so those are left to the point lookup
        "nhs_pc_re": r"^(TS([1-8]|1[0-9]|20|2[2-6])\s)",
        "bbox": (54.40, 54.78, -1.50, -0.75),
        "service_buffer_mi": 2,
        "collision_bbox": (54.40, 54.78, -1.50, -0.75),
        "towns": ["Middlesbrough", "Stockton-on-Tees", "Hartlepool", "Redcar", "Billingham", "Thornaby-on-Tees", "Guisborough", "Saltburn-by-the-Sea", "Loftus", "Skelton", "Brotton", "Marske-by-the-Sea", "Eston", "South Bank", "Yarm", "Ingleby Barwick", "Eaglescliffe", "Norton", "Seaton Carew", "Nunthorpe", "Ormesby", "Normanby", "Grangetown", "Lingdale", "Boosbeck", "Wolviston", "Stillington", "Carlton"],
        "town_alias": {},
        "min_crimes": 40000,
        "max_crimes": 200000,
        "lsoa_range": (300, 450),
        "min_schools": 150,
        "max_schools": 700,
        "min_stops": 1000,
        "max_stops": 15000,
        "min_rail": 8,
        "max_rail": 100,
        "max_gp": 300,
        "max_dentists": 400,
        # dense towns: 0.02-degree point tiles keep Middlesbrough and Stockton centre pages light
        "tile_cell": 0.02,
        # police.uk has no Cleveland stop and search after April 2026; the pages show the gap note
        "min_stopsearch": 300,
        "max_stopsearch": 40000,
        "alerts": ("Cleveland Connected", "https://www.clevelandconnected.co.uk/"),
    },
    "northumbria": {
        "name": "Northumbria",
        "police": "Northumbria Police",
        "districts": {
            "E08000037": ("Gateshead", ["C1", "C2", "C3", "C5", "C6"]),
            "E08000021": ("Newcastle upon Tyne", ["E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8"]),
            "E08000022": ("North Tyneside", ["D1", "D2", "D3", "D4"]),
            "E06000057": ("Northumberland", ["F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9"]),
            "E08000023": ("South Tyneside", ["B1", "B2", "B3"]),
            "E08000024": ("Sunderland", ["A1", "A2", "A3", "A5", "A6", "A7"]),
        },
        # five Tyne and Wear boroughs and Northumberland; a few neighbourhoods reach over borough lines
        # (e.g. Killingworth, Whitley Bay), so file each crime under the district of its nearest LSOA
        "district_by_point": True,
        "lr_districts": {"GATESHEAD": "E08000037", "NEWCASTLE UPON TYNE": "E08000021", "NORTH TYNESIDE": "E08000022", "NORTHUMBERLAND": "E06000057", "SOUTH TYNESIDE": "E08000023", "SUNDERLAND": "E08000024"},
        "gias_las": ["Gateshead", "Newcastle upon Tyne", "North Tyneside", "Northumberland", "South Tyneside", "Sunderland"],
        "naptan_areas": ["410", "310"],
        "pc_areas": ["NE", "SR", "DH", "TD", "CA"],
        # NE16, NE17, NE38, NE39, SR7 and the DH districts are shared with Durham, and TD12, TD15, CA8 and CA9 reach
        # into Scotland or Cumbria, so those are left to the point lookup
        "nhs_pc_re": r"^(NE([1-9]|1[0-35]|1[89]|2\d|3[0-7]|4\d|6[1-9]|7[01])\s|SR[1-6]\s)",
        "bbox": (54.78, 55.82, -2.70, -1.30),
        "service_buffer_mi": 2,
        "collision_bbox": (54.78, 55.82, -2.70, -1.30),
        "towns": ["Newcastle upon Tyne", "Sunderland", "Gateshead", "South Shields", "North Shields", "Tynemouth", "Whitley Bay", "Wallsend", "Jarrow", "Hebburn", "Washington", "Houghton-le-Spring", "Blyth", "Cramlington", "Ashington", "Bedlington", "Morpeth", "Hexham", "Alnwick", "Berwick-upon-Tweed", "Prudhoe", "Ponteland", "Blaydon", "Whickham", "Ryton", "Killingworth", "Gosforth", "Haltwhistle", "Amble", "Rothbury", "Wooler", "Seahouses", "Corbridge", "Newbiggin-by-the-Sea", "East Boldon", "Felling"],
        "town_alias": {},
        "min_crimes": 100000,
        "max_crimes": 400000,
        "lsoa_range": (800, 1100),
        "min_schools": 400,
        "max_schools": 1200,
        "min_stops": 5000,
        "max_stops": 25000,
        "min_rail": 15,
        "max_rail": 150,
        "max_gp": 500,
        "max_dentists": 600,
        "tile_cell": 0.02,
        # about a third of Northumbria stop and search records are published without a location (method caveat only)
        "min_stopsearch": 500,
        "max_stopsearch": 60000,
        "alerts": ("Northumbria Connected", "https://www.northumbriaconnected.co.uk/"),
    },
    "north-wales": {
        "name": "North Wales",
        "police": "North Wales Police",
        "country": "Wales",
        "districts": {
            "W06000001": ("Isle of Anglesey", ["YMW01", "YMW02", "YMW03", "YMW04", "YMW05", "YMW06", "YMW07", "YMW08", "YMW09", "YMW10", "YMW11", "YMW12", "YMW13", "YMW14", "YMW15", "YMW16", "YMW17", "YMW18", "YMW19", "YMW20", "YMW21", "YMW22", "YMW23", "YMW24", "YMW25", "YMW26", "YMW27", "YMW28", "YMW29", "YMW30", "YMW31", "YMW32", "YMW33", "YMW34", "YMW35", "YMW36", "YMW37", "YMW38", "YMW39", "YMW40"]),
            "W06000002": ("Gwynedd", ["GNW01", "GNW02", "GNW03", "GNW04", "GNW05", "GNW06", "GNW07", "GNW08", "GNW09", "GNW10", "GNW11", "GNW12", "GNW13", "GNW14", "GNW15", "GNW16", "GNW17", "GNW18", "GNW19", "GNW20", "GNW21", "GNW22", "GNW23", "GNW24", "GNW25", "GNW26", "GNW27", "GNW28", "GNW29", "GNW30", "GNW31", "GSW01", "GSW02", "GSW03", "GSW04", "GSW05", "GSW06", "GSW07", "GSW08", "GSW09", "GSW10", "GSW11", "GSW12", "GSW13", "GSW14", "GSW15", "GSW16", "GSW17", "GSW18", "GSW19", "GSW20", "GSW21", "GSW22", "GSW23", "GSW24", "GSW25", "GSW26", "GSW27", "GSW28", "GSW29", "GSW30", "GSW31", "GSW32", "GSW33", "GSW34", "GSW35", "GSW36", "GSW37", "GSW38", "GSW39", "GSW40"]),
            "W06000003": ("Conwy", ["CRW01", "CRW02", "CRW20", "CRW21", "CRW22", "CRW23", "CRW24", "CRW25", "CRW26", "CRW27", "CRW28", "DCW01", "DCW02", "DCW03", "DCW04", "DCW05", "WCW01", "WCW02", "WCW03", "WCW04", "WCW05", "WCW06", "WCW07", "WCW08", "WCW09", "WCW10", "WCW11", "WCW12", "WCW13", "WCW14", "WCW15", "WCW16", "WCW17", "WCW18", "WCW19", "WCW20", "WCW21", "WCW22"]),
            "W06000004": ("Denbighshire", ["CRW03", "CRW04", "CRW05", "CRW06", "CRW07", "CRW08", "CRW09", "CRW10", "CRW11", "CRW12", "CRW13", "CRW14", "CRW15", "CRW16", "CRW17", "CRW18", "CRW19", "DCW06", "DCW07", "DCW08", "DCW09", "DCW10", "DCW11", "DCW12", "DCW13", "DCW14", "DCW15", "DCW16", "DCW17", "DCW18"]),
            "W06000005": ("Flintshire", ["FNW01", "FNW02", "FNW03", "FNW04", "FNW05", "FNW06", "FNW07", "FNW08", "FNW09", "FNW10", "FNW11", "FNW12", "FNW13", "FNW14", "FNW15", "FNW16", "FNW17", "FNW18", "FNW19", "FNW20", "FNW21", "FNW22", "FNW23", "FNW24", "FNW25", "FNW26", "FSW01", "FSW02", "FSW03", "FSW04", "FSW05", "FSW06", "FSW07", "FSW08", "FSW09", "FSW10", "FSW11", "FSW12", "FSW13", "FSW14", "FSW15", "FSW16", "FSW17", "FSW18", "FSW19", "FSW20", "FSW21", "FSW22", "FSW23", "FSW24", "FSW25", "FSW26", "FSW27", "FSW28", "FSW29", "FSW30", "FSW31"]),
            "W06000006": ("Wrexham", ["WRW01", "WRW02", "WRW03", "WRW04", "WRW05", "WRW06", "WRW07", "WRW08", "WRW09", "WRW10", "WRW11", "WRW12", "WRW13", "WRW14", "WRW15", "WRW16", "WRW17", "WRW18", "WRW19", "WRW20", "WRW21", "WRW22", "WRW23", "WRW24", "WRW25", "WRW26", "WRW27", "WRW28", "WRW29", "WXW01", "WXW02", "WXW03", "WXW04", "WXW05", "WXW06", "WXW07", "WXW08", "WXW09", "WXW10", "WXW11", "WXW12", "WXW13", "WXW14", "WXW15", "WXW16", "WXW17", "WXW18"]),
        },
        # six Welsh councils; some police neighbourhoods cross council lines (e.g. Corris/Mawddwy reaches into
        # Powys), so file each crime under the council of its nearest LSOA
        "district_by_point": True,
        "lr_districts": {"ISLE OF ANGLESEY": "W06000001", "GWYNEDD": "W06000002", "CONWY": "W06000003", "DENBIGHSHIRE": "W06000004", "FLINTSHIRE": "W06000005", "WREXHAM": "W06000006"},
        "gias_las": ["Isle of Anglesey", "Gwynedd", "Conwy", "Denbighshire", "Flintshire", "Wrexham"],
        "os_las_extra": ["Sir Ynys Mon - Isle of Anglesey", "Gwynedd - Gwynedd", "Conwy - Conwy", "Sir Ddinbych - Denbighshire", "Sir y Fflint - Flintshire", "Wrecsam - Wrexham"],
        "naptan_areas": ["511", "512", "513", "514", "540", "541"],
        "pc_areas": ["LL", "CH", "SY"],
        # LL14 and SY10 are shared with Shropshire/Powys and CH1 with Cheshire, so those are left to the point lookup
        "nhs_pc_re": r"^(LL(1[1-35-9]|[2-7]\d)\s|CH[5-8]\s)",
        "bbox": (52.40, 53.45, -4.90, -2.75),
        "service_buffer_mi": 2,
        "collision_bbox": (52.40, 53.45, -4.90, -2.75),
        "towns": ["Bangor", "Caernarfon", "Holyhead", "Llangefni", "Amlwch", "Llandudno", "Colwyn Bay", "Conwy", "Abergele", "Rhyl", "Prestatyn", "Denbigh", "Ruthin", "Mold", "Flint", "Holywell", "Buckley", "Wrexham", "Porthmadog", "Pwllheli", "Blaenau Ffestiniog", "Dolgellau", "Bala", "Barmouth", "Tywyn", "Llangollen", "Betws-y-Coed", "Llanrwst", "Rhuddlan", "St Asaph", "Menai Bridge", "Beaumaris", "Bethesda", "Penygroes", "Harlech", "Chirk", "Ruabon", "Queensferry", "Shotton", "Connah\'s Quay"],
        "town_alias": {"Holywell": "Treffynnon", "Holyhead": "Caergybi", "Colwyn Bay": "Bae Colwyn", "Denbigh": "Dinbych", "Flint": "Y Fflint", "Buckley": "Bwcle", "Bala": "Y Bala", "Barmouth": "Abermaw", "Betws-y-Coed": "Betws-y-coed", "Menai Bridge": "Porthaethwy", "Beaumaris": "Biwmares", "Chirk": "Y Waun"},
        "min_crimes": 30000,
        "max_crimes": 200000,
        "lsoa_range": (350, 500),
        "min_schools": 250,
        "max_schools": 800,
        "min_stops": 3000,
        "max_stops": 20000,
        "min_rail": 20,
        "max_rail": 150,
        "max_gp": 400,
        "max_dentists": 400,
        "tile_cell": 0.02,
        "min_stopsearch": 500,
        "max_stopsearch": 40000,
        "alerts": ("North Wales Community Alert", "https://www.northwalescommunityalert.co.uk/"),
    },
    "gwent": {
        "name": "Gwent",
        "police": "Gwent Police",
        "country": "Wales",
        "districts": {
            "W06000019": ("Blaenau Gwent", ["GA81", "GA82", "GA83", "GA84", "GB81", "GB82", "GB83", "GE81", "GE82", "GE83", "GE84", "GE85", "GE86", "GT81", "GT82", "GT83"]),
            "W06000018": ("Caerphilly", ["CC81", "CC82", "CC83", "CC85", "CC86", "CD81", "CD82", "CD83", "CG81", "CG82", "CG83", "CG85", "CH81", "CH82", "CH83", "CH84", "CH85", "CP81", "CP82", "CP83", "CP84", "CR81", "CR82", "CR83", "CR84", "CR85", "CR86", "CR87", "CY81", "CY82", "CY84", "CY85", "CY86"]),
            "W06000021": ("Monmouthshire", ["MA81", "MA82", "MA83", "MA84", "MA85", "MA86", "MA87", "MA88", "MA89", "MA90", "MA91", "MA92", "MA93", "MC81", "MC82", "MC83", "MC84", "MC85", "MC86", "MC87", "MC88", "MC89", "MC90", "MH81", "MH82", "MH83", "MH84", "MH85", "MH86", "MH87", "MH88", "MM81", "MM82", "MM83", "MM84", "MM85", "MM87", "MM88", "MM89", "MM90", "MM91", "MM92", "MM93"]),
            "W06000022": ("Newport", ["NA81", "NA82", "NA86", "NB81", "NB82", "NB83", "NB84", "NB85", "NB86", "NC81", "NL81", "NL82", "NL83", "NL84", "NM81", "NM82", "NM83", "NM85", "NM86", "NM87"]),
            "W06000020": ("Torfaen", ["TC81", "TC82", "TC83", "TC84", "TC85", "TC86", "TC87", "TC88", "TC89", "TC90", "TC91", "TC92", "TP81", "TP82", "TP83", "TP84", "TP85", "TP86", "TP87", "TP88", "TP89", "TP90", "TP91", "TP92"]),
        },
        # five Welsh councils; some police neighbourhoods cross council lines (e.g. Rogerstone, Crumlin),
        # so file each crime under the council of its nearest LSOA
        "district_by_point": True,
        "lr_districts": {"BLAENAU GWENT": "W06000019", "CAERPHILLY": "W06000018", "MONMOUTHSHIRE": "W06000021", "NEWPORT": "W06000022", "TORFAEN": "W06000020"},
        "gias_las": ["Blaenau Gwent", "Caerphilly", "Monmouthshire", "Newport", "Torfaen"],
        "os_las_extra": ["Blaenau Gwent - Blaenau Gwent", "Caerffili - Caerphilly", "Sir Fynwy - Monmouthshire", "Casnewydd - Newport", "Torfaen - Torfaen"],
        "naptan_areas": ["531", "532", "533", "534", "554"],
        "pc_areas": ["NP", "CF", "GL", "HR", "LD"],
        # NP16/NP25 are shared with the Forest of Dean/Herefordshire and CF3 with Cardiff, so those are left to the point lookup
        "nhs_pc_re": r"^(NP([4-9]|1[0-5]|1[7-9]|2[0-46])\s|CF8[1-3]\s)",
        "bbox": (51.45, 51.98, -3.40, -2.62),
        "service_buffer_mi": 2,
        "collision_bbox": (51.45, 51.98, -3.40, -2.62),
        "towns": ["Newport", "Cwmbran", "Pontypool", "Blaenavon", "Caerphilly", "Blackwood", "Bargoed", "Risca", "Ystrad Mynach", "Newbridge", "Ebbw Vale", "Tredegar", "Abertillery", "Brynmawr", "Blaina", "Abergavenny", "Monmouth", "Chepstow", "Caldicot", "Usk", "Magor", "Raglan", "Caerleon", "Rogerstone", "Abercarn", "Pontllanfraith", "Rhymney", "New Tredegar", "Bedwas", "Cwm", "Tintern", "Undy", "Gilwern", "Aberbargoed"],
        "town_alias": {"Newport": "Casnewydd", "Cwmbran": "Cwmbr\u00e2n", "Blackwood": "Y Coed Duon", "Bargoed": "Bargod", "Newbridge": "Trecceln", "Abertillery": "Abertyleri", "Caldicot": "Cil-y-coed", "Caerleon": "Caerllion", "Blaina": "Y Blaenau", "Tintern": "Tyndyrn", "Undy": "Gwndy"},
        "min_crimes": 25000,
        "max_crimes": 200000,
        "lsoa_range": (300, 450),
        "min_schools": 150,
        "max_schools": 600,
        "min_stops": 2000,
        "max_stops": 15000,
        "min_rail": 10,
        "max_rail": 120,
        "max_gp": 300,
        "max_dentists": 300,
        "tile_cell": 0.02,
        "min_stopsearch": 0,  # police.uk has no Gwent stop and search records at all
        "alerts": ("Gwent Neighbourhood Matters", "https://www.gwentneighbourhoodmatters.co.uk/"),
    },
    "dyfed-powys": {
        "name": "Dyfed-Powys",
        "police": "Dyfed-Powys Police",
        "country": "Wales",
        "districts": {
            "W06000010": ("Carmarthenshire", ["A001", "A002", "A003", "A005", "A006", "A007", "A008", "A009", "A010", "A011", "A012", "A017", "A018", "A019", "A020", "A021", "A022", "A023", "A024", "A025", "A026", "A027", "A028", "A029", "A030", "A031", "A032", "A033", "A034", "A035", "A037", "A038", "A039", "A040", "A041", "A042", "A043", "A044", "A045", "A046", "A047", "A048", "A049", "A050", "A051", "A052", "A053", "A054", "A055", "A056", "A057", "A058", "A059", "A060", "A061", "A062", "A063", "A064", "A065", "B013", "B014", "B015", "B016"]),
            "W06000008": ("Ceredigion", ["B101", "B102", "B103", "B104", "B105", "B106", "B200", "B201", "B203", "B206", "B207", "B209", "B210", "B211", "B215", "B300", "B301", "B302", "B303", "B305", "B306", "B308", "B400", "B403", "B404", "B406", "B408", "B409", "B500", "B501", "B502", "B503", "B504", "B505", "B506", "B507", "B508", "B509", "B510"]),
            "W06000009": ("Pembrokeshire", ["B217", "B219", "B222", "B223", "C001", "C002", "C003", "C004", "C005", "C006", "C007", "C009", "C011", "C013", "C100", "C101", "C102", "C103", "C104", "C105", "C107", "C109", "C111", "C112", "C113", "C115", "C200", "C201", "C202", "C203", "C204", "C206", "C209", "C211", "C214", "C225", "C300", "C301", "C302", "C303", "C304", "C305", "C306", "C307", "C308", "C312", "C400", "C401", "C402", "C404", "C405", "C406", "C408", "C409", "C411", "C412", "C414", "C419", "C422", "C424"]),
            "W06000023": ("Powys", ["B119", "D101", "D102", "D103", "D104", "D105", "D106", "D107", "D108", "D109", "D110", "D111", "D113", "D114", "D115", "D116", "D117", "D118", "D201", "D202", "D203", "D204", "D206", "D207", "D208", "D209", "D210", "D211", "D212", "D213", "D214", "D215", "D216", "D217", "D301", "D302", "D303", "D304", "D305", "D306", "D307", "D308", "D309", "D310", "D311", "D312", "D313", "D314", "D315", "D316", "D317", "D401", "D402", "D403", "D404", "D406", "D407", "D408", "D409", "D410", "D411", "D412", "D413", "D414", "D416", "D417", "D418", "D500", "D501", "D502", "D503", "D505", "D506"]),
        },
        # four Welsh councils; many police neighbourhoods cross council or force lines (e.g. Presteigne, Hendy,
        # Llangynidr), so file each crime under the council of its nearest LSOA
        "district_by_point": True,
        "lr_districts": {"CARMARTHENSHIRE": "W06000010", "CEREDIGION": "W06000008", "PEMBROKESHIRE": "W06000009", "POWYS": "W06000023"},
        "gias_las": ["Carmarthenshire", "Ceredigion", "Pembrokeshire", "Powys"],
        "os_las_extra": ["Sir Gaerfyrddin - Carmarthenshire", "Sir Ceredigion - Ceredigion", "Sir Benfro - Pembrokeshire", "Powys - Powys"],
        "naptan_areas": ["521", "522", "523", "561"],
        "pc_areas": ["SA", "SY", "LD", "LL", "HR", "NP", "CF"],
        "nhs_pc_re": r"^(SA(1[4-79]|20|3[1-9]|4[0-8]|6[1-9]|7[0-3])\s|SY(1[5-9]|2[0-5])\s|LD[1-8]\s|NP8\s|HR[35]\s)",
        "bbox": (51.55, 52.85, -5.50, -2.95),
        "service_buffer_mi": 2,
        "collision_bbox": (51.55, 52.85, -5.50, -2.95),
        "towns": ['Carmarthen', 'Llanelli', 'Ammanford', 'Llandeilo', 'Newcastle Emlyn', 'Burry Port', 'Kidwelly', 'Whitland', 'St Clears', 'Aberystwyth', 'Cardigan', 'Aberaeron', 'Lampeter', 'New Quay', 'Tregaron', 'Llandysul', 'Haverfordwest', 'Pembroke', 'Pembroke Dock', 'Milford Haven', 'Tenby', 'Fishguard', 'Neyland', 'Narberth', 'St Davids', 'Saundersfoot', 'Brecon', 'Newtown', 'Welshpool', 'Llandrindod Wells', 'Builth Wells', 'Knighton', 'Presteigne', 'Machynlleth', 'Ystradgynlais', 'Hay-on-Wye', 'Crickhowell', 'Llanidloes', 'Rhayader', 'Llanfair Caereinion', 'Talgarth', 'Llanwrtyd Wells', 'Montgomery'],
        "town_alias": {'Carmarthen': 'Caerfyrddin', 'Kidwelly': 'Cydweli', 'Whitland': 'Hendy-Gwyn', 'St Clears': 'Sanclêr', 'Cardigan': 'Aberteifi', 'New Quay': 'Ceinewydd', 'Haverfordwest': 'Hwlffordd', 'Pembroke': 'Penfro', 'Milford Haven': 'Aberdaugleddau', 'Tenby': 'Dinbych-y-Pysgod', 'Fishguard': 'Abergwaun', 'Narberth': 'Arberth', 'St Davids': 'Tyddewi', 'Brecon': 'Aberhonddu', 'Newtown': 'Y Drenewydd', 'Welshpool': 'Y Trallwng', 'Builth Wells': 'Llanfair-ym-Muallt', 'Knighton': 'Tref-y-Clawdd', 'Presteigne': 'Llanandras', 'Hay-on-Wye': 'Y Gelli Gandryll', 'Crickhowell': 'Crughywel', 'Montgomery': 'Trefaldwyn'},
        "min_crimes": 15000,
        "max_crimes": 150000,
        "lsoa_range": (280, 420),
        "min_schools": 150,
        "max_schools": 700,
        "min_stops": 2000,
        "max_stops": 20000,
        "min_rail": 10,
        "max_rail": 150,
        "max_gp": 300,
        "max_dentists": 300,
        "tile_cell": 0.02,
        "min_stopsearch": 150,  # police.uk has no Dyfed-Powys stop and search after Nov 2025
        "alerts": ("Dyfed-Powys Connects", "https://www.dyfed-powysconnects.co.uk/"),
    },
    "south-wales": {
        "name": "South Wales",
        "police": "South Wales Police",
        "country": "Wales",
        "districts": {
            "W06000013": ("Bridgend", ["aberkenfig", "blackmill", "brackla-east-and-coychurch-lower", "brackla-east-central", "brackla-west", "brackla-west-central", "bridgend-central", "bryntirion-laleston-and-merthyr-mawr", "caerau-bridgend", "cefnglas", "coity-higher", "cornelly", "garw-valley", "llangynwyd", "maesteg-east", "maesteg-west", "nantymoel", "newton-bridgend", "nottage", "ogmore-vale", "oldcastle", "pencoed-and-penprysg", "penyfai", "porthcawl-east-central", "porthcawl-west-central", "pyle-kenfig-hill-and-cefn-cribwr", "rest-bay", "st-brides-minor-and-ynysawdre"]),
            "W06000015": ("Cardiff", ["adamsdown", "butetown", "caerau-cardiff", "canton", "cathays", "cyncoed", "ely", "fairwater", "gabalfa", "grangetown", "heath", "lisvane-and-thornhill", "llandaff", "llandaff-north", "llanishen", "llanrumney", "pentwyn", "pentyrch-and-st-fagans", "penylan", "plasnewydd", "pontprennau-and-old-st-mellons", "radyr", "rhiwbina", "riverside", "rumney", "splott", "trowbridge", "whitchurch-and-tongwynlais"]),
            "W06000024": ("Merthyr Tydfil", ["bedlinog-and-trelewis", "cyfarthfa", "dowlais-and-pant", "gurnos", "merthyr-vale", "park", "penydarren", "plymouth-merthyr", "town-merthyr", "treharris", "vaynor"]),
            "W06000012": ("Neath Port Talbot", ["aberavon", "aberdulais", "alltwen", "baglan", "blaengwrach-and-glynneath-west", "briton-ferry-east", "briton-ferry-west", "bryn-and-cwmavon", "bryncoch-north", "bryncoch-south", "cadoxton-neath", "cimla-and-pelenna", "coedffranc-central", "coedffranc-north", "coedffranc-west", "crynant-onllwyn-and-seven-sisters", "cwmllynfell-and-ystalyfera", "cymer-and-glyncorrwg", "dyffryn", "glynneath-central-and-east", "godrer-graig", "gwauncaegurwen-and-lower-brynamman", "gwynfi-and-croeserw", "margam-and-taibach", "neath-east", "neath-north", "neath-south", "pontardawe", "port-talbot", "resolven-and-tonna", "rhos", "sandfields-east", "sandfields-west", "trebanos"]),
            "W06000016": ("Rhondda Cynon Taf", ["aberaman", "abercynon", "aberdare-east", "aberdare-west-and-llwydcoed", "beddau-and-tynynant", "brynna-and-llanharan", "church-village", "cilfynydd", "cwm-clydach", "cwmbach", "cymer", "ferndale-and-maerdy", "gilfachgoch", "glyncoch", "graig-and-pontypridd-west", "hawthorn-and-lower-rhydfelen", "hirwaun-penderyn-and-rhigos", "llanharry", "llantrisant-and-talbot-green", "llantwit-fardre", "llwynypia", "mountain-ash", "penrhiwceibr", "pentre", "penygraig", "penywaun", "pontyclun-central", "pontyclun-east", "pontyclun-west", "pontypridd-town", "porth", "rhydfelen-central", "taffs-well", "tonteg", "tonypandy", "tonyrefail-east", "tonyrefail-west", "trallwng", "trealaw", "treforest", "treherbert", "treorchy", "tylorstown-and-ynyshir", "upper-rhydfelen-and-glyntaf", "ynysybwl", "ystrad"]),
            "W06000011": ("Swansea", ["bishopston", "bonymaen", "castle", "clydach", "cockett", "cwmbwrla", "dunvant-and-killay", "fairwood", "gorseinon-and-penyrheol", "gower", "gowerton", "landore", "llangyfelach", "llansamlet", "llwchwr", "mayals", "morriston", "mumbles", "mynyddbach", "penclawdd", "penderry", "penllergaer", "pennard", "pontarddulais", "pontlliew-and-tircoed", "sketty", "st-thomas", "townhill", "uplands", "waterfront", "waunarlwydd", "west-cross"]),
            "W06000014": ("Vale of Glamorgan", ["baruc", "buttrills", "cadoc", "castleland", "cornerswell", "court", "cowbridge", "dinas-powys", "dyfan", "gibbonsdown", "illtyd", "llandough", "llandow", "llantwit-major", "peterstonsuperely", "plymouth-penarth", "rhoose", "st-athan", "st-augustines", "st-brides-major", "st-nicholas-and-llancarfan", "stanwell", "sully", "wenvoe"]),
        },
        # seven Welsh councils; some police neighbourhoods cross council lines (e.g. Abercynon, Cornelly,
        # Dinas Powys, Vaynor), so file each crime under the council of its nearest LSOA
        "district_by_point": True,
        "lr_districts": {"BRIDGEND": "W06000013", "CARDIFF": "W06000015", "MERTHYR TYDFIL": "W06000024", "NEATH PORT TALBOT": "W06000012", "RHONDDA CYNON TAFF": "W06000016", "SWANSEA": "W06000011", "THE VALE OF GLAMORGAN": "W06000014"},
        "gias_las": ["Bridgend", "Cardiff", "Merthyr Tydfil", "Neath Port Talbot", "Rhondda Cynon Taf", "Swansea", "Vale of Glamorgan"],
        "os_las_extra": ["Pen-y-bont ar Ogwr - Bridgend", "Caerdydd - Cardiff", "Merthyr Tudful - Merthyr Tydfil", "Castell-nedd Port Talbot - Neath Port Talbot", "Rhondda Cynon Taf - Rhondda Cynon Taf", "Abertawe - Swansea", "Bro Morgannwg - the Vale of Glamorgan"],
        "naptan_areas": ["551", "571", "553", "582", "552", "581", "572"],
        "pc_areas": ["CF", "SA", "NP", "LD"],
        "nhs_pc_re": r"^(CF\d+\s|SA([1-9]|1[0-8])\s|NP(8|10)\s)",
        "bbox": (51.35, 51.85, -4.35, -3.05),
        "service_buffer_mi": 2,
        "collision_bbox": (51.35, 51.85, -4.35, -3.05),
        "towns": ["Cardiff", "Swansea", "Bridgend", "Barry", "Neath", "Port Talbot", "Merthyr Tydfil", "Pontypridd", "Aberdare", "Penarth", "Maesteg", "Porthcawl", "Llantrisant", "Mountain Ash", "Pontardawe", "Gorseinon", "Cowbridge", "Llantwit Major", "Porth", "Tonypandy", "Treorchy", "Pontyclun", "Talbot Green", "Dinas Powys", "Glynneath", "Mumbles", "Pencoed", "Ferndale", "Treherbert", "Pontarddulais", "Kenfig Hill"],
        "town_alias": {"Swansea": "Abertawe", "Bridgend": "Pen-y-bont ar Ogwr", "Barry": "Barri", "Glynneath": "Glyn-neath", "Kenfig Hill": "Mynyddcynffig"},
        "min_crimes": 60000,
        "max_crimes": 400000,
        "lsoa_range": (750, 1000),
        "min_schools": 300,
        "max_schools": 1000,
        "min_stops": 2000,
        "max_stops": 30000,
        "min_rail": 30,
        "max_rail": 300,
        "max_gp": 500,
        "max_dentists": 500,
        "tile_cell": 0.02,
        "min_stopsearch": 500,  # police.uk has no South Wales stop and search after Apr 2026
        "alerts": ("South Wales Listens", "https://www.southwaleslistens.co.uk/"),
    },
    "city-of-london": {
        "name": "City of London",
        "police": "City of London Police",
        "districts": {
            "E09000001": ("City of London", ["ban", "bar", "fen", "fle", "liv", "mon"]),
        },
        "district_by_point": False,
        "lr_districts": {"CITY OF LONDON": "E09000001"},
        "gias_las": ["City of London"],
        "os_las_extra": ["City and County of the City of London"],
        "naptan_areas": ["490"],
        "pc_areas": ["EC", "E", "WC", "SE", "N"],
        "nhs_pc_re": r"^(EC[1-4][A-Z]?\s|E1\s|WC[12][A-Z]?\s)",
        "bbox": (51.505, 51.523, -0.118, -0.068),
        "service_buffer_mi": 2,
        "collision_bbox": (51.505, 51.523, -0.118, -0.068),
        "towns": ["City of London"],
        "min_crimes": 3000,
        "max_crimes": 50000,
        "max_rate": 2500,
        "lsoa_range": (4, 12),
        "min_gp": 1,
        "max_gp": 150,
        "min_dentists": 1,
        "max_dentists": 250,
        "min_schools": 3,
        "max_schools": 500,
        "min_stops": 50,
        "max_stops": 30000,
        "min_sales": 50,
        "min_rail": 5,
        "max_rail": 100,
        "min_stopsearch": 200,
        "max_stopsearch": 10000,
        "min_price_sectors": 10,
        "min_hotspots": 50,
        "max_hotspots": 5000,
        "min_collisions": 50,
        "max_collisions": 5000,
        "min_prov_collisions": 10,
        "max_prov_collisions": 2000,
        "min_tiles": 1,
        "min_towns": 1,
        "min_greenspace": 10,
        "min_imd": 4,
        "min_flood": 5,
        "min_broadband": 10,
        "tile_cell": 0.01,
        "alerts": ("City of London Police news", "https://www.cityoflondon.police.uk/news/city-of-london/news/"),
    },
    "metropolitan": {
        "name": "London (Metropolitan)",
        "police": "Metropolitan Police Service",
        "districts": {
            "E09000002": ("Barking and Dagenham", ["E05014053N", "E05014054", "E05014055", "E05014056", "E05014057", "E05014058", "E05014059", "E05014060", "E05014061", "E05014062", "E05014063", "E05014064", "E05014065", "E05014066N", "E05014067", "E05014068", "E05014069", "E05014070", "E05014071"]),
            "E09000003": ("Barnet", ["E05013628", "E05013629", "E05013630", "E05013631", "E05013632", "E05013633", "E05013634", "E05013635", "E05013636", "E05013637", "E05013638", "E05013639", "E05013640", "E05013641", "E05013642", "E05013643", "E05013644", "E05013645", "E05013646", "E05013647", "E05013648", "E05013649", "E05013650", "E05013651"]),
            "E09000004": ("Bexley", ["E05011217", "E05011218", "E05011219", "E05011220", "E05011221", "E05011222", "E05011223", "E05011224", "E05011225", "E05011226", "E05011227", "E05011228", "E05011229", "E05011230", "E05011231", "E05011232", "E05011233"]),
            "E09000005": ("Brent", ["E05013496", "E05013497N", "E05013498", "E05013499", "E05013500", "E05013501N", "E05013502", "E05013503", "E05013504", "E05013505", "E05013506N", "E05013507", "E05013508", "E05013509N", "E05013510", "E05013511", "E05013512", "E05013513", "E05013514N", "E05013515N", "E05013516", "E05013517"]),
            "E09000006": ("Bromley", ["E05013987", "E05013988", "E05013989", "E05013990", "E05013991N", "E05013992", "E05013993", "E05013994", "E05013995", "E05013996", "E05013997", "E05013998", "E05013999", "E05014000", "E05014001", "E05014002", "E05014003", "E05014004", "E05014005", "E05014006", "E05014007", "E05014008"]),
            "E09000007": ("Camden", ["E05013652", "E05013653N", "E05013654", "E05013655", "E05013656", "E05013657", "E05013658", "E05013659", "E05013660N", "E05013661", "E05013662N", "E05013663", "E05013664N", "E05013665", "E05013666", "E05013667N", "E05013668N", "E05013669N", "E05013670", "E05013671"]),
            "E09000008": ("Croydon", ["E05011462", "E05011463", "E05011464", "E05011465N", "E05011466", "E05011467", "E05011468N", "E05011469", "E05011470", "E05011471", "E05011472", "E05011473", "E05011474", "E05011475", "E05011476", "E05011477", "E05011478", "E05011479", "E05011480", "E05011481", "E05011482", "E05011483", "E05011484", "E05011485", "E05011486", "E05011487", "E05011488", "E05011489"]),
            "E09000009": ("Ealing", ["E05013518", "E05013519", "E05013520", "E05013521", "E05013522", "E05013523", "E05013524", "E05013525", "E05013526", "E05013527", "E05013528", "E05013529", "E05013530", "E05013531", "E05013532", "E05013533", "E05013534", "E05013535", "E05013536", "E05013537", "E05013538", "E05013539", "E05013540", "E05013541"]),
            "E09000010": ("Enfield", ["E05013672", "E05013673", "E05013674", "E05013675", "E05013676", "E05013677", "E05013678", "E05013679N", "E05013680", "E05013681", "E05013682N", "E05013683", "E05013684", "E05013685N", "E05013686", "E05013687", "E05013688", "E05013689", "E05013690", "E05013691", "E05013692", "E05013693", "E05013694", "E05013695", "E05013696"]),
            "E09000011": ("Greenwich", ["E05014072", "E05014073", "E05014074", "E05014075", "E05014076", "E05014077", "E05014078", "E05014079", "E05014080", "E05014081N", "E05014082", "E05014083", "E05014084", "E05014085", "E05014086", "E05014087", "E05014088", "E05014089", "E05014090", "E05014091", "E05014092N", "E05014093N", "E05014094N"]),
            "E09000012": ("Hackney", ["E05009367", "E05009368", "E05009369", "E05009370", "E05009371", "E05009372", "E05009373", "E05009374", "E05009375N", "E05009376", "E05009377N", "E05009378", "E05009379", "E05009380", "E05009381", "E05009382", "E05009383", "E05009384", "E05009385", "E05009386", "E05009387"]),
            "E09000013": ("Hammersmith and Fulham", ["E05013733", "E05013734", "E05013735", "E05013736", "E05013737", "E05013738", "E05013739", "E05013740", "E05013741", "E05013742", "E05013743", "E05013744", "E05013745", "E05013746", "E05013747", "E05013748", "E05013749", "E05013750", "E05013751", "E05013752", "E05013753"]),
            "E09000014": ("Haringey", ["E05013585", "E05013586", "E05013587", "E05013588", "E05013589", "E05013590N", "E05013591", "E05013592", "E05013593", "E05013594", "E05013595N", "E05013596", "E05013597", "E05013598", "E05013599", "E05013600", "E05013601", "E05013602", "E05013603N", "E05013604", "E05013605"]),
            "E09000015": ("Harrow", ["E05013542", "E05013543", "E05013544", "E05013545", "E05013546", "E05013547", "E05013548", "E05013549", "E05013550", "E05013551", "E05013552", "E05013553", "E05013554", "E05013555", "E05013556", "E05013557", "E05013558", "E05013559", "E05013560", "E05013561", "E05013562", "E05013563"]),
            "E09000016": ("Havering", ["E05013967", "E05013968", "E05013969", "E05013970", "E05013971", "E05013972", "E05013973", "E05013974", "E05013975", "E05013976", "E05013977", "E05013978", "E05013979", "E05013980", "E05013981", "E05013982", "E05013983", "E05013984", "E05013985", "E05013986"]),
            "E09000017": ("Hillingdon", ["E05013564", "E05013565", "E05013566", "E05013567", "E05013568", "E05013569", "E05013570N", "E05013571", "E05013572", "E05013573", "E05013574", "E05013575", "E05013576", "E05013577", "E05013578", "E05013579", "E05013580N", "E05013581", "E05013582", "E05013583", "E05013584"]),
            "E09000018": ("Hounslow", ["E05013606", "E05013607", "E05013608", "E05013609", "E05013610", "E05013611", "E05013612", "E05013613", "E05013614", "E05013615", "E05013616", "E05013617", "E05013618", "E05013619", "E05013620N", "E05013621N", "E05013622", "E05013623", "E05013624", "E05013625", "E05013626", "E05013627"]),
            "E09000019": ("Islington", ["E05013697", "E05013698", "E05013699", "E05013700", "E05013701", "E05013702", "E05013703", "E05013704", "E05013705", "E05013706", "E05013707", "E05013708", "E05013709", "E05013710", "E05013711", "E05013712", "E05013713"]),
            "E09000020": ("Kensington and Chelsea", ["E05009388", "E05009389", "E05009390N", "E05009391", "E05009392", "E05009393", "E05009394", "E05009395", "E05009396", "E05009397", "E05009398", "E05009399", "E05009400", "E05009401", "E05009402", "E05009403", "E05009404", "E05009405"]),
            "E09000021": ("Kingston upon Thames", ["E05013928", "E05013929", "E05013930", "E05013931", "E05013932", "E05013933", "E05013934", "E05013935", "E05013936", "E05013937", "E05013938", "E05013939", "E05013940", "E05013941", "E05013942", "E05013943", "E05013944", "E05013945", "E05013946"]),
            "E09000022": ("Lambeth", ["E05014095N", "E05014096N", "E05014097N", "E05014098N", "E05014099", "E05014100", "E05014101", "E05014102", "E05014103", "E05014104", "E05014105", "E05014106", "E05014107", "E05014108", "E05014109", "E05014110", "E05014111", "E05014112", "E05014113", "E05014114", "E05014115", "E05014116", "E05014117", "E05014118", "E05014119"]),
            "E09000023": ("Lewisham", ["E05013714", "E05013715", "E05013716", "E05013717", "E05013718", "E05013719", "E05013720", "E05013721", "E05013722", "E05013723", "E05013724", "E05013725N", "E05013726", "E05013727N", "E05013728", "E05013729", "E05013730N", "E05013731", "E05013732"]),
            "E09000024": ("Merton", ["E05013810", "E05013811", "E05013812", "E05013813", "E05013814", "E05013815", "E05013816", "E05013817", "E05013818", "E05013819", "E05013820", "E05013821", "E05013822", "E05013823", "E05013824", "E05013825", "E05013826", "E05013827", "E05013828", "E05013829"]),
            "E09000025": ("Newham", ["E05013904", "E05013905", "E05013906", "E05013907", "E05013908", "E05013909", "E05013910", "E05013911", "E05013912", "E05013913", "E05013914", "E05013915", "E05013916", "E05013917N", "E05013918", "E05013919", "E05013920", "E05013921", "E05013922", "E05013923", "E05013924N", "E05013925N", "E05013926", "E05013927N"]),
            "E09000026": ("Redbridge", ["E05011234", "E05011235", "E05011236", "E05011237", "E05011238", "E05011239", "E05011240N", "E05011241", "E05011242", "E05011243", "E05011244", "E05011245", "E05011246N", "E05011247N", "E05011248", "E05011249", "E05011250", "E05011251", "E05011252", "E05011253N", "E05011254", "E05011255"]),
            "E09000027": ("Richmond upon Thames", ["E05013774", "E05013775N", "E05013776N", "E05013777N", "E05013778N", "E05013779", "E05013780N", "E05013781", "E05013782", "E05013783", "E05013784", "E05013785", "E05013786N", "E05013787", "E05013788N", "E05013789", "E05013790", "E05013791"]),
            "E09000028": ("Southwark", ["E05011095", "E05011096", "E05011097", "E05011098", "E05011099", "E05011100", "E05011101", "E05011102", "E05011103", "E05011104", "E05011105", "E05011106", "E05011107", "E05011108", "E05011109", "E05011110", "E05011111", "E05011112", "E05011113", "E05011114", "E05011115", "E05011116", "E05011117"]),
            "E09000029": ("Sutton", ["E05013754", "E05013755", "E05013756", "E05013757", "E05013758", "E05013759", "E05013760", "E05013761", "E05013762", "E05013763", "E05013764", "E05013765", "E05013766", "E05013767", "E05013768", "E05013769", "E05013770", "E05013771", "E05013772", "E05013773"]),
            "E09000030": ("Tower Hamlets", ["E05009317", "E05009318", "E05009319", "E05009320", "E05009321", "E05009322", "E05009323", "E05009324", "E05009325", "E05009326", "E05009327", "E05009328", "E05009329", "E05009330", "E05009331", "E05009332", "E05009333", "E05009334", "E05009335", "E05009336"]),
            "E09000031": ("Waltham Forest", ["E05013882", "E05013883", "E05013884", "E05013885", "E05013886", "E05013887", "E05013888", "E05013889", "E05013890", "E05013891", "E05013892", "E05013893", "E05013894", "E05013895", "E05013896", "E05013897", "E05013898", "E05013899", "E05013900", "E05013901", "E05013902", "E05013903"]),
            "E09000032": ("Wandsworth", ["E05014009", "E05014010", "E05014011", "E05014012", "E05014013", "E05014014", "E05014015", "E05014016", "E05014017", "E05014018", "E05014019", "E05014020", "E05014021", "E05014022", "E05014023", "E05014024", "E05014025", "E05014026", "E05014027", "E05014028", "E05014029", "E05014030"]),
            "E09000033": ("Westminster", ["E05013792", "E05013793", "E05013794", "E05013795", "E05013796N", "E05013797N", "E05013798N", "E05013799", "E05013800", "E05013801N", "E05013802N", "E05013803", "E05013804", "E05013805N", "E05013806N", "E05013807", "E05013808N", "E05013809"]),
        },
        "district_by_point": True,
        "lr_districts": {"BARKING AND DAGENHAM": "E09000002", "BARNET": "E09000003", "BEXLEY": "E09000004", "BRENT": "E09000005", "BROMLEY": "E09000006", "CAMDEN": "E09000007", "CROYDON": "E09000008", "EALING": "E09000009", "ENFIELD": "E09000010", "GREENWICH": "E09000011", "HACKNEY": "E09000012", "HAMMERSMITH AND FULHAM": "E09000013", "HARINGEY": "E09000014", "HARROW": "E09000015", "HAVERING": "E09000016", "HILLINGDON": "E09000017", "HOUNSLOW": "E09000018", "ISLINGTON": "E09000019", "KENSINGTON AND CHELSEA": "E09000020", "KINGSTON UPON THAMES": "E09000021", "LAMBETH": "E09000022", "LEWISHAM": "E09000023", "MERTON": "E09000024", "NEWHAM": "E09000025", "REDBRIDGE": "E09000026", "RICHMOND UPON THAMES": "E09000027", "SOUTHWARK": "E09000028", "SUTTON": "E09000029", "TOWER HAMLETS": "E09000030", "WALTHAM FOREST": "E09000031", "WANDSWORTH": "E09000032", "CITY OF WESTMINSTER": "E09000033"},
        "gias_las": ["Barking and Dagenham", "Barnet", "Bexley", "Brent", "Bromley", "Camden", "Croydon", "Ealing", "Enfield", "Greenwich", "Hackney", "Hammersmith and Fulham", "Haringey", "Harrow", "Havering", "Hillingdon", "Hounslow", "Islington", "Kensington and Chelsea", "Kingston upon Thames", "Lambeth", "Lewisham", "Merton", "Newham", "Redbridge", "Richmond upon Thames", "Southwark", "Sutton", "Tower Hamlets", "Waltham Forest", "Wandsworth", "Westminster"],
        "os_las_extra": ["City of Westminster"],
        "naptan_areas": ["490"],
        "pc_areas": ["E", "EC", "N", "NW", "SE", "SW", "W", "WC", "BR", "CR", "DA", "EN", "HA", "IG", "KT", "RM", "SM", "TW", "UB", "WD", "TN"],
        "nhs_pc_re": r"^(E(\d|1\d|20)|EC\d|N(\d|1\d|2[0-2])|NW(\d|1[01])|SE(\d|1\d|2[0-8])|SW(\d|1\d|20)|W(\d|1[0-4])|WC\d|BR[1-8]|CR[0245789]|DA([15678]|1[4-8])|EN[1-5]|HA[0-9]|IG[1-8]|KT[1-69]|RM[1-9]|RM1[0-4]|SM[1-7]|TW[1-9]|TW1[0-4]|UB[1-9]|UB1[018]|TN16)\s",
        "bbox": (51.28, 51.70, -0.52, 0.34),
        "service_buffer_mi": 2,
        "collision_bbox": (51.28, 51.70, -0.52, 0.34),
        "towns": ["Westminster", "Camden Town", "Croydon", "Stratford", "Brixton", "Wembley", "Ilford", "Romford", "Kingston upon Thames", "Richmond", "Ealing", "Harrow", "Enfield", "Barnet", "Bromley", "Sutton", "Wimbledon", "Lewisham", "Greenwich", "Woolwich", "Hackney", "Islington", "Peckham", "Clapham", "Fulham", "Hammersmith", "Kensington", "Chelsea", "Uxbridge", "Hounslow", "Twickenham", "Orpington", "Bexleyheath", "Barking", "Dagenham", "Walthamstow", "Tottenham", "Wood Green", "Edgware", "Finchley", "Hendon", "Pinner", "Ruislip", "Hayes", "Feltham", "Putney", "Battersea", "Camberwell", "Catford", "Eltham", "Sidcup", "Chingford", "Leyton", "East Ham"],
        "town_alias": {"Westminster": "City of Westminster", "Richmond": "Richmond upon Thames"},
        "min_crimes": 500000,
        "max_crimes": 2000000,
        "lsoa_range": (4800, 5200),
        "min_schools": 2500,
        "max_schools": 4500,
        "min_stops": 15000,
        "max_stops": 45000,
        "min_rail": 200,
        "max_rail": 1000,
        "max_gp": 2500,
        "max_dentists": 3500,
        "min_stopsearch": 20000,
        "max_stopsearch": 250000,
        "min_hotspots": 5000,
        "max_hotspots": 200000,
        "min_collisions": 5000,
        "max_collisions": 100000,
        "min_prov_collisions": 1000,
        "max_prov_collisions": 40000,
        "tile_cell": 0.02,
        "alerts": ("Met Engage", "https://www.metengage.co.uk/"),
    },
}
DEFAULT = "cambridgeshire"


def force_id():
    for a in sys.argv[1:]:
        if a.startswith("--force-id="):
            return a.split("=", 1)[1]
    return os.environ.get("SL_FORCE") or DEFAULT


ID = force_id()
if ID not in FORCES:
    raise SystemExit(f"unknown force {ID!r}; known: {', '.join(FORCES)}")
CFG = FORCES[ID]
NAME = CFG["name"]
DIST = CFG["districts"]
CODES = set(DIST)
IS_DEFAULT = ID == DEFAULT
# Per-force output and raw caches. Cambridgeshire keeps the original paths.
OUT = os.path.join(ROOT, "public", "data") if IS_DEFAULT else os.path.join(ROOT, "public", "data", "f", ID)
FEEDS = os.path.join(ROOT, "public", "feeds") if IS_DEFAULT else os.path.join(ROOT, "public", "feeds", ID)
RAW = os.path.join(ROOT, "raw") if IS_DEFAULT else os.path.join(ROOT, "raw", "f", ID)
# National downloads shared by every force (GIAS, NHS ODS, Land Registry, STATS19, IoD, Census, VOA ...)
RAW_NAT = os.path.join(ROOT, "raw")
WEB_PATH = "" if IS_DEFAULT else f"f/{ID}/"  # relative to public/data and public/feeds
for d in (OUT, RAW, RAW_NAT, FEEDS):
    os.makedirs(d, exist_ok=True)


def in_bbox(lat, lon, pad=0.0):
    a, b, c, d = CFG["bbox"]
    return a - pad <= lat <= b + pad and c - pad <= lon <= d + pad


_OC = None


def in_pc_areas(pc):
    """True if a postcode/outcode is in one of this force's postcode areas. The area letters must be
    followed by a digit, so a one-letter area like S (Worksop S80/S81) does not also match SA, SN, SW..."""
    import re
    global _AREA_RE
    try:
        rx = _AREA_RE
    except NameError:
        rx = _AREA_RE = re.compile(r"^(" + "|".join(CFG["pc_areas"]) + r")\d")
    return bool(rx.match(pc or ""))


def postcode_filter(candidates):
    """Return f(pc_without_space) -> bool for postcodes in this force.

    For forces whose postcode areas straddle neighbours (e.g. NN/MK/LE), keep only
    outcodes that postcodes.io says touch one of the force's districts. Cached per force.
    """
    global _OC
    areas = tuple(CFG["pc_areas"])
    if CFG.get("pc_whole_areas"):
        return in_pc_areas
    if True:
        import json, urllib.request, time
        cf = os.path.join(RAW, "outcodes.json")
        cache = json.load(open(cf)) if os.path.exists(cf) else {}
        names = {v[0] for v in DIST.values()} | set(CFG.get("ad_alias", {}))  # postcodes.io formal names
        todo = sorted({c for c in candidates if c and in_pc_areas(c) and c not in cache})
        for oc in todo:
            for i in range(4):
                try:
                    req = urllib.request.Request(f"https://api.postcodes.io/outcodes/{oc}", headers={"User-Agent": "StreetLens/1.0"})
                    with urllib.request.urlopen(req, timeout=30) as r:
                        cache[oc] = (json.load(r).get("result") or {}).get("admin_district") or []
                    break
                except urllib.error.HTTPError as e:
                    if e.code == 404:
                        cache[oc] = []
                        break
                    time.sleep(1 + i)
                except Exception:
                    time.sleep(1 + i)
        json.dump(cache, open(cf, "w"))
        _OC = {oc for oc, ds in cache.items() if names & set(ds)}
        print("postcode filter:", len(_OC), "outcodes in", NAME)
    return lambda pc: len(pc) > 3 and pc[:-3] in _OC


def nb_polygons():
    """police.uk neighbourhood boundaries for this force, as {id: [(lat, lon), ...]}. Cached in RAW/nb-boundaries.json."""
    import json, urllib.request, time
    f = os.path.join(RAW, "nb-boundaries.json")
    ids = [n for d in DIST.values() for n in d[1]]
    b = json.load(open(f)) if os.path.exists(f) else {}
    if not all(n in b for n in ids):
        for n in ids:
            if n in b:
                continue
            for i in range(5):
                try:
                    req = urllib.request.Request(f"https://data.police.uk/api/{ID}/{n}/boundary", headers={"User-Agent": "StreetLens/1.0"})
                    raw = json.load(urllib.request.urlopen(req, timeout=60))
                    b[n] = ":".join(f"{p['latitude']},{p['longitude']}" for p in raw)
                    break
                except urllib.error.HTTPError as e:
                    if e.code == 404:  # neighbourhood no longer on police.uk: skip it with a warning
                        print(f"WARNING neighbourhood {n}: boundary not found on police.uk (404), skipped")
                        b[n] = ""
                        break
                    time.sleep(2 * (i + 1))
                except Exception:
                    time.sleep(2 * (i + 1))
        json.dump(b, open(f, "w"))
    return {n: [tuple(map(float, x.split(","))) for x in s.split(":")] for n, s in b.items() if s}


def buffer_filter(miles):
    """Return f(lat, lon) -> True when the point is inside the force's neighbourhood polygons or within `miles` of them."""
    import math
    polys = list(nb_polygons().values())
    dense = []
    for pl in polys:
        for (a, b), (c, d) in zip(pl, pl[1:] + pl[:1]):
            steps = max(1, int(math.hypot(c - a, (d - b) * 0.62) / 0.003))
            dense += [(a + (c - a) * k / steps, b + (d - b) * k / steps) for k in range(steps)]
    bb = [(min(p[0] for p in pl), max(p[0] for p in pl), min(p[1] for p in pl), max(p[1] for p in pl), pl) for pl in polys]
    cell = 0.05
    grid = {}
    for la, lo in dense:
        grid.setdefault((int(la / cell), int(lo / cell)), []).append((la, lo))
    pad = int(miles / 69 / cell) + 1

    def inside(la, lo, pl):
        c = False
        j = len(pl) - 1
        for i in range(len(pl)):
            yi, xi = pl[i]
            yj, xj = pl[j]
            if (xi > lo) != (xj > lo) and la < (yj - yi) * (lo - xi) / (xj - xi) + yi:
                c = not c
            j = i
        return c

    def f(la, lo):
        for a0, a1, o0, o1, pl in bb:
            if a0 <= la <= a1 and o0 <= lo <= o1 and inside(la, lo, pl):
                return True
        i, j = int(la / cell), int(lo / cell)
        m2 = (miles / 69.0) ** 2
        for di in range(-pad, pad + 1):
            for dj in range(-pad, pad + 1):
                for a, b in grid.get((i + di, j + dj), ()):
                    if (a - la) ** 2 + ((b - lo) * math.cos(math.radians(la))) ** 2 <= m2:
                        return True
        return False

    return f


def lsoa_centroids_national():
    """ONS 2021 LSOA population-weighted centroids for England and Wales (OGL), {code: (lat, lon)}.
    Cached once in raw/lsoa_pwc_2021.json and shared by every force. Stops the build if the download is incomplete."""
    import json, urllib.request, urllib.parse, time
    f = os.path.join(RAW_NAT, "lsoa_pwc_2021.json")
    if os.path.exists(f):
        c = json.load(open(f))
        if len(c) >= 35000:
            return {k: tuple(v) for k, v in c.items()}
    base = "https://services-eu1.arcgis.com/6BsumkdKnml1ntNV/arcgis/rest/services/2021_LSOA_Population_Weighted_Centroid/FeatureServer/0/query"
    c = {}
    for off in range(0, 36000, 1000):
        qs = urllib.parse.urlencode({"where": "1=1", "outFields": "CODE", "returnGeometry": "true", "outSR": "4326", "f": "json",
                                     "resultOffset": off, "resultRecordCount": 1000, "orderByFields": "OBJECTID"})
        for k in range(5):
            try:
                d = json.load(urllib.request.urlopen(urllib.request.Request(base + "?" + qs, headers={"User-Agent": "StreetLens/1.0"}), timeout=90))
                break
            except Exception as e:
                if k == 4:
                    raise SystemExit(f"LSOA centroid download failed at offset {off}: {e}")
                time.sleep(3 * (k + 1))
        for ft in d.get("features", []):
            g = ft.get("geometry") or {}
            if g.get("y") is not None:
                c[ft["attributes"]["CODE"]] = (round(g["y"], 6), round(g["x"], 6))
    if len(c) < 35000:
        raise SystemExit(f"too few LSOA centroids downloaded: {len(c)}; not writing anything")
    json.dump(c, open(f, "w"))
    return c


def lsoa_lad():
    """LSOA 2021 -> local authority district code (2024), from IoD 2025 File 7 (England)."""
    import csv
    f = os.path.join(RAW_NAT, "iod2025_file7.csv")
    if not os.path.exists(f):
        raise SystemExit("raw/iod2025_file7.csv missing; run scripts/fetch_national.py first")
    with open(f, newline="", encoding="utf-8-sig") as fh:
        return {r["LSOA code (2021)"]: r["Local Authority District code (2024)"] for r in csv.DictReader(fh)}


WALES_LAD = {"Isle of Anglesey": "W06000001", "Gwynedd": "W06000002", "Conwy": "W06000003", "Denbighshire": "W06000004",
             "Flintshire": "W06000005", "Wrexham": "W06000006", "Powys": "W06000023", "Ceredigion": "W06000008",
             "Pembrokeshire": "W06000009", "Carmarthenshire": "W06000010", "Swansea": "W06000011", "Neath Port Talbot": "W06000012",
             "Bridgend": "W06000013", "Vale of Glamorgan": "W06000014", "Cardiff": "W06000015", "Rhondda Cynon Taf": "W06000016",
             "Merthyr Tydfil": "W06000024", "Caerphilly": "W06000018", "Blaenau Gwent": "W06000019", "Torfaen": "W06000020",
             "Monmouthshire": "W06000021", "Newport": "W06000022"}


def lsoa_lad_wales():
    """LSOA 2021 -> Welsh council code, from the WIMD 2025 LSOA table (Welsh Government, OGL), which names each
    LSOA's local authority. The English IoD File 7 has no Welsh LSOAs. Cached in raw/."""
    import csv, os, zipfile, re, html, urllib.request
    f = os.path.join(RAW_NAT, "wimd2025_lsoa_lad.csv")
    if not os.path.exists(f):
        src = os.path.join(RAW_NAT, "wimd2025.ods")
        if not os.path.exists(src):
            url = "https://www.gov.wales/sites/default/files/statistics-and-research/2025-11/wimd-2025-index-and-domain-ranks-by-small-area.ods"
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "StreetLens/1.0"}), timeout=120) as r, open(src, "wb") as o:
                o.write(r.read())
        x = zipfile.ZipFile(src).read("content.xml").decode()
        i = x.find('table:name="Deciles_quintiles_quartiles"'); j = x.find("</table:table>", i)
        rows = []
        for r in re.findall(r"<table:table-row[^>]*>(.*?)</table:table-row>", x[i:j], re.S):
            c = []
            for m in re.finditer(r"<table:table-cell([^>]*?)(?:/>|>(.*?)</table:table-cell>)", r, re.S):
                rep = re.search(r'table:number-columns-repeated="(\d+)"', m.group(1))
                txt = html.unescape(re.sub("<[^>]+>", "", m.group(2) or ""))
                c += [txt] * min(int(rep.group(1)) if rep else 1, 20)
            if c and c[0].startswith("W01") and len(c) > 2 and c[2] in WALES_LAD:
                rows.append((c[0], WALES_LAD[c[2]]))
        if len(rows) < 1900:
            raise SystemExit(f"too few Welsh LSOAs in WIMD lookup: {len(rows)}")
        with open(f, "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(["lsoa", "lad"]); w.writerows(rows)
    with open(f, newline="") as fh:
        return {r["lsoa"]: r["lad"] for r in csv.DictReader(fh)}


def wales_lsoa_census():
    """Welsh LSOA 2021 -> (name, council name, Census 2021 population), from ONS Census 2021 TS007A (via Nomis, OGL).
    Used for Wales because the English IoD 2025 File 7 has no Welsh LSOAs."""
    import csv, io, zipfile
    z = zipfile.ZipFile(os.path.join(RAW_NAT, "census", "census2021-ts007a.zip"))
    lad = lsoa_lad_wales()
    names = {v: k for k, v in WALES_LAD.items()}
    out = {}
    for r in csv.DictReader(io.TextIOWrapper(z.open("census2021-ts007a-lsoa.csv"), encoding="latin-1")):
        c = r["geography code"]
        if c.startswith("W01"):
            out[c] = (r["geography"], names.get(lad.get(c), ""), int(r["Age: Total"]))
    return out


def point_district_lookup():
    """f(lat, lon) -> GSS district code of the nearest in-force LSOA centroid (within ~3 km), else None.
    Used where police neighbourhoods straddle council districts (e.g. Suffolk)."""
    cents, lad = lsoa_centroids_national(), lsoa_lad()
    if CFG.get("country") == "Wales":
        lad = dict(lad); lad.update(lsoa_lad_wales())
    cell = 0.03
    grid = {}
    n = 0
    for code, (la, lo) in cents.items():
        d = lad.get(code)
        if d in CODES:
            grid.setdefault((int(la / cell), int(lo / cell)), []).append((la, lo, d))
            n += 1
    if n < 50:
        raise SystemExit(f"only {n} LSOA centroids matched {NAME}'s districts; stopping")

    def f(la, lo):
        i, j = int(la / cell), int(lo / cell)
        bd, bc = 1e9, None
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                for a, b, d in grid.get((i + di, j + dj), ()):
                    x = (a - la) ** 2 + ((b - lo) * 0.62) ** 2
                    if x < bd:
                        bd, bc = x, d
        return bc if bd <= 0.0008 else None
    return f

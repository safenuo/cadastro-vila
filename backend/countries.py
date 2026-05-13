import re
import unicodedata


COUNTRIES = [
    "Afeganistão", "África do Sul", "Albânia", "Alemanha", "Andorra", "Angola",
    "Antígua e Barbuda", "Arábia Saudita", "Argélia", "Argentina", "Armênia",
    "Austrália", "Áustria", "Azerbaijão", "Bahamas", "Bahrein", "Bangladesh",
    "Barbados", "Bélgica", "Belize", "Benim", "Bielorrússia", "Bolívia",
    "Bósnia e Herzegovina", "Botsuana", "Brasil", "Brunei", "Bulgária",
    "Burkina Faso", "Burundi", "Butão", "Cabo Verde", "Camarões", "Camboja",
    "Canadá", "Catar", "Cazaquistão", "Chade", "Chile", "China", "Chipre",
    "Colômbia", "Comores", "Congo", "Coreia do Norte", "Coreia do Sul",
    "Costa do Marfim", "Costa Rica", "Croácia", "Cuba", "Dinamarca",
    "Djibuti", "Dominica", "Egito", "El Salvador", "Emirados Árabes Unidos",
    "Equador", "Eritreia", "Eslováquia", "Eslovênia", "Espanha",
    "Estados Unidos", "Estônia", "Eswatini", "Etiópia", "Fiji", "Filipinas",
    "Finlândia", "França", "Gabão", "Gâmbia", "Gana", "Geórgia", "Granada",
    "Grécia", "Guatemala", "Guiana", "Guiné", "Guiné Equatorial",
    "Guiné-Bissau", "Haiti", "Holanda", "Honduras", "Hungria", "Iêmen",
    "Ilhas Marshall", "Ilhas Salomão", "Índia", "Indonésia", "Irã", "Iraque",
    "Irlanda", "Islândia", "Israel", "Itália", "Jamaica", "Japão",
    "Jordânia", "Kiribati", "Kuwait", "Laos", "Lesoto", "Letônia", "Líbano",
    "Libéria", "Líbia", "Liechtenstein", "Lituânia", "Luxemburgo",
    "Macedônia do Norte", "Madagascar", "Malásia", "Malawi", "Maldivas",
    "Mali", "Malta", "Marrocos", "Maurício", "Mauritânia", "México",
    "Micronésia", "Moçambique", "Moldávia", "Mônaco", "Mongólia",
    "Montenegro", "Myanmar", "Namíbia", "Nauru", "Nepal", "Nicarágua",
    "Níger", "Nigéria", "Noruega", "Nova Zelândia", "Omã", "Palau",
    "Palestina", "Panamá", "Papua-Nova Guiné", "Paquistão", "Paraguai",
    "Peru", "Polônia", "Portugal", "Quênia", "Quirguistão", "Reino Unido",
    "República Centro-Africana", "República Democrática do Congo",
    "República Dominicana", "República Tcheca", "Romênia", "Ruanda", "Rússia",
    "Samoa", "San Marino", "Santa Lúcia", "São Cristóvão e Névis",
    "São Tomé e Príncipe", "São Vicente e Granadinas", "Seicheles", "Senegal",
    "Serra Leoa", "Sérvia", "Singapura", "Síria", "Somália", "Sri Lanka",
    "Sudão", "Sudão do Sul", "Suécia", "Suíça", "Suriname", "Tailândia",
    "Taiwan", "Tajiquistão", "Tanzânia", "Timor-Leste", "Togo", "Tonga",
    "Trinidad e Tobago", "Tunísia", "Turcomenistão", "Turquia", "Tuvalu",
    "Ucrânia", "Uganda", "Uruguai", "Uzbequistão", "Vanuatu", "Vaticano",
    "Venezuela", "Vietnã", "Zâmbia", "Zimbábue",
]

VALID_COUNTRIES = set(COUNTRIES)


def _key(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value or "")
    ascii_value = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", ascii_value.lower()).strip()


COUNTRY_BY_KEY = {_key(country): country for country in COUNTRIES}
COUNTRY_ALIASES = {
    "br": "Brasil",
    "brasil": "Brasil",
    "brazil": "Brasil",
    "it": "Itália",
    "italia": "Itália",
    "italy": "Itália",
    "pt": "Portugal",
    "portugal": "Portugal",
    "eua": "Estados Unidos",
    "estados unidos": "Estados Unidos",
    "united states": "Estados Unidos",
    "us": "Estados Unidos",
    "usa": "Estados Unidos",
}


def normalize_country(value: str) -> str | None:
    key = _key(value)
    if not key:
        return None
    return COUNTRY_ALIASES.get(key) or COUNTRY_BY_KEY.get(key)


def is_valid_country(value: str) -> bool:
    return normalize_country(value) is not None

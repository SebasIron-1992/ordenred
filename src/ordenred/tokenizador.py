"""M1 · Tokenizador (contrato C1). Dueño: rol 5.

Tokenización léxica, normalización y reconocimiento de entidades de red
(AIMA §24.1.1, pp. 875–877; §24.1.4 sobre palabras desconocidas <UNK>, p. 881).
"""
from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata

TIPOS = ("PALABRA", "IP", "CIDR", "NUM", "RANGO", "IFAZ")

# Octeto IPv4 válido: 0..255 sin ceros a la izquierda innecesarios.
_OCTETO = r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"
_IPV4 = rf"{_OCTETO}(?:\.{_OCTETO}){{3}}"
_PREFIJO_CIDR = r"(?:3[0-2]|[12]?\d)"

_RE_CIDR = re.compile(rf"^{_IPV4}/{_PREFIJO_CIDR}$")
_RE_IP = re.compile(rf"^{_IPV4}$")
_RE_RANGO = re.compile(r"^(\d+)([-:])(\d+)$")
_RE_NUM = re.compile(r"^\d+$")
_RE_IFAZ = re.compile(
    r"^(?:"
    r"(?:eth|wlan|enp|ens|eno|enx|wlp|wls|br|tun|tap|wg|docker|virbr|bond|vlan|veth|lo)\d+(?:[a-z]\d+)*(?:\.\d+)?"
    r"|"
    r"(?:gi|fa|te|se|po|vl|gigabitethernet|fastethernet|tengigabitethernet|ethernet|serial|port-channel|loopback)\d+(?:/\d+)*(?:\.\d+)?"
    r")$",
    re.IGNORECASE,
)

# Separadores externos de puntuación (no dividen '.', '/', ':' ni '-' internos).
_RE_SEPARADOR = re.compile(r"[\s,;!?¡¿()\[\]\"'«»]+")
_PUNTUACION_BORDES = ".,;:!?¡¿()[]\"'«»-"

_CONTRACCIONES = {
    "al": ("a", "el"),
    "del": ("de", "el"),
}

_PUERTO_MAX = 65535


@dataclass(frozen=True)
class Token:
    """Unidad mínima que circula por todo el pipeline.

    texto: tal como lo escribió el usuario ("Bloqueá", "10.0.0.0/8").
    forma: normalizada, en minúsculas y sin tildes ("bloquea", "10.0.0.0/8").
    tipo:  uno de TIPOS.
    """

    texto: str
    forma: str
    tipo: str

    def __post_init__(self) -> None:
        if self.tipo not in TIPOS:
            raise ValueError(f"tipo de token desconocido: {self.tipo!r}; válidos: {TIPOS}")

    @property
    def terminal(self) -> str:
        """Símbolo que ve la gramática: la forma si es PALABRA; si no, "<IP>", "<CIDR>", "<NUM>", "<RANGO>" o "<IFAZ>"."""
        return self.forma if self.tipo == "PALABRA" else f"<{self.tipo}>"


def normalizar(cadena: str) -> str:
    """Convierte a minúsculas y elimina tildes/diacríticos preservando la «ñ»."""
    minuscula = cadena.lower()
    salida: list[str] = []
    for ch in minuscula:
        if ch == "ñ":
            salida.append("ñ")
            continue
        descomp = unicodedata.normalize("NFD", ch)
        for c in descomp:
            if unicodedata.category(c) != "Mn":
                salida.append(c)
    return "".join(salida)


def _clasificar(bruto: str, forma: str) -> str:
    """Determina el tipo de un token según el contrato C1."""
    if _RE_CIDR.match(forma):
        return "CIDR"
    if _RE_IP.match(forma):
        return "IP"
    m_rango = _RE_RANGO.match(forma)
    if m_rango is not None:
        inicio = int(m_rango.group(1))
        fin = int(m_rango.group(3))
        if 0 <= inicio <= fin <= _PUERTO_MAX:
            return "RANGO"
    if _RE_IFAZ.match(bruto):
        return "IFAZ"
    if _RE_NUM.match(forma):
        return "NUM"
    return "PALABRA"


def tokenizar(texto: str) -> list[Token]:
    """Divide una orden en español en tokens tipados (AIMA §24.1.1, pp. 875–877).

    - Reconoce CIDR (10.0.0.0/8), IP (10.0.0.5), RANGO (1000-2000 o 1000:2000),
      IFAZ (eth0, eth0.100, wlan1, enp3s0, Gi0/1) y NUM (22).
    - Rechaza IP/CIDR fuera de rango (p. ej. 10.0.0.256 o 10.0.0.0/33),
      clasificándolos como PALABRA para que el resto del sistema los trate como <UNK>.
    - Normaliza: minúsculas y sin tildes (preservando «ñ»).
    - Separa contracciones del español: «al» → «a el», «del» → «de el».
    """
    if not isinstance(texto, str):
        raise TypeError(f"texto debe ser str, no {type(texto).__name__}")

    tokens: list[Token] = []
    for pieza in _RE_SEPARADOR.split(texto.strip()):
        if not pieza:
            continue
        bruto = pieza.strip(_PUNTUACION_BORDES)
        if not bruto:
            continue

        forma = normalizar(bruto)
        tipo = _clasificar(bruto, forma)

        if tipo == "PALABRA" and forma in _CONTRACCIONES:
            primera, segunda = _CONTRACCIONES[forma]
            texto_primera = primera.capitalize() if bruto[0].isupper() else primera
            tokens.append(Token(texto_primera, primera, "PALABRA"))
            tokens.append(Token(segunda, segunda, "PALABRA"))
        else:
            tokens.append(Token(bruto, forma, tipo))

    return tokens

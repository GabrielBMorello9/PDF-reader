# utils_save.py  (ou cole no seu main.py)
from pathlib import Path
import json
import re
from datetime import datetime

def _sanitize_filename(s: str) -> str:
    """Remove caracteres inválidos e espaços; deixa apenas letras, dígitos, - e _."""
    if not s:
        return ""
    s = s.strip()
    s = s.replace(" ", "_")
    s = re.sub(r"[^A-Za-z0-9\-_]", "", s)
    return s or ""

def save_parsed_by_pedido(parsed: dict, out_dir: str = "ordenes_de_compra_procesadas") -> Path:
    """
    Salva o dicionário `parsed` em <out_dir>/<pedido>.json.
    - parsed: dicionário retornado por parse_oc_text (deve conter chave 'pedido')
    - out_dir: pasta de saída (criada se não existir)
    Retorna o Path do ficheiro gravado.
    """
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    pedido_raw = parsed.get("pedido") or ""
    pedido_clean = _sanitize_filename(str(pedido_raw))

    if not pedido_clean:
        # fallback: usar timestamp para evitar sobrescrita
        pedido_clean = f"pedido_{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}"

    file_path = out_path / f"{pedido_clean}.json"

    # gravar JSON com indentação e preservando caracteres unicode
    file_path.write_text(json.dumps(parsed, ensure_ascii=False, indent=2), encoding="utf-8")

    return file_path
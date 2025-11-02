# parse_oc.py
import re
from typing import Optional, Dict, Any, List

def _norm_num(s: Optional[str]) -> Optional[float]:
    """
    Normaliza números do formato local para float Python.
    Ex.: "1.289.568,00" -> 1289568.0 ; "83,232.00" -> 83232.0
    Retorna None se s for None ou vazia.
    """
    if not s:
        return None
    s = s.strip()
    # se contiver vírgula e ponto, assumir ponto como separador de milhares e vírgula decimal
    if "." in s and "," in s:
        s = s.replace(".", "").replace(",", ".")
    else:
        # se só tiver ponto como separador de milhares (ex: "1.000") e vírgula decimal ausente,
        # tentamos decidir: se houver mais de 2 dígitos após o último ponto, é milhares
        last_dot_idx = s.rfind(".")
        if last_dot_idx != -1 and len(s) - last_dot_idx - 1 != 2:
            s = s.replace(".", "")
        s = s.replace(",", ".")
    try:
        return float(s)
    except Exception:
        return None

def parse_oc_text(text: str) -> Dict[str, Any]:
    """
    Recebe uma string (texto extraído do PDF) e retorna um dicionário com:
    - metadados: cuit, pedido, fecha, fecha_entrega, subtotal, total, filas, cantidad_total
    - items: lista de dicts com campos codigo, pres, cantidad, descripcion, unit, precio, monto
    """
    txt = re.sub(r"\r\n", "\n", text or "")
    txt = re.sub(r"[ \t]+", " ", txt)  # normaliza espaços repetidos

    out: Dict[str, Any] = {}

    # CUIT (primeira ocorrência)
    m = re.search(r"CUIT[:\s]*([0-9]{11})", txt, re.IGNORECASE)
    out['cuit'] = m.group(1) if m else None

    # Pedido
    m = re.search(r"PEDIDO\s+DE\s+COMPRA\s*(?:N(?:º|O)?)?[:\s-]*([0-9\-\s]+)", txt, re.IGNORECASE)
    if not m:
        m = re.search(r"\bPEDIDO[:\s-]*([0-9\-\s]+)", txt, re.IGNORECASE)
    out['pedido'] = (m.group(1).strip() if m else None)

    # FECHA e FECHA ENTREGA
    m_fecha = re.search(r"FECHA\s*:\s*([0-3]?\d/[0-1]?\d/\d{2,4})", txt, re.IGNORECASE)
    m_entrega = re.search(r"FECHA\s+ENTREGA\s*:\s*([0-3]?\d/[0-1]?\d/\d{2,4})", txt, re.IGNORECASE)
    out['fecha'] = m_fecha.group(1) if m_fecha else None
    out['fecha_entrega'] = m_entrega.group(1) if m_entrega else None

    # Subtotal / Total (busca as ocorrências mais próximas)
    m_sub = re.search(r"Subtotal\s*[:\s]*([0-9\.,]+)", txt, re.IGNORECASE)
    m_tot = re.search(r"TOTAL[\s\S]{0,40}\$?\s*([0-9\.,]+)", txt, re.IGNORECASE)
    out['subtotal'] = _norm_num(m_sub.group(1)) if m_sub else None
    out['total'] = _norm_num(m_tot.group(1)) if m_tot else None

    # Filas e cantidad total
    m_filas = re.search(r"Filas[:\s]*([0-9]+)", txt, re.IGNORECASE)
    m_cant = re.search(r"Cantidad total[:\s]*([0-9\.,]+)", txt, re.IGNORECASE)
    out['filas'] = int(m_filas.group(1)) if m_filas else None
    out['cantidad_total'] = _norm_num(m_cant.group(1)) if m_cant else None

    # Extrair linhas de items
    items: List[Dict[str, Any]] = []
    for raw_line in txt.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        # tentativa rígida: 7 campos com números nos lugares esperados
        m_line = re.match(
            r"^(\d{3,4})\s+([0-9\.,]+)\s+([0-9\.,]+)\s+(.+?)\s+([0-9\.,]+)\s+([0-9\.,]+)\s+([0-9\.,]+)\s*$",
            line
        )
        if m_line:
            code = m_line.group(1)
            pres = m_line.group(2)
            cant = _norm_num(m_line.group(3))
            desc = m_line.group(4).strip()
            unit = _norm_num(m_line.group(5))
            precio = _norm_num(m_line.group(6))
            monto = _norm_num(m_line.group(7))
            items.append({
                'codigo': code, 'pres': pres, 'cantidad': cant,
                'descripcion': desc, 'unit': unit, 'precio': precio, 'monto': monto
            })
            continue

        # tentativa flexível: começa com código, pega últimos 3 tokens como números
        m_start = re.match(r"^(\d{3,4})\s+(.*)$", line)
        if m_start:
            code = m_start.group(1)
            rest = m_start.group(2).strip()
            parts = rest.rsplit(" ", 4)  # tenta isolar os últimos tokens numéricos
            if len(parts) >= 4:
                # parts[-3], parts[-2], parts[-1] provavelmente unit, precio, monto (ou similar)
                posible_desc = " ".join(parts[:-3]).strip()
                try_unit, try_precio, try_monto = parts[-3], parts[-2], parts[-1]
                unit = _norm_num(try_unit)
                precio = _norm_num(try_precio)
                monto = _norm_num(try_monto)
                # tentar extrair cantidad inicial da parte de descrição, se presente
                cant = None
                m_cant_res = re.match(r"^([0-9\.,]+)\s+(.*)$", posible_desc)
                if m_cant_res:
                    cant = _norm_num(m_cant_res.group(1))
                    posible_desc = m_cant_res.group(2).strip()
                items.append({
                    'codigo': code, 'pres': None, 'cantidad': cant,
                    'descripcion': posible_desc, 'unit': unit, 'precio': precio, 'monto': monto
                })
                continue

        # se chegar aqui, a linha não foi parseada — opcional: logar ou coletar para revisão
        # para fins práticos, ignoramos linhas não parseadas
        # você pode armazená-las em uma lista de erros se quiser debugar depois

    out['items'] = items
    return out
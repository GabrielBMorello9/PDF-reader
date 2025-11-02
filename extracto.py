# extracto.py
from pathlib import Path
import csv

try:
    # use pypdf se disponível; cai para PyPDF2 caso contrário
    from PyPDF2 import PdfReader as _PdfReader
except Exception:
    from PyPDF2 import PdfReader as _PdfReader

def extract_oc_info(pdf_file_path: str, out_dir: str = "ordenes_de_compra_procesadas",
                    save_txt: bool = True, save_csv: bool = True) -> str:
    """
    Lê o PDF e retorna o texto concatenado.
    Opcionalmente salva:
      - <out_dir>/oc_prueba_extraido.txt
      - <out_dir>/oc_prueba_extraido.csv  (colunas: line_number, line_text)
    Retorna a string com todo o texto.
    """
    pdf_path = Path(pdf_file_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {pdf_file_path}")

    # garante diretório de saída
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    # extração
    text_parts = []
    reader = _PdfReader(str(pdf_path))
    num_pages = len(reader.pages)
    for i in range(num_pages):
        page = reader.pages[i]
        page_text = page.extract_text() or ""
        text_parts.append(page_text)

    full_text = "\n".join(text_parts)

    # salvar txt
    if save_txt:
        txt_file = out_path / "oc_prueba_extraido.txt"
        txt_file.write_text(full_text, encoding="utf-8")

    # salvar csv (cada linha do texto numerada)
    if save_csv:
        csv_file = out_path / "oc_prueba_extraido.csv"
        # dividir por linhas e gravar
        lines = full_text.splitlines() or []
        with csv_file.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["line_number", "line_text"])
            for idx, line in enumerate(lines, start=1):
                writer.writerow([idx, line])

    return full_text

if __name__ == "__main__":
    # teste rápido quando executado direto
    src = "ordenes_de_compra/oc_prueba.pdf"
    texto = extract_oc_info(src)
    print(f"Extração concluída. {len(texto)} caracteres. Arquivos salvos na pasta 'ordenes_de_compra_procesadas'.")
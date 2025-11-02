from extracto import extract_oc_info
from parse_oc import parse_oc_text
from utils_save import save_parsed_by_pedido  # ou importe do mesmo arquivo se colou lá

text = extract_oc_info("ordenes_de_compra/oc_prueba.pdf")
parsed = parse_oc_text(text)
saved_path = save_parsed_by_pedido(parsed)
print(f"Arquivo salvo em: {saved_path}")
import csv
import re
from datetime import datetime


# ============================================================
# CONFIGURAÇÕES
# ============================================================

BASE_DIR = "data"

ARQUIVO_PRODUTOS = f"{BASE_DIR}/olist_products_dataset.csv"
ARQUIVO_PEDIDOS = f"{BASE_DIR}/olist_orders_dataset.csv"

ARQUIVO_PRODUTOS_SANITIZADO = f"{BASE_DIR}/olist_products_sanitized.csv"
ARQUIVO_PEDIDOS_SANITIZADO = f"{BASE_DIR}/olist_orders_sanitized.csv"

COLUNAS_DIMENSOES = [
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm",
]


# ============================================================
# LEITURA E ESCRITA DOS CSVs
# ============================================================

def ler_csv(caminho):
    """Lê um CSV usando csv.DictReader e retorna uma lista de dicionários."""
    try:
        with open(caminho, "r", encoding="utf-8-sig", newline="") as arquivo:
            leitor = csv.DictReader(arquivo)

            if leitor.fieldnames is None:
                raise ValueError(f"CSV sem cabeçalho: {caminho}")

            return list(leitor)

    except FileNotFoundError:
        print(f"ERRO: arquivo não encontrado: {caminho}")
        return []
    except (OSError, csv.Error, ValueError) as erro:
        print(f"ERRO ao ler {caminho}: {erro}")
        return []


def salvar_csv(caminho, registros):
    """Salva os registros sanitizados em um novo CSV."""
    if not registros:
        print(f"Nenhum registro para salvar em {caminho}.")
        return False

    try:
        campos = list(registros[0].keys())

        with open(caminho, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.DictWriter(
                arquivo,
                fieldnames=campos,
                extrasaction="ignore",
            )
            escritor.writeheader()
            escritor.writerows(registros)

        return True

    except OSError as erro:
        print(f"ERRO ao salvar {caminho}: {erro}")
        return False


# ============================================================
# PADRONIZAÇÃO DE CATEGORIAS
# ============================================================

def limpar_categoria(categoria):
    """
    Aplica strip e lower e utiliza Regex para remover caracteres
    especiais/pontuações indevidas e normalizar espaços.
    """
    categoria = (categoria or "").strip().lower()

    categoria = re.sub(
        r"[^a-z0-9áéíóúàâêôãõçü\s-]",
        "",
        categoria,
    )

    categoria = re.sub(r"\s+", " ", categoria)

    return categoria.strip()


# ============================================================
# TRATAMENTO DE DIMENSÕES
# ============================================================

def calcular_medias_dimensoes(registros):
    """Calcula manualmente a média de cada dimensão física válida."""
    somas = {coluna: 0.0 for coluna in COLUNAS_DIMENSOES}
    quantidades = {coluna: 0 for coluna in COLUNAS_DIMENSOES}

    for registro in registros:
        for coluna in COLUNAS_DIMENSOES:
            valor = (registro.get(coluna) or "").strip()

            if not valor:
                continue

            try:
                numero = float(valor)
            except ValueError:
                continue

            if numero >= 0:
                somas[coluna] += numero
                quantidades[coluna] += 1

    medias = {}

    for coluna in COLUNAS_DIMENSOES:
        if quantidades[coluna] > 0:
            medias[coluna] = somas[coluna] / quantidades[coluna]
        else:
            medias[coluna] = 0.0

    return medias


def formatar_numero(valor):
    """Formata números sem casas decimais desnecessárias."""
    if valor == int(valor):
        return str(int(valor))
    return f"{valor:.2f}"


def tratar_produtos(registros):
    """
    Sanitiza categorias e dimensões físicas.

    Justificativa técnica:
    para dimensões físicas ausentes ou inválidas, utiliza-se a média
    dos valores válidos da própria coluna. Essa escolha preserva o
    registro no conjunto de dados e evita inserir um valor arbitrário,
    mantendo uma medida central da distribuição observada.
    """
    medias = calcular_medias_dimensoes(registros)
    registros_sanitizados = []
    total_nulos_corrigidos = 0

    for registro in registros:
        produto = registro.copy()

        categoria_original = produto.get("product_category_name") or ""
        categoria = categoria_original.strip()

        if not categoria:
            produto["product_category_name"] = "sem categoria"
            total_nulos_corrigidos += 1
        else:
            categoria_limpa = limpar_categoria(categoria)
            produto["product_category_name"] = categoria_limpa

        for coluna in COLUNAS_DIMENSOES:
            valor = (produto.get(coluna) or "").strip()

            if not valor:
                produto[coluna] = formatar_numero(medias[coluna])
                total_nulos_corrigidos += 1
                continue

            try:
                numero = float(valor)
            except ValueError:
                produto[coluna] = formatar_numero(medias[coluna])
                total_nulos_corrigidos += 1
                continue

            if numero < 0:
                produto[coluna] = formatar_numero(medias[coluna])
                total_nulos_corrigidos += 1
            else:
                produto[coluna] = formatar_numero(numero)

        registros_sanitizados.append(produto)

    return registros_sanitizados, total_nulos_corrigidos, medias


# ============================================================
# DATAS E REGRA DE NEGÓCIO
# ============================================================

def formatar_data(data_original):
    """
    Converte YYYY-MM-DD HH:MM:SS para DD/MM/YYYY usando datetime.
    """
    data_original = (data_original or "").strip()

    if not data_original:
        return ""

    try:
        data = datetime.strptime(data_original, "%Y-%m-%d %H:%M:%S")
        return data.strftime("%d/%m/%Y")
    except ValueError:
        return ""


def validar_pedidos(registros):
    """
    Separa logicamente pedidos com data de entrega vazia e verifica
    se o status é 'canceled'.

    A hipótese é considerada confirmada somente se não existir nenhum
    pedido sem data de entrega com status diferente de 'canceled'.
    """
    pedidos_sanitizados = []

    total_entrega_vazia = 0
    total_cancelados = 0
    vazios_por_cancelamento = 0
    vazios_nao_cancelados = 0

    for pedido_original in registros:
        pedido = pedido_original.copy()

        status = (pedido.get("order_status") or "").strip().lower()
        data_entrega = (
            pedido.get("order_delivered_customer_date") or ""
        ).strip()

        if status == "canceled":
            total_cancelados += 1

        if not data_entrega:
            total_entrega_vazia += 1

            if status == "canceled":
                vazios_por_cancelamento += 1
            else:
                vazios_nao_cancelados += 1

        pedido["order_approved_at"] = formatar_data(
            pedido.get("order_approved_at", "")
        )

        pedidos_sanitizados.append(pedido)

    return (
        pedidos_sanitizados,
        total_entrega_vazia,
        total_cancelados,
        vazios_por_cancelamento,
        vazios_nao_cancelados,
    )


# ============================================================
# RELATÓRIO FINAL
# ============================================================

def exibir_relatorio(
    total_produtos,
    total_pedidos,
    total_nulos_corrigidos,
    total_entrega_vazia,
    total_cancelados,
    vazios_por_cancelamento,
    vazios_nao_cancelados,
):
    """Exibe o sumário estatístico manual solicitado no enunciado."""
    print("\n" + "=" * 64)
    print("RELATÓRIO FINAL - PIPELINE DE SANITIZAÇÃO OLIST")
    print("=" * 64)

    print(f"Total de linhas de produtos processadas: {total_produtos}")
    print(f"Total de linhas de pedidos processadas: {total_pedidos}")
    print(f"Total de registros nulos/inválidos corrigidos: {total_nulos_corrigidos}")
    print(f"Total de pedidos cancelados identificados: {total_cancelados}")
    print(f"Total de pedidos com data de entrega vazia: {total_entrega_vazia}")

    print("\nVALIDAÇÃO DA REGRA DE NEGÓCIO")
    print("-" * 64)
    print(
        "Data de entrega vazia + status 'canceled': "
        f"{vazios_por_cancelamento}"
    )
    print(
        "Data de entrega vazia + status diferente de 'canceled': "
        f"{vazios_nao_cancelados}"
    )

    if total_entrega_vazia == 0:
        print("Conclusão: não há registros com data de entrega vazia.")
    elif vazios_nao_cancelados == 0:
        print(
            "Conclusão: hipótese confirmada. Todos os pedidos sem "
            "data de entrega possuem status 'canceled'."
        )
    else:
        print(
            "Conclusão: hipótese NÃO confirmada integralmente. "
            "Existem pedidos sem data de entrega com status diferente "
            "de 'canceled'."
        )

    print("\nSTATUS DA SANITIZAÇÃO")
    print("-" * 64)
    print(
        "Os arquivos sanitizados foram gerados após o tratamento "
        "das categorias, dimensões e datas."
    )
    print("=" * 64)


# ============================================================
# EXECUÇÃO PRINCIPAL
# ============================================================

def main():
    """Executa todo o pipeline de sanitização."""
    print("=" * 64)
    print("INICIANDO PIPELINE DE SANITIZAÇÃO")
    print("=" * 64)

    print("\n[1/4] Leitura dos produtos...")
    produtos = ler_csv(ARQUIVO_PRODUTOS)
    print(f"Produtos encontrados: {len(produtos)}")

    print("\n[2/4] Leitura dos pedidos...")
    pedidos = ler_csv(ARQUIVO_PEDIDOS)
    print(f"Pedidos encontrados: {len(pedidos)}")

    if not produtos or not pedidos:
        print(
            "\nProcessamento interrompido: "
            "arquivo de entrada ausente ou vazio."
        )
        return 1

    print("\n[3/4] Tratamento dos produtos...")
    (
        produtos_sanitizados,
        total_nulos_corrigidos,
        medias,
    ) = tratar_produtos(produtos)

    print("[4/4] Validação dos pedidos e tratamento das datas...")
    (
        pedidos_sanitizados,
        total_entrega_vazia,
        total_cancelados,
        vazios_por_cancelamento,
        vazios_nao_cancelados,
    ) = validar_pedidos(pedidos)

    if not salvar_csv(
        ARQUIVO_PRODUTOS_SANITIZADO,
        produtos_sanitizados,
    ):
        return 1

    if not salvar_csv(
        ARQUIVO_PEDIDOS_SANITIZADO,
        pedidos_sanitizados,
    ):
        return 1

    exibir_relatorio(
        total_produtos=len(produtos_sanitizados),
        total_pedidos=len(pedidos_sanitizados),
        total_nulos_corrigidos=total_nulos_corrigidos,
        total_entrega_vazia=total_entrega_vazia,
        total_cancelados=total_cancelados,
        vazios_por_cancelamento=vazios_por_cancelamento,
        vazios_nao_cancelados=vazios_nao_cancelados,
    )

    print("\nMédias utilizadas para preencher dimensões ausentes/inválidas:")
    for coluna in COLUNAS_DIMENSOES:
        print(f"- {coluna}: {medias[coluna]:.2f}")

    print("\nArquivos gerados:")
    print(f"- {ARQUIVO_PRODUTOS_SANITIZADO}")
    print(f"- {ARQUIVO_PEDIDOS_SANITIZADO}")

    print("\nProcessamento concluído com sucesso!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

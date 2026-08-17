# Mini-Projeto Avaliativo — Pipeline de Sanitização Olist

## 1. Descrição do projeto

Este projeto implementa um pipeline de sanitização dos arquivos `olist_products_dataset.csv` e `olist_orders_dataset.csv`, utilizando somente bibliotecas nativas do Python: `csv`, `re` e `datetime`.

O objetivo é tratar dados ausentes e inconsistentes, padronizar categorias de produtos, tratar dimensões físicas, validar uma regra de negócio relacionada aos pedidos cancelados, formatar datas e apresentar um relatório estatístico manual ao final do processamento.

## 2. Estrutura do projeto

```text
mini-projeto-olist/
├── data/
│   ├── olist_products_dataset.csv
│   ├── olist_orders_dataset.csv
│   ├── olist_products_sanitized.csv
│   └── olist_orders_sanitized.csv
├── main.py
├── README.md
└── .gitignore
```

Os dois arquivos `*_sanitized.csv` são resultados gerados pelo `main.py`.

## 3. Requisitos

- Python 3.x
- Não é necessário instalar Pandas ou outras bibliotecas externas.

## 4. Como executar

1. Clone ou baixe este repositório.
2. Mantenha os CSVs de entrada dentro da pasta `data/`.
3. Abra o terminal na pasta raiz do projeto.
4. Execute:

```bash
python main.py
```

No Linux/macOS, caso necessário:

```bash
python3 main.py
```

Ao final, o programa exibirá o relatório no terminal e criará:

```text
data/olist_products_sanitized.csv
data/olist_orders_sanitized.csv
```

## 5. Tratamentos implementados

### 5.1 Leitura dos CSVs

Os arquivos são lidos com `csv.DictReader`, `open()` e gerenciadores de contexto `with`.

Os registros são armazenados em listas de dicionários, permitindo a manipulação dos campos por nome.

### 5.2 Categorias de produtos

A coluna `product_category_name` recebe o valor `sem categoria` quando está vazia.

As categorias preenchidas passam por:

- `.strip()` para remover espaços excedentes;
- `.lower()` para padronização em letras minúsculas;
- Regex (`re.sub`) para remover caracteres especiais/pontuações indevidas;
- normalização de múltiplos espaços.

### 5.3 Dimensões físicas

São tratadas as colunas:

- `product_weight_g`
- `product_length_cm`
- `product_height_cm`
- `product_width_cm`

Quando uma dimensão está vazia, inválida ou negativa, ela é preenchida pela média dos valores válidos da própria coluna.

**Justificativa técnica:** a média foi escolhida porque preserva o registro em vez de descartá-lo e fornece um valor numérico baseado na própria distribuição observada, evitando a inserção de um valor arbitrário. A escolha também é simples de implementar com Python nativo e adequada ao objetivo de sanitização desta atividade.

### 5.4 Regra de negócio

O programa verifica se os pedidos com `order_delivered_customer_date` vazia possuem obrigatoriamente `order_status == "canceled"`.

A validação separa os casos em:

- data de entrega vazia + `canceled`;
- data de entrega vazia + status diferente de `canceled`.

Assim, a hipótese não é assumida previamente: ela é comprovada ou refutada pelos dados.

### 5.5 Datas

A coluna `order_approved_at` é convertida com o módulo `datetime` de:

```text
YYYY-MM-DD HH:MM:SS
```

para:

```text
DD/MM/YYYY
```

### 5.6 Relatório

Ao final, o programa apresenta manualmente:

- total de linhas de produtos processadas;
- total de linhas de pedidos processadas;
- total de registros nulos/inválidos corrigidos;
- total de pedidos cancelados;
- total de pedidos com data de entrega vazia;
- comparação entre data vazia e status `canceled`;
- conclusão da hipótese de negócio.

## 6. Resultado da execução com a base fornecida

A execução da versão atual com os arquivos de dados fornecidos apresentou:

- Produtos processados: **32.951**
- Pedidos processados: **99.441**
- Pedidos cancelados identificados: **625**
- Pedidos com data de entrega vazia: **2.965**
- Pedidos sem data de entrega e `canceled`: **619**
- Pedidos sem data de entrega e com outro status: **2.346**

### Conclusão da hipótese

A hipótese de que todo pedido sem data de entrega obrigatoriamente possui status `canceled` **não foi confirmada integralmente**.

Isso ocorre porque existem **2.346 pedidos** sem data de entrega cujo status é diferente de `canceled`.

Os números acima são resultado da execução com a base fornecida e não devem ser tratados como valores fixos para outras bases.

## 7. Reflexão teórica sobre Machine Learning e qualidade dos dados

A qualidade dos dados na etapa de preparação é fundamental para modelos de Machine Learning. Valores ausentes, categorias inconsistentes, datas mal formatadas e valores inválidos podem introduzir padrões artificiais ou distorcer as características utilizadas pelo modelo. Uma base sanitizada reduz ruídos e inconsistências antes da etapa de treinamento, tornando os dados mais adequados para análises e previsões.

Uma limpeza inadequada também pode favorecer vieses e prejudicar a generalização do modelo. Em consequência, o modelo pode aprender características que não representam corretamente o problema real, contribuindo para resultados pouco confiáveis e para problemas como overfitting. Por isso, a aplicação de regras de tratamento claras e reproduzíveis, como as utilizadas neste projeto, é uma etapa importante antes da construção de futuros modelos de Inteligência Artificial.

## 8. Tecnologias utilizadas

- Python 3
- `csv`
- `re`
- `datetime`

Não foi utilizado Pandas.


# Automação Playwright

Fluxo atendendo ao pedido:
- Abre `https://jvpremiacoes.com.br/compra/681e95e057742aebcc9f4858`.
- Remove as linhas de Telefone, Data/horário e CPF.
- Lê cada linha de `Devolução MED.csv` (coluna A = nome, coluna B = valor). Calcula quantidade = valor * 0,02.
- Substitui Comprador, Quantidade e Total, faz o scroll do container `.infinite-scroll-component__outerdiv` (resetando para o topo quando já está no fim) e salva prints em `screenshots/{indice}_{nome}.png`.

## Requisitos
- Python 3.10+
- Dependências: `pip install -r requirements.txt`
- Playwright: `python -m playwright install chromium`
- Adicione o arquivo `Devolução MED.csv` na raiz do repositório (UTF-8). Delimitador pode ser `;` ou `,`. O script ignora a primeira linha se ela for cabeçalho.

## Uso
```bash
python automation.py
```

Por padrão o navegador abre em modo não headless. Ajuste em `automation.py` se quiser rodar em segundo plano.

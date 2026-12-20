# Golpe no Pix: quanto volta para a vítima

![tests](https://github.com/tavarestn/pix-fraud-recovery-monitor/actions/workflows/ci.yml/badge.svg)
![refresh](https://github.com/tavarestn/pix-fraud-recovery-monitor/actions/workflows/monthly.yml/badge.svg)
![dados](https://img.shields.io/badge/dados-Banco%20Central%20do%20Brasil-009c3b)

**Um monitor com os dados oficiais do Banco Central sobre golpes no Pix: quanto as vítimas contestam,
quanto o MED (Mecanismo Especial de Devolução) devolve, para onde vai o resto e o que muda com o MED 2.0.
Atualiza sozinho todo mês.**

> *English summary: a self-updating monitor of Brazil's Central Bank open data on Pix fraud claims and
> refunds through the MED mechanism. In Jan–Oct 2026, R$6.5 bn in fraud claims were accepted and 13.2% was
> returned; most of the rest was already gone from the receiving account.*

## O que os dados mostram

![Taxa de devolução](docs/figures/01_taxa_devolucao.png)

- **De janeiro a outubro de 2026**, os bancos aceitaram **R$ 6,5 bilhões** em contestações de golpe no
  Pix. Voltaram para as vítimas **R$ 855 milhões, ou 13,2%**. Ficaram sem devolução **R$ 5,6 bilhões**.
- No mesmo período de 2025, a devolução foi de **9,2%**. Comparando os mesmos meses (fevereiro a outubro),
  a taxa passou de **8,9% antes** para **12,9% depois** do MED 2.0 se tornar obrigatório, em 2 de
  fevereiro de 2026. A subida coincide com a mudança, mas outros fatores também podem ter influenciado.

![Destino do dinheiro](docs/figures/02_destino_do_dinheiro.png)

- **Mais da metade do que não volta (54% em 2026) não volta porque a conta que recebeu o Pix já estava
  sem saldo.** O dinheiro foi passado adiante antes do bloqueio. É o retrato das contas laranja.
- O valor contestado e aceito triplicou de 2022 para 2026 (R$ 2,0 bi para R$ 6,5 bi, de janeiro a outubro).

![Simulação](docs/figures/03_simulacao_med.png)

O MED original só alcançava a **primeira conta** que recebeu o dinheiro. O MED 2.0 segue o dinheiro por
várias contas. A simulação mostra por que isso importa e por que **cada hora conta**: com o dinheiro
pulando de conta em conta, quanto mais cedo a vítima avisa, mais dá para bloquear.

> A simulação é **ilustrativa**: contas e tempos são inventados. Os parâmetros foram escolhidos para o
> MED 1.0 devolver perto dos 9% vistos em 2025. Ela mostra a forma da curva, não prevê valores reais.

![Brasil e Reino Unido](docs/figures/04_brasil_reino_unido.png)

No Reino Unido, desde outubro de 2024 o banco é obrigado a reembolsar a vítima de golpe por
transferência, e o regulador informa 92% do valor reembolsado no 2º trimestre de 2026. No Brasil, só volta
o que ainda é encontrado na conta de destino. **São mecanismos diferentes**, e a comparação mostra a
consequência de cada escolha, não qual banco é melhor.

## Como funciona

| Arquivo | O que faz |
|---|---|
| [`src/pixwatch/fetch.py`](src/pixwatch/fetch.py) | Baixa mês a mês a série `EstatisticasFraudesPix` da API de dados abertos do Pix |
| [`src/pixwatch/analysis.py`](src/pixwatch/analysis.py) | Calcula devolução, comparação no acumulado do ano, antes e depois do MED 2.0 e o destino de cada real |
| [`src/pixwatch/simulate.py`](src/pixwatch/simulate.py) | Simula contas laranja em cadeia para comparar MED 1.0 e MED 2.0 |
| [`.github/workflows/monthly.yml`](.github/workflows/monthly.yml) | Todo dia 8, baixa os meses novos, refaz os gráficos, roda os testes e publica |
| [`data/fraudes_pix.csv`](data/fraudes_pix.csv) | A série completa, jan/2022 a out/2026 |

**Checagem dos dados:** em todos os meses, o valor aceito é exatamente igual a devolvido + não devolvido
(saldo insuficiente, conta encerrada, outros motivos) + resíduo, e a taxa calculada aqui bate com o
percentual publicado pelo Banco Central. As duas coisas são testes automáticos.

## Rodar

```bash
git clone https://github.com/tavarestn/pix-fraud-recovery-monitor.git
cd pix-fraud-recovery-monitor
pip install -r requirements.txt
python scripts/build.py --fetch    # baixa meses novos do BCB e refaz tudo
pytest -q
```

## Limites

- "Contestação aceita" é o que o banco da vítima reconheceu como golpe; golpes não contestados ficam de fora.
- Valores nominais, sem correção pela inflação.
- O Banco Central pode revisar meses recentes; por isso o monitor baixa de novo os três últimos meses.
- A comparação com o Reino Unido usa períodos e mecanismos diferentes.

## Fontes

- Banco Central do Brasil, [dados abertos do Pix](https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/odata), licença ODbL.
- MED 2.0 obrigatório desde 2/2/2026: [InfoMoney](https://www.infomoney.com.br/minhas-financas/med-2-0-passa-a-ser-obrigatorio-em-todas-as-plataformas-que-oferecem-pix/).
- Reino Unido: [Payment Systems Regulator, painel de reembolso de golpes APP](https://www.psr.org.uk/information-for-consumers/app-scams-reimbursement-dashboard/), atualizado em 11/12/2026.

---
Feito por **Antonio Tavares**: KYC, crimes financeiros, dados e automação com IA.

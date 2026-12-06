# MCEQ
## Proveniência dos Dados
- **Base:** SENG302 Paired Worklogs (2023–2025)
- **Repositório / DOI:** https://doi.org/10.5281/zenodo.20695451
- **Licença:** Creative Commons (aberta)

## Estrutura do Repositório
- `projeto_mceq_pair_programming/analise_mceq.py`: Script completo de limpeza, estatística descritiva, testes de hipótese (Kruskal-Wallis, Mann-Whitney U com correção de Holm-Bonferroni e IC 95% via bootstrap) e geração do boxplot.
- `projeto_mceq_pair_programming/2023 Paired Worklogs.csv`, `2024 Paired Worklogs.csv`, `2025 Paired Worklogs.csv`: Dados brutos originais do Zenodo.
- `projeto_mceq_pair_programming/dados_limpos_worklogs.csv`: Base limpa e agregada por desenvolvedor/coorte.
- `projeto_mceq_pair_programming/figura1_boxplot_worklogs.png`: Figura 1 gerada pelo script.
- `projeto_mceq_pair_programming/requirements.txt`: Dependências Python necessárias.

## Como Reexecutar o Código

1. Clone o repositório e entre na pasta dos arquivos:
   ```bash
   git clone https://github.com/flaviodario0/mceq.git
   cd mceq/projeto_mceq_pair_programming
   ```

2. Instale as dependências necessárias:
   ```bash
   pip install -r requirements.txt
   ```

3. Execute o script de análise:
   ```bash
   python analise_mceq.py
   ```
   *(No Windows, caso `python` não seja reconhecido, utilize `py analise_mceq.py`.)*

### Saídas Geradas
Ao rodar o comando, o terminal exibirá a estatística descritiva das três coortes, os testes de pressupostos (Shapiro-Wilk e Levene), o teste omnibus de Kruskal-Wallis, as comparações pós-hoc com correção de Holm-Bonferroni e a análise exploratória de Spearman, além de salvar/atualizar os arquivos `dados_limpos_worklogs.csv` e `figura1_boxplot_worklogs.png`.

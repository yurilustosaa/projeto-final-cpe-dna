# Código de Barras de DNA e Biodiversidade por Bioma

**Autor:** Yuri Lustosa de Freitas
**Disciplina:** CPE – UnB, 2º semestre de 2026

## 1. Descrição do projeto

Projeto de DNA barcoding aplicado à biodiversidade dos biomas brasileiros. O programa busca sequências de DNA de espécies na base do NCBI, valida e analisa essas sequências (contagem de bases, GC, k-mers e similaridade por cosseno) e mostra os resultados em páginas web feitas com Flask.

- **Recebe:** a planilha `especies.xlsx` (espécies e biomas), sequências de DNA digitadas pelo usuário e nomes científicos de espécies.
- **Processa:** baixa as sequências pela API do NCBI, valida, conta bases, calcula GC e compara espécies.
- **Apresenta:** páginas HTML com diversidade por bioma, página de cada espécie, comparação entre espécies e busca de qualquer espécie do NCBI. Também gera um gráfico e um relatório.

Principais páginas: `/` (início), `/laboratorio`, `/biodiversidade`, `/bioma/<nome>`, `/especie/<nome>`, `/comparar` e `/descoberta`.

## 2. Requisitos

- Python 3.14 (testado no Windows)
- Git
- Conexão com a internet (o programa consulta a API do NCBI, que não exige chave)
- Bibliotecas externas: Flask, openpyxl e matplotlib (versões em `requirements.txt`)
- Arquivo principal: `projeto_final/projeto_dna.py`
- Pastas importantes: `projeto_final/` (código e `especies.xlsx`) e `projeto_final/templates/` (páginas HTML)

## 3. Clonagem
@'
# Código de Barras de DNA e Biodiversidade por Bioma

**Autor:** Yuri Lustosa de Freitas
**Disciplina:** CPE – UnB, 2º semestre de 2026

## 1. Descrição do projeto

Projeto de DNA barcoding aplicado à biodiversidade dos biomas brasileiros. O programa busca sequências de DNA de espécies na base do NCBI, valida e analisa essas sequências (contagem de bases, GC, k-mers e similaridade por cosseno) e mostra os resultados em páginas web feitas com Flask.

- **Recebe:** a planilha `especies.xlsx` (espécies e biomas), sequências de DNA digitadas pelo usuário e nomes científicos de espécies.
- **Processa:** baixa as sequências pela API do NCBI, valida, conta bases, calcula GC e compara espécies.
- **Apresenta:** páginas HTML com diversidade por bioma, página de cada espécie, comparação entre espécies e busca de qualquer espécie do NCBI. Também gera um gráfico e um relatório.

Principais páginas: `/` (início), `/laboratorio`, `/biodiversidade`, `/bioma/<nome>`, `/especie/<nome>`, `/comparar` e `/descoberta`.

## 2. Requisitos

- Python 3.14 (testado no Windows)
- Git
- Conexão com a internet (o programa consulta a API do NCBI, que não exige chave)
- Bibliotecas externas: Flask, openpyxl e matplotlib (versões em `requirements.txt`)
- Arquivo principal: `projeto_final/projeto_dna.py`
- Pastas importantes: `projeto_final/` (código e `especies.xlsx`) e `projeto_final/templates/` (páginas HTML)

## 3. Clonagem

git clone https://github.com/yurilustosaa/projeto-final-cpe-dna.git
cd projeto-final-cpe-dna


## 4. Instalação

Windows (PowerShell):

py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
@'
# Código de Barras de DNA e Biodiversidade por Bioma

**Autor:** Yuri Lustosa de Freitas
**Disciplina:** CPE – UnB, 2º semestre de 2026

## 1. Descrição do projeto

Projeto de DNA barcoding aplicado à biodiversidade dos biomas brasileiros. O programa busca sequências de DNA de espécies na base do NCBI, valida e analisa essas sequências (contagem de bases, GC, k-mers e similaridade por cosseno) e mostra os resultados em páginas web feitas com Flask.

- **Recebe:** a planilha `especies.xlsx` (espécies e biomas), sequências de DNA digitadas pelo usuário e nomes científicos de espécies.
- **Processa:** baixa as sequências pela API do NCBI, valida, conta bases, calcula GC e compara espécies.
- **Apresenta:** páginas HTML com diversidade por bioma, página de cada espécie, comparação entre espécies e busca de qualquer espécie do NCBI. Também gera um gráfico e um relatório.

Principais páginas: `/` (início), `/laboratorio`, `/biodiversidade`, `/bioma/<nome>`, `/especie/<nome>`, `/comparar` e `/descoberta`.

## 2. Requisitos

- Python 3.14 (testado no Windows)
- Git
- Conexão com a internet (o programa consulta a API do NCBI, que não exige chave)
- Bibliotecas externas: Flask, openpyxl e matplotlib (versões em `requirements.txt`)
- Arquivo principal: `projeto_final/projeto_dna.py`
- Pastas importantes: `projeto_final/` (código e `especies.xlsx`) e `projeto_final/templates/` (páginas HTML)

## 3. Clonagem

git clone https://github.com/yurilustosaa/projeto-final-cpe-dna.git
cd projeto-final-cpe-dna


## 4. Instalação

Windows (PowerShell):

py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt


Windows (Prompt de Comando): use `.venv\Scripts\activate.bat` no lugar do segundo comando.

macOS ou Linux:

python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt


## 5. Execução e uso

Versão web (Flask):

python projeto_final/projeto_dna.py


Depois abra no navegador: http://127.0.0.1:9002/

Versão em menu no terminal:

python projeto_final/projeto_dna.py terminal


Exemplo de uso: abra a rota `/biodiversidade` para ver a diversidade por bioma e clique em uma espécie para ver os detalhes dela.

## 6. Arquivos e configurações

- `projeto_final/especies.xlsx`: planilha com as espécies, os biomas e os códigos do NCBI. Já está no repositório, e o programa a encontra sozinho, a partir da pasta do próprio arquivo.
- Não há variáveis de ambiente nem chaves de API para configurar.

## 7. Teste de verificação

Testado em Windows, com Python 3.14.4, clonando o repositório em uma pasta nova, criando um ambiente virtual e instalando o requirements.txt. Exemplo de uso: ao abrir http://127.0.0.1:9002/biodiversidade, a página mostra a diversidade por bioma.


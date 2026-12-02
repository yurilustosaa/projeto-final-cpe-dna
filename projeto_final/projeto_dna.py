# ================================================================================================================
# Universidade de Brasília - 04/11
# Disciplina: Computação para Engenharia (CPE) - Turma A
# Tema: Meu projeto final de conclusão da disciplina no semestre
# DNAtlas Brasil: identificação de espécies e análise da biodiversidade dos biomas brasileiros com DNA barcoding
# Matrícula: 262008613
# Prof: Cláudia J. Barenco Abbas - 2º Semestre 2026
# ================================================================================================================
# ---------- BIBLIOTECAS ----------
import random
import matplotlib.pyplot as plt # biblioteca que desenha graficos e gera png deles
from datetime import datetime
import sys
import os
from openpyxl import load_workbook
import json
import urllib.request
import urllib.parse
from flask import Flask, request, render_template, url_for, flash, redirect, send_file
import time

# ---------- CONSTANTES ----------
k_padrao = 4
limiar_padrao = 0.5

def validar_sequencia(sequencia): # A função recebe o texto do DNA
    if len(sequencia) == 0:
        return False # Se estiver vazio responde que é não é valido
    for letra in sequencia: # Percorre letra por letra
        if letra not in "ATCG": 
            return False
    return True

# ---------- FUNÇÕES DO DNA ----------
def contar_bases(sequencia): # Recebe um DNA já validado e devolve quantas vezes cada letra aparece
    contagem = {}
    for letra in sequencia:
        if letra in contagem:
            contagem[letra] = contagem[letra] + 1 
        else:
            contagem[letra] = 1
    return contagem

# Corta o DNA em pedaços de k letras e conta cada um: é a 'assinatura' da sequência
def contar_kmers(sequencia, k):
    contagem = {}
    for i in range(len(sequencia) - k + 1): #Isso permite que o programa percorra todas as posições possíveis para obter fragmentos de tamanho 4, sem ultrapassar o fim da sequência.
        pedaco = sequencia[i: i + k]
        if pedaco in contagem:
            contagem[pedaco] = contagem[pedaco] + 1
        else:
            contagem[pedaco] = 1
    return contagem

# ---------- COMPARAÇÃO (cosseno) ----------
#Produto escalar (semelhança de cosseno)
def produto_escalar(a, b):
    total = 0
    for pedaco in a:
        if pedaco in b:
            total = total + (a[pedaco]) * (b[pedaco])
    return total


#Norma
def norma(a):
    soma = 0
    for pedaco in a:
        soma = soma + (a[pedaco] ** 2)
    return (soma ** 0.5)


# Resultado entre 0 (nada em comum) e 1 (idênticas)
def similaridade_cosseno(a, b):
    return produto_escalar(a, b) / (norma(a) * norma(b))

# Guarda sempre a espécie com a maior semelhança encontrada até agora
def identificar(novo, base):
    melhor_nome = ""
    melhor_valor = -1
    for nome in base:
        valor = similaridade_cosseno(novo, base[nome])
        if valor > melhor_valor:
            melhor_valor = valor
            melhor_nome = nome
    return melhor_nome, melhor_valor


# Se a melhor semelhança ficar abaixo do limiar, responde 'desconhecida'
def classificar(novo, base, limiar):
    nome, valor = identificar(novo, base)
    if valor < limiar:
        return "desconhecida"
    return nome


# ---------- ANÁLISE POR BIOMA ----------
# Riqueza = quantas espécies cada bioma tem
def riqueza_por_bioma(biomas):
    riqueza = {}
    for especie in biomas:
        bioma = biomas[especie]
        if bioma in riqueza:
            riqueza[bioma] = riqueza[bioma] + 1
        else:
            riqueza[bioma] = 1
    return riqueza


# Diversidade genética do bioma
# Média das semelhanças entre todos os pares (diversidade = 1 - média)
def especies_por_bioma(biomas):
    grupos = {}
    for especie in biomas:
        bioma = biomas[especie]
        if bioma in grupos:
            grupos[bioma].append(especie)
        else:
            grupos[bioma] = [especie]
    return grupos



# Diversidade genética do bioma
def diversidade_do_bioma(lista_especies, base):
    soma = 0
    pares = 0
    for i in range(len(lista_especies)):
        for j in range(i + 1, len(lista_especies)):
            a = base[lista_especies[i]]
            b = base[lista_especies[j]]
            soma = soma + similaridade_cosseno(a, b)
            pares = pares + 1
    if pares == 0:
        return 0
    return 1 - soma / pares


# Juntar tudo na analise por bioma (opção 2)
def analisar_biomas(biomas, base):
    riqueza = riqueza_por_bioma(biomas)
    grupos = especies_por_bioma(biomas)
    for bioma in grupos:
        d = diversidade_do_bioma(grupos[bioma], base)
        print(bioma, "| espécies:", riqueza[bioma], "| diversidade:", round(d, 2))


# Calibrar o limiar: mostra quão parecidas são espécies DIFERENTES da base
def calibrar_limiar(base):
    nomes = []
    for nome in base:
        nomes.append(nome)
    menor = 1
    maior = 0
    soma = 0
    pares = 0
    par_maior = ""
    for i in range(len(nomes)):
        for j in range(i + 1, len(nomes)):
            valor = similaridade_cosseno(base[nomes[i]], base[nomes[j]])
            soma = soma + valor
            pares = pares + 1
            if valor < menor:
                menor = valor
            if valor > maior:
                maior = valor
                par_maior = nomes[i] + " x " + nomes[j]
    if pares == 0:
        print("É preciso ter pelo menos 2 espécies na base")
        return
    print("Semelhança entre espécies DIFERENTES (", pares, "pares ):")
    print("  menor:", round(menor, 3))
    print("  média:", round(soma / pares, 3))
    print("  maior:", round(maior, 3), "(", par_maior, ")")
    print("Limiar atual:", limiar_padrao)
    print("Para ver a semelhança de uma MESMA espécie, use a opção 4 com uma espécie que já está na base.")

# ---------- INTERNET (NCBI) ----------
# Essas funções fazem pedidos ao NCBI
def baixar_fasta(codigo):
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nucleotide&id=" + codigo + "&rettype=fasta&retmode=text"
    resposta = urllib.request.urlopen(url)
    texto = resposta.read().decode("utf-8")
    return texto

# Remove a linha '>' do cabeçalho e junta o restante
def limpar_fasta(texto):
    sequencia = ""
    for linha in texto.split("\n"):
        if not linha.startswith(">"):
            sequencia = sequencia + linha.strip()
    return sequencia.upper()

# Baixa e guarda a assinatura de cada espécie da tabela
def montar_base(codigos, k):
    base = {}
    for especie in codigos:
        try:
            texto = baixar_fasta(codigos[especie])
            dna = limpar_fasta(texto)
            if validar_sequencia(dna):
                base[especie] = contar_kmers(dna, k)
            else:
                print("Sequência inválida para", especie)
        except Exception as erro:
            print("Falha ao baixar", especie, "- código:", codigos[especie], "- erro:", erro)
        time.sleep(0.5)
    return base


# Procura o código de COI de uma espécie pelo nome
def buscar_codigo(nome):
    termo = nome + "[Organism] AND (COI[Gene] OR COX1[Gene]) AND 500:800[SLEN]"
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=nucleotide&retmax=1&retmode=json&term=" + urllib.parse.quote(termo)
    resposta = urllib.request.urlopen(url)
    dados = json.loads(resposta.read().decode("utf-8"))
    lista = dados["esearchresult"]["idlist"]
    if len(lista) == 0:
        return None
    return lista[0]



def pesquisar_especie(nome, base, k, limiar):
    codigo = buscar_codigo(nome)
    if codigo is None:
        return "Nenhuma sequência de COI encontrada no NCBI para essa espécie"
    dna = limpar_fasta(baixar_fasta(codigo))
    if not validar_sequencia(dna):
        return "A sequência encontrada tem letras inválidas"
    novo = contar_kmers(dna, k)
    nome_parecido, valor = identificar(novo, base)
    if valor < limiar:
        return "Sem espécie parecida na base (semelhança " + str(round(valor, 2)) + ")"
    return "Mais parecida: " + nome_parecido + " (semelhança " + str(round(valor, 2)) + ")"

    
# ---------- PLANILHA E BASE ----------
# Os dados das espécies (código e bioma) vêm da planilha, não do código
def ler_especies(arquivo):
    codigos = {}
    biomas = {}
    planilha = load_workbook(arquivo)["Especies"]
    for linha in planilha.iter_rows(min_row=2, values_only=True):
        especie = linha[0]
        bioma = linha[2]
        codigo = linha[4]
        if especie is not None and codigo is not None and bioma is not None:
            codigos[especie] = str(codigo).strip()
            biomas[especie] = str(bioma).strip()
            
    return codigos, biomas


# ---------- SAÍDAS (relatório e gráfico) ----------
def gerar_relatorio(biomas, base):
    linhas = []
    linhas.append("RELATÓRIO - DNAtlas Brasil")
    linhas.append("Gerado em: " + datetime.now().strftime("%d/%m/%Y %H:%M"))
    linhas.append("Espécies na base: " + str(len(base)))
    linhas.append("Parâmetros: k = " + str(k_padrao) + " | limiar = " + str(limiar_padrao))
    linhas.append("")
    riqueza = riqueza_por_bioma(biomas)
    grupos = especies_por_bioma(biomas)
    for bioma in grupos:
        d = diversidade_do_bioma(grupos[bioma], base)
        linhas.append("== " + bioma + " ==")
        linhas.append("Espécies: " + str(riqueza[bioma]))
        linhas.append("Diversidade genética: " + str(round(d, 2)))
        for especie in grupos[bioma]:
            linhas.append("  - " + especie)
        linhas.append("")
    linhas.append("Observação: a semelhança usa composição de pedaços de 4 letras e pode ser")
    linhas.append("alta até entre espécies diferentes. Os resultados são didáticos, não científicos.")
    return "\n".join(linhas)

def gerar_grafico_diversidade(biomas, base):
      
    # 1. Calcula a diversidade genética de cada bioma (a mesma conta da opção 2)
    grupos = especies_por_bioma(biomas)
    nomes = list(grupos.keys())
    valores = []
    for bioma in nomes:
        d = diversidade_do_bioma(grupos[bioma], base)
        valores.append(round(d, 2))

    # 2. Desenha uma barra por bioma, com a altura igual à diversidade
    plt.bar(nomes, valores, color="#1D9E75")

    # 3. Escreve o valor em cima de cada barra
    for posicao, valor in enumerate(valores):
        plt.text(posicao, valor, str(valor), ha="center", va="bottom")

    # 4. Título e nome do eixo vertical
    plt.title("Diversidade genética por bioma")
    plt.ylabel("Diversidade (0 a 1)")
    plt.xticks(rotation=15)

    # 5. Salva a imagem e fecha o desenho
    pasta = os.path.dirname(os.path.abspath(__file__))
    caminho = os.path.join(pasta, "grafico_diversidade.png")
    plt.savefig(caminho)
    plt.close()
    return caminho

# Porcentagem de G e C no DNA
def gc_percentual(sequencia): # O GC% mostra a proporção de G e C no DNA. Ele é um indicador comum em genética e serve para comparar sequências de forma simples.
    if len(sequencia) == 0:
        return 0
    gc = 0
    for letra in sequencia:
        if letra == "G" or letra == "C":
            gc = gc + 1
    return round(100 * gc / len(sequencia), 1)

# Lista as espécies mais parecidas, da maior para a menor semelhança
def ranking_especies(novo, base, topo=5):
    resultados = []
    for nome in base:
        valor = similaridade_cosseno(novo, base[nome])
        resultados.append((nome, valor))
    resultados.sort(key=lambda item: item[1], reverse=True)
    return resultados[:topo]

REGIAO_DO_BIOMA = {
    "Amazônia": "Norte",
    "Caatinga": "Nordeste",
    "Cerrado": "Centro-Oeste",
    "Pantanal": "Centro-Oeste",
    "Mata Atlântica": "Sudeste e Nordeste",
    "Pampa": "Sul",
}


# Menu com as opções (esta função continua igual)
def menu():
    print("=== DNAtlas Brasil ===")
    print("1 - Identificar espécie")
    print("2 - Analisar os biomas")
    print("3 - Gerar relatório e gráfico")
    print("4 - Pesquisar espécie no NCBI ")
    print("5 - Calibrar limiar")
    print("0 - Sair")

# ---------- MENU DO TERMINAL ----------
# Carrega os dados e repete o menu até a opção 0
def main():
    pasta = os.path.dirname(os.path.abspath(__file__))
    codigos, biomas = ler_especies(os.path.join(pasta, "especies.xlsx"))
    base = montar_base(codigos, k_padrao)
    print("Espécies carregadas:", len(base))

    # Mantém em 'biomas' só as espécies que foram baixadas com sucesso
    biomas_ok = {}
    for especie in base:
        biomas_ok[especie] = biomas[especie]
    biomas = biomas_ok

    while True:
        menu()
        opcao = input("Escolha uma opção: ")
        if opcao == "1":
            sequencia = input("Digite uma sequência de DNA: ")
            sequencia = sequencia.upper()
            if validar_sequencia(sequencia):
                if len(sequencia) < k_padrao:
                    print(f"Sequência curta demais: digite pelo menos {k_padrao} letras")
                else:
                    novo = contar_kmers(sequencia, k_padrao)
                    resultado = classificar(novo, base, limiar_padrao)
                    print("Resultado:", resultado)
            else:
                print("Sequência inválida")
        elif opcao == "2":
            analisar_biomas(biomas, base)
        
        elif opcao == "3":
            #Relatório
            texto = gerar_relatorio(biomas, base)
            with open(os.path.join(pasta, "relatorio.txt"), "w", encoding="utf-8") as arquivo:
                arquivo.write(texto)
            print("Relatório salvo em relatorio.txt, na pasta do projeto.")

            #Gráfico
            caminho_diversidade = gerar_grafico_diversidade(biomas, base)
            print("Gráfico de diversidade salvo em:", caminho_diversidade)
        
        elif opcao == "4":
            nome = input("Nome científico da espécie: ")
            try:
                print(pesquisar_especie(nome, base, k_padrao, limiar_padrao))
            except Exception as erro:
                print("Não foi possível consultar o NCBI:", erro)
        elif opcao == "5":
            calibrar_limiar(base)
        elif opcao == "0":
            break
        else:
            print("Opção inválida")

# ---------- SITE (FLASK) ----------
# O site usa as mesmas funções acima; só muda a forma de mostrar os resultados
app = Flask(__name__)
app.secret_key = os.urandom(24)
amostra = {}

REGIAO_DO_BIOMA = {
    "Amazônia": "Norte",
    "Caatinga": "Nordeste",
    "Cerrado": "Centro-Oeste",
    "Pantanal": "Centro-Oeste",
    "Mata Atlântica": "Sudeste e Nordeste",
    "Pampa": "Sul",
}


def composicao(dna):
    total = len(dna) or 1
    return {letra: round(100 * dna.count(letra) / total, 1) for letra in "ACGT"}


def indicadores_por_bioma(biomas, base):
    grupos = especies_por_bioma(biomas)
    dados = {}
    for bioma in grupos:
        dados[bioma] = {
            "riqueza": len(grupos[bioma]),
            "diversidade": round(diversidade_do_bioma(grupos[bioma], base), 3),
            "regiao": REGIAO_DO_BIOMA.get(bioma, "-"),
            "especies": grupos[bioma],
        }
    return dados

# Cada @app.route liga um endereço a uma função que devolve uma página
@app.route("/")
def index():
    return render_template("dnatlas.html", pagina="index", total=len(base))

# GET: mostra o formulário. POST: valida, calcula o ranking e devolve a página com o resultado
@app.route("/laboratorio", methods=["GET", "POST"])
def laboratorio():
    if request.method == "GET":
        return render_template("dnatlas.html", pagina="laboratorio")

    sequencia = request.form.get("sequencia", "").strip().upper()
    if not validar_sequencia(sequencia):
        flash("Sequência inválida: use apenas as letras A, C, G e T.", "danger")
        return redirect(url_for("laboratorio"))
    if len(sequencia) < k_padrao:
        flash("Sequência curta demais: digite pelo menos %d letras." % k_padrao, "danger")
        return redirect(url_for("laboratorio"))

    ranking = ranking_especies(contar_kmers(sequencia, k_padrao), base, topo=5)
    return render_template("dnatlas.html", pagina="laboratorio", ranking=ranking, biomas=biomas,
                           tamanho=len(sequencia), gc=gc_percentual(sequencia))


@app.route("/biodiversidade")
def biodiversidade():
    return render_template("dnatlas.html", pagina="biodiversidade",
                           indicadores=indicadores_por_bioma(biomas, base))


@app.route("/bioma/<nome>")
def bioma_detalhe(nome):
    dados = indicadores_por_bioma(biomas, base)
    if nome not in dados:
        return "Bioma não encontrado", 404
    return render_template("dnatlas.html", pagina="bioma", nome=nome, info=dados[nome], codigos=codigos)


@app.route("/especie/<nome>")
def especie(nome):
    if nome not in codigos:
        return "Espécie não encontrada", 404
    dna = limpar_fasta(baixar_fasta(codigos[nome]))
    return render_template("dnatlas.html", pagina="especie", nome=nome, bioma=biomas[nome],
                           codigo=codigos[nome], gc=gc_percentual(dna), comp=composicao(dna))


@app.route("/comparar")
def comparar():
    return render_template("dnatlas.html", pagina="comparar",
                           indicadores=indicadores_por_bioma(biomas, base))


@app.route("/descoberta", methods=["GET", "POST"])
def descoberta():
    if request.method == "GET" or "nova" in request.args or not amostra:
        nome = random.choice(list(base.keys()))
        dna = limpar_fasta(baixar_fasta(codigos[nome]))
        amostra.clear()
        amostra.update({"nome": nome, "bioma": biomas[nome], "dna": dna})
        return render_template("dnatlas.html", pagina="descoberta", revelado=False,
                               tamanho=len(dna), gc=gc_percentual(dna), comp=composicao(dna))

    chute = request.form.get("chute", "")
    ranking = ranking_especies(contar_kmers(amostra["dna"], k_padrao), base, topo=5)
    return render_template("dnatlas.html", pagina="descoberta", revelado=True, chute=chute,
                           acertou=(chute == amostra["bioma"]), nome=amostra["nome"],
                           bioma=amostra["bioma"], ranking=ranking,
                           tamanho=len(amostra["dna"]), gc=gc_percentual(amostra["dna"]),
                           comp=composicao(amostra["dna"]))

# Baixa o relatório em texto (opção 3 do menu)
@app.route("/relatorio")
def relatorio_site():
    texto = gerar_relatorio(biomas, base)
    return texto, 200, {"Content-Type": "text/plain; charset=utf-8",
                        "Content-Disposition": "attachment; filename=relatorio.txt"}


# Mostra o gráfico de diversidade como imagem (opção 3 do menu)
@app.route("/grafico")
def grafico_site():
    caminho = gerar_grafico_diversidade(biomas, base)
    return send_file(caminho, mimetype="image/png")


# Pesquisa uma espécie no NCBI pelo nome (opção 4 do menu)
@app.route("/pesquisar", methods=["GET", "POST"])
def pesquisar():
    resultado = None
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        try:
            resultado = pesquisar_especie(nome, base, k_padrao, limiar_padrao)
        except Exception as erro:
            resultado = "Não foi possível consultar o NCBI: " + str(erro)
    return render_template("dnatlas.html", pagina="pesquisar", resultado=resultado)


# Mostra a semelhança entre espécies diferentes (opção 5 do menu)
@app.route("/calibrar")
def calibrar():
    nomes = list(base.keys())
    valores = []
    for i in range(len(nomes)):
        for j in range(i + 1, len(nomes)):
            valores.append(similaridade_cosseno(base[nomes[i]], base[nomes[j]]))
    if len(valores) == 0:
        return render_template("dnatlas.html", pagina="calibrar", pares=0)
    return render_template("dnatlas.html", pagina="calibrar", pares=len(valores),
                           menor=round(min(valores), 3),
                           media=round(sum(valores) / len(valores), 3),
                           maior=round(max(valores), 3), limiar=limiar_padrao)
# ---------- INÍCIO ----------
# O bloco roda quando executa o arquivo: carrega a base e liga o site (ou o menu, com 'terminal')
if __name__ == "__main__":
    pasta = os.path.dirname(os.path.abspath(__file__))
    codigos, biomas_todos = ler_especies(os.path.join(pasta, "especies.xlsx"))
    base = montar_base(codigos, k_padrao)
    biomas = {e: biomas_todos[e] for e in base}
    codigos = {e: codigos[e] for e in base}
    if len(sys.argv) > 1 and sys.argv[1] == "terminal":
        main()
    else:
        app.run(debug=True, use_reloader=False, port=9002)

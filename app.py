from flask import Flask, render_template, request, redirect, url_for
import json
import os
from datetime import datetime


app = Flask(__name__)

   
tarefas = []
proximo_id = 1

ARQUIVO_DADOS = "tarefas.json"


def carregar_dados():
    global tarefas, proximo_id

    if os.path.exists(ARQUIVO_DADOS):
        with open(ARQUIVO_DADOS, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

            tarefas = dados.get("tarefas", [])
            proximo_id = dados.get("proximo_id", 1)


def salvar_dados():
    with open(ARQUIVO_DADOS, "w", encoding="utf-8") as arquivo:
        json.dump(
            {
                "tarefas": tarefas,
                "proximo_id": proximo_id
            },
            arquivo,
            ensure_ascii=False,
            indent=4
        )


def adicionar_tarefa(texto):
    global proximo_id

    tarefas.append({
        "id": proximo_id,
        "texto": texto,
        "feito": False,
        "data_criacao": 
        datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
    })

    proximo_id += 1
    salvar_dados()


def completar_tarefa(id):
    for tarefa in tarefas:
        if tarefa["id"] == id:
            tarefa["feito"] = True
            break

    salvar_dados()

def excluir_tarefa(id):

    global tarefas

    tarefas = [
        tarefa
        for tarefa in tarefas
        if tarefa["id"] != id
    ]

    salvar_dados()

@app.route("/")
def index():

    filtro = request.args.get("filtro", "todas")

    if filtro == "pendentes":
        tarefas_filtradas = [
            t for t in tarefas
            if not t["feito"]
        ]

    elif filtro == "concluidas":
        tarefas_filtradas = [
            t for t in tarefas
            if t["feito"]
        ]

    else:
        tarefas_filtradas = tarefas

    tarefas_ordenadas = sorted(
        tarefas_filtradas,
        key=lambda t: t["feito"]
    )

    total = len(tarefas)

    concluidas = len(
        [t for t in tarefas if t["feito"]]
    )

    pendentes = total - concluidas

    return render_template(
        "index.html",
        tarefas=tarefas_ordenadas,
        total=total,
        pendentes=pendentes,
        concluidas=concluidas,
        filtro=filtro
    )



@app.route("/adicionar", methods=["POST"])
def adicionar():

    texto = request.form.get("texto_tarefa")

    if texto:
        adicionar_tarefa(texto)

    return redirect(url_for("index"))


@app.route("/completar/<int:id>")
def completar(id):

    completar_tarefa(id)

    return redirect(url_for("index"))

@app.route("/excluir/<int:id>")
def excluir(id):

    excluir_tarefa(id)

    return redirect(url_for("index"))

@app.route("/deletar/<int:id>")
def deletar(id):
    deletar_tarefa(id)
    return redirect(url_for("index"))


carregar_dados()

if __name__ == "__main__":
    app.run(debug=True)
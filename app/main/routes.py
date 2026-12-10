from flask import Blueprint, render_template, request

from app.services.objeto_service import listar_objetos, filtrar_objetos_por_nome, CATEGORIAS

main = Blueprint('main', __name__)

@main.route('/')
def index():
    
    return render_template('index.html')

@main.route('/objetos')
def pg_principal():
    texto_busca = request.args.get('busca', '')
    objetos_filtrados = filtrar_objetos_por_nome(listar_objetos(), texto_busca)

    return render_template(
        'pg-principal.html',
        objetos=objetos_filtrados,
        texto_busca=texto_busca,
        categorias=CATEGORIAS
    )
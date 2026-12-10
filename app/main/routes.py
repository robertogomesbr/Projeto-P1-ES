from flask import Blueprint, render_template, request

from app.services.objeto_service import (
    listar_objetos,
    filtrar_objetos_por_nome,
    filtrar_objetos_por_categoria,
    filtrar_objetos_por_data,
    CATEGORIAS
)

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return render_template('index.html')


@main.route('/objetos')
def pg_principal():
    texto_busca = request.args.get('busca', '')
    categoria_filtro = request.args.get('categoria', '')
    data_filtro = request.args.get('data', '')

    objetos_filtrados = filtrar_objetos_por_nome(
        listar_objetos(),
        texto_busca
    )

    objetos_filtrados = filtrar_objetos_por_categoria(
        objetos_filtrados,
        categoria_filtro
    )

    objetos_filtrados = filtrar_objetos_por_data(
        objetos_filtrados,
        data_filtro
    )

    return render_template(
        'pg-principal.html',
        objetos=objetos_filtrados,
        texto_busca=texto_busca,
        categoria_filtro=categoria_filtro,
        data_filtro=data_filtro,
        categorias=CATEGORIAS
    )

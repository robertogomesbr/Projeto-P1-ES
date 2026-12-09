from pathlib import Path
from uuid import uuid4

from flask import (
    abort,
    Blueprint,
    render_template,
    redirect,
    url_for,
    request,
    session,
    flash,
    current_app
)

from app.usuario.auth import login_obrigatorio
from app.services.objeto_service import (
    CATEGORIAS,
    criar_objeto,
    listar_objeto_id,
    listar_objetos_usuario,
    listar_objeto_usuario,
    atualizar_objeto,
    excluir_objeto,
    validar_nome,
    validar_local,
    validar_categoria,
    validar_data,
    validar_contato
)


objeto = Blueprint('objeto', __name__)



@objeto.route('/objetos/cadastrar', methods=['GET', 'POST'])
@login_obrigatorio
def cadastrar():

    if request.method == 'POST':
        nome = request.form.get('nome', '')
        local = request.form.get('local', '')
        categoria = request.form.get('categoria', '')
        data = request.form.get('data', '')
        contato = request.form.get('contato', '')

        if not validar_nome(nome):
            erro = 'O nome deve ter entre 3 e 50 caracteres.'
        elif not validar_local(local):
            erro = 'O local deve ter entre 3 e 60 caracteres.'
        elif not validar_categoria(categoria):
            erro = 'Escolha uma categoria válida.'
        elif not validar_data(data):
            erro = 'Informe uma data válida, que não seja no futuro.'
        elif not validar_contato(contato):
            erro = 'Informe um e-mail de contato válido.'
        else:
            erro = None

        arquivo = request.files.get('foto')
        imagem = ''

        if arquivo and arquivo.filename:
            extensao = Path(arquivo.filename).suffix.lower()

            if extensao not in ['.png', '.jpg', '.jpeg', '.webp']:
                erro = 'Formato de imagem inválido.'

        if erro:
            return render_template(
                'cadastrar_objeto.html',
                categorias=CATEGORIAS,
                erro=erro,
                form=request.form
            )

        if arquivo and arquivo.filename:
            nome_arquivo = f'{uuid4().hex}{extensao}'

            pasta_uploads = (
                Path(current_app.root_path)
                / 'static'
                / 'uploads'
            )

            pasta_uploads.mkdir(parents=True, exist_ok=True)

            caminho_imagem = pasta_uploads / nome_arquivo
            arquivo.save(caminho_imagem)

            imagem = f'uploads/{nome_arquivo}'

        email_cadastrante = session.get('usuario_email', '').strip().casefold()

        sucesso, resultado = criar_objeto(
            nome,
            imagem,
            local,
            categoria,
            data,
            email_cadastrante,
            contato
        )

        if not sucesso:
            return render_template(
                'cadastrar_objeto.html',
                categorias=CATEGORIAS,
                erro=resultado,
                form=request.form
            )

        flash('Objeto cadastrado com sucesso!', 'sucesso')
        return redirect(url_for('objeto.cadastrar'))

    return render_template(
        'cadastrar_objeto.html',
        categorias=CATEGORIAS,
        form=request.form
    )


@objeto.route('/meus-objetos')
@login_obrigatorio
def meus_objetos():
    return render_template(
        'meus_objetos.html',
        objetos=listar_objetos_usuario(session.get('usuario_email', ''))
    )


@objeto.route('/objetos/<int:id>/editar', methods=['GET', 'POST'])
@login_obrigatorio
def editar(id):
    email = session.get('usuario_email', '')
    objeto_atual = listar_objeto_usuario(id, email)

    if objeto_atual is None:
        abort(404)

    if request.method == 'POST':
        nome = request.form.get('nome', '')
        local = request.form.get('local', '')
        categoria = request.form.get('categoria', '')
        data = request.form.get('data', '')
        arquivo = request.files.get('foto')
        imagem = objeto_atual.get('imagem', '')
        contato = request.form.get('contato', '')

        if not validar_nome(nome):
            erro = 'O nome deve ter entre 3 e 50 caracteres.'
        elif not validar_local(local):
            erro = 'O local deve ter entre 3 e 60 caracteres.'
        elif not validar_categoria(categoria):
            erro = 'Escolha uma categoria válida.'
        elif not validar_data(data):
            erro = 'Informe uma data válida, que não seja no futuro.'
        elif not validar_contato(contato):
            erro = 'Informe um e-mail de contato válido.'
        else:
            erro = None

        extensao = ''
        if arquivo and arquivo.filename:
            extensao = Path(arquivo.filename).suffix.lower()
            if extensao not in ['.png', '.jpg', '.jpeg', '.webp']:
                erro = 'Formato de imagem inválido.'

        if erro:
            return render_template(
                'editar_objeto.html',
                objeto=objeto_atual,
                categorias=CATEGORIAS,
                erro=erro,
                form=request.form
            )

        if arquivo and arquivo.filename:
            nome_arquivo = f'{uuid4().hex}{extensao}'
            pasta_uploads = Path(current_app.root_path) / 'static' / 'uploads'
            pasta_uploads.mkdir(parents=True, exist_ok=True)
            arquivo.save(pasta_uploads / nome_arquivo)
            imagem = f'uploads/{nome_arquivo}'

        sucesso, resultado = atualizar_objeto(
            id, email, nome, imagem, local, categoria, data, contato
        )
        if not sucesso:
            if resultado is None:
                abort(404)
            return render_template(
                'editar_objeto.html',
                objeto=objeto_atual,
                categorias=CATEGORIAS,
                erro=resultado,
                form=request.form
            )

        flash('Objeto atualizado com sucesso!', 'sucesso')
        return redirect(url_for('objeto.meus_objetos'))

    return render_template(
        'editar_objeto.html',
        objeto=objeto_atual,
        categorias=CATEGORIAS,
        form={}
    )


@objeto.route('/objetos/<int:id>/excluir', methods=['POST'])
@login_obrigatorio
def excluir(id):
    if not excluir_objeto(id, session.get('usuario_email', '')):
        abort(404)

    flash('Objeto excluído com sucesso!', 'sucesso')
    return redirect(url_for('objeto.meus_objetos'))


@objeto.route('/detalhes-objeto/<int:id>')
def detalhes(id):
    objeto = listar_objeto_id(id)

    if objeto is None:
        abort(404)

    return render_template(
        'detalhes_objeto.html',
        objeto=objeto
    )
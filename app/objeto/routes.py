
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
    listar_objeto_id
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

        arquivo = request.files.get('foto')
        imagem = ''

        if arquivo and arquivo.filename:
            extensao = Path(arquivo.filename).suffix.lower()

            if extensao not in ['.png', '.jpg', '.jpeg', '.webp']:
                return render_template(
                    'cadastrar_objeto.html',
                    categorias=CATEGORIAS,
                    erro='Formato de imagem inválido.',
                    form=request.form
                )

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

        sucesso, resultado = criar_objeto(
            nome,
            imagem,
            local,
            categoria,
            data,
            session['usuario_email']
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


@objeto.route('/detalhes-objeto/<int:id>')
def detalhes(id):
    objeto = listar_objeto_id(id)

    if objeto is None:
        abort(404)

    return render_template(
        'detalhes_objeto.html',
        objeto=objeto
    )

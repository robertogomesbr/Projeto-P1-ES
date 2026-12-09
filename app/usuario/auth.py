from functools import wraps
from flask import session, redirect, url_for


def usuario_logado():
    return "usuario_id" in session


def login_obrigatorio(funcao):
    """Protege uma rota: quem não fez login volta para a página inicial."""
    @wraps(funcao)
    def verificar(*args, **kwargs):
        if not usuario_logado():
            return redirect(url_for("main.index"))

        if not session.get('usuario_email'):
            from app.services.usuario_service import buscar_usuario_id

            usuario = buscar_usuario_id(session.get('usuario_id'))
            if usuario:
                session['usuario_nome'] = usuario['nome']
                session['usuario_email'] = usuario['email']

        return funcao(*args, **kwargs)
    return verificar